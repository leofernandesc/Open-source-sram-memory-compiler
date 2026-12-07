#!/usr/bin/env python3
"""Isolated full CSb SS CPU/cuDSS comparison; diagnostic qualification only."""
import argparse
import fcntl
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

import numpy as np
from phase3_4x8_supervisor import ROOT, BASE, GPU, now, sha, read, require, write
from phase3_p5_csb_pilot import measure_waveform

CANDIDATE = GPU/'residual-recovery-20261206'
FULL = GPU/'sram4x8-ss-full-alg1-20261206'
STARTUP = GPU/'sram4x8-ss-startup-recovery-gpu-20261206'
SOURCE = BASE/'p5_control_nominal_recovery_20261205/CSb/SS'
TIMEOUT = 14400


def verify_inputs(folder, pre):
    require(all(sha(folder/n)==h for n,h in pre['inputs'].items()), 'Full deck input mismatch')
    require(all(sha(CANDIDATE/n)==h for n,h in pre['candidate_hashes'].items()), 'Candidate binary/source mismatch')
    require(sha(GPU/'frozen-models.sha256')==pre['frozen_model_manifest_sha256'], 'Model manifest mismatch')
    require(sha(FULL/'diagnostic_preflight.json')==pre['source_full_preflight_sha256'], 'Original full preflight changed')
    require(sha(SOURCE/'audit.json')==pre['source_audit_sha256'] and sha(SOURCE/'waveform.dat')==pre['source_waveform_sha256'], 'Official reference changed')
    require(sha(STARTUP/'comparison-receipt.json')==pre['startup_receipt_sha256'], 'Startup evidence changed')


def prepare(mode):
    folder = GPU/f'sram4x8-ss-full-recovery-{mode}-20261206'
    original = read(FULL/'diagnostic_preflight.json')
    startup = read(STARTUP/'diagnostic_preflight.json')
    receipt = read(STARTUP/'comparison-receipt.json')
    require(receipt['status']=='PASS_STARTUP_RECOVERY_DIAGNOSTIC', 'Startup gate failed')
    require(all(sha(STARTUP/n)==h for n,h in receipt['hashes'].items()), 'Startup receipt hash mismatch')
    require(sha(FULL/'diagnostic_preflight.json')=='377d8e9ca13e7672731aa2f9a7c03c47bc5f012bc4bb23743b719244e949258e', 'Full baseline changed')
    pre = {'qualification':'DIAGNOSTIC_ONLY','mode':mode,'inputs':original['inputs'], 'candidate_hashes':startup['candidate_hashes'], 'image':startup['image'], 'resources':startup['resources'],'timeout_s':TIMEOUT,'stop_ns':166.95,'residual_limit':startup['residual_limit'],'frozen_model_manifest_sha256':startup['frozen_model_manifest_sha256'],'source_full_preflight_sha256':sha(FULL/'diagnostic_preflight.json'),'source_audit_sha256':original['source_audit_sha256'],'source_waveform_sha256':original['source_waveform_sha256'],'startup_receipt_sha256':sha(STARTUP/'comparison-receipt.json')}
    if not folder.exists():
        folder.mkdir()
        for name, digest in pre['inputs'].items():
            require(sha(FULL/name)==digest, f'Full input changed: {name}')
            shutil.copyfile(FULL/name,folder/name)
        write(folder/'diagnostic_preflight.json',pre)
    require(read(folder/'diagnostic_preflight.json')==pre, 'Preflight differs')
    verify_inputs(folder,pre)
    return folder, pre


def simulate(folder,pre):
    with (BASE/'.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        verify_inputs(folder,pre)
        require(not any((folder/n).exists() for n in ('attempt.json','exitcode.txt','ngspice.log','waveform.dat','wall_s.txt','model-check.log')), f'Existing attempt: {folder}')
        write(folder/'attempt.json',{'started':now(),'preflight_sha256':sha(folder/'diagnostic_preflight.json'),'runner_sha256':sha(Path(__file__)),'mode':pre['mode']})
        script = r'''set -e
sha256sum -c ../frozen-models.sha256 > model-check.log
export OMP_NUM_THREADS=1 LD_LIBRARY_PATH=/experiment/cuda-12.5.1/lib:/experiment/ngspice44-gpu/cudss/lib:/experiment/ngspice44-gpu/cublas/lib:/usr/lib/wsl/lib
unset SRAM_CUDSS_DIAGNOSTIC SRAM_CUDSS_USE_GPU SRAM_CUDSS_RESIDUAL_ONLY SRAM_ALG SRAM_REFACTOR SRAM_IR SRAM_CUDSS_CAPTURE
if [ "$1" = gpu ]; then
 export SRAM_CUDSS_DIAGNOSTIC=/experiment/ngspice44-gpu/residual-recovery-20261206/libsolver_recovery.so SRAM_CUDSS_USE_GPU=1 SRAM_ALG=1 SRAM_REFACTOR=1 SRAM_CUDSS_RESIDUAL_ONLY=1 SRAM_IR=2
fi
set +e
/usr/bin/time -f %e -o wall_s.txt timeout "$2" /experiment/ngspice44-gpu/residual-recovery-20261206/compile/src/ngspice -n -b bench.spice > ngspice.log 2>&1
rc=$?
echo "$rc" > exitcode.txt
exit "$rc"'''
        result = subprocess.run(['docker','run','--rm','--cpus=2','--memory=4g','--device','/dev/dxg','-v','/usr/lib/wsl/lib:/usr/lib/wsl/lib:ro','-v','/usr/lib/wsl/drivers:/usr/lib/wsl/drivers:ro','-v',f'{GPU.parent}:/experiment','-w',f'/experiment/ngspice44-gpu/{folder.name}','--entrypoint','bash',pre['image'],'-c',script,'bash',pre['mode'],str(TIMEOUT)])
        require(result.returncode==0,f'Full {pre["mode"]} diagnostic exit {result.returncode}; preserve attempt')


def waveform_compare(reference,candidate):
    with reference.open() as stream:
        names=stream.readline().split()
    with candidate.open() as stream:
        require(stream.readline().split()==names,'Waveform columns differ')
    ref=np.loadtxt(reference,skiprows=1,ndmin=2)
    wave=np.loadtxt(candidate,skiprows=1,ndmin=2)
    for array in (ref,wave):
        require(array.shape[1]==47 and np.isfinite(array).all() and np.all(np.diff(array[:,0])>0) and abs(array[-1,0]-166.95e-9)<1e-15,'Invalid complete waveform')
    if ref.shape!=wave.shape or not np.array_equal(ref[:,0],wave[:,0]):
        return {'status':'INCONCLUSIVE_NATIVE_GRID_DIFFERS','reference_samples':len(ref),'candidate_samples':len(wave)}
    metrics={}
    for kind,atol,count in [('v',1e-8,22),('i',1e-12,24)]:
        cols=[i for i,n in enumerate(names) if n.startswith(kind+'(')]
        require(len(cols)==count,'Vector count changed')
        delta=np.abs(wave[:,cols]-ref[:,cols])
        metrics[kind]={'max_abs':float(delta.max()),'max_scaled':float((delta/(atol+1e-4*np.abs(ref[:,cols]))).max())}
    return {'status':'PASS' if all(m['max_scaled']<=1 for m in metrics.values()) else 'FAIL','metrics':metrics}


def audit(folder,pre):
    verify_inputs(folder,pre)
    require(read(folder/'attempt.json')['preflight_sha256']==sha(folder/'diagnostic_preflight.json'),'Attempt identity differs')
    require(read(folder/'attempt.json')['runner_sha256']==sha(Path(__file__)),'Runner changed after launch')
    require((folder/'exitcode.txt').read_text().strip()=='0','Simulation failed')
    models=(folder/'model-check.log').read_text().splitlines()
    require(len(models)==319 and all(line.endswith(': OK') for line in models),'Model verification incomplete')
    log=(folder/'ngspice.log').read_text(errors='replace')
    require('ngspice-44.2 done' in log and not re.search(r'(?im)^\s*(?:Error:|Fatal:|.*analysis aborted|.*residual rejected)',log),'Incomplete simulation')
    wall=float((folder/'wall_s.txt').read_text())
    require(math.isfinite(wall) and wall>0,'Invalid duration')
    events=measure_waveform(folder/'waveform.dat',read(folder/'probes.json'),read(folder/'events.json'),'CSb',166.95)
    bits=[b for e in events for b in e['bits']]
    electrical=len(bits)==16 and all(b['host_quiet'] and all(b[k] is not None for k in ('tdis_upper_ps','ten_upper_ps','drive_before','release','drive_after')) for b in bits)
    reference=waveform_compare(SOURCE/'waveform.dat',folder/'waveform.dat')
    result={'qualification':'DIAGNOSTIC_ONLY','electrical_qualification':'NOT_CHARACTERIZED','signoff_achieved':False,'gpu_official_weight':0,'mode':pre['mode'],'wall_s':wall,'model_files_verified':319,'csb_readback_ownership_pass':electrical,'events':events,'reference_comparison':reference,'campaign_speedup_valid':False}
    if pre['mode']=='gpu':
        pattern=r'SRAM_CUDSS residual accepted=(\d+) error=(\S+) worst=(\S+) retries=(\d+) recovered=(\d+) fallbacks=(\d+) retry_s=(\S+) fallback_s=(\S+)'
        rows=re.findall(pattern,log)
        require(bool(rows),'No GPU solve evidence')
        previous=(0,0,0,0.,0.)
        previous_worst=0.
        for i,row in enumerate(rows,1):
            index,error,worst,retries,recovered,fallbacks,retry_s,fallback_s=row
            error,worst=float(error),float(worst)
            counts=(int(retries),int(recovered),int(fallbacks),float(retry_s),float(fallback_s))
            require(int(index)==i and all(math.isfinite(x) for x in (error,worst,*counts)) and 0<=error<=worst<=pre['residual_limit'] and worst>=previous_worst and all(a>=b for a,b in zip(counts,previous)) and counts[0]==counts[1]+counts[2]<=i and counts[0]-previous[0]<=1,'GPU residual evidence invalid')
            previous,previous_worst=counts,worst
        require(len(re.findall(r'SRAM_CUDSS retry solve=',log))==previous[0] and previous[3]+previous[4]<=wall,'GPU recovery evidence invalid')
        result.update(solves=len(rows),max_backward_error=previous_worst,retries=previous[0],recovered=previous[1],fallbacks=previous[2])
    else:
        require('SRAM_CUDSS' not in log,'CPU comparator used GPU')
        gpu=GPU/'sram4x8-ss-full-recovery-gpu-20261206'
        if (gpu/'comparison-receipt.json').exists():
            g=read(gpu/'comparison-receipt.json')
            require(all(sha(gpu/n)==h for n,h in g['hashes'].items()),'GPU receipt changed')
            gp=read(gpu/'diagnostic_preflight.json')
            require(all(gp[k]==pre[k] for k in ('inputs','candidate_hashes','image','resources','timeout_s')),'Benchmark environment differs')
            comparison=waveform_compare(folder/'waveform.dat',gpu/'waveform.dat')
            equivalent=(electrical and g['csb_readback_ownership_pass'] and comparison['status']=='PASS' and reference['status']=='PASS' and g['reference_comparison']['status']=='PASS')
            result.update(controlled_comparison=comparison,gpu_wall_s=g['wall_s'],cpu_over_gpu=wall/g['wall_s'],gpu_receipt_sha256=sha(gpu/'comparison-receipt.json'),controlled_electrical_equivalence=equivalent,comparison_status='PASS_SINGLE_DIAGNOSTIC' if equivalent else 'INCONCLUSIVE_OR_FAILED_EQUIVALENCE')
        else:
            result.update(comparison_status='GPU_RECEIPT_UNAVAILABLE',controlled_electrical_equivalence=False)
    result['status']='PASS_CSB_DIAGNOSTIC' if electrical else 'FAIL_CSB_DIAGNOSTIC'
    result['hashes']={name:sha(folder/name) for name in ('diagnostic_preflight.json','attempt.json','model-check.log','exitcode.txt','ngspice.log','waveform.dat','wall_s.txt')}
    write(folder/'comparison-receipt.json',result)
    print(result['status'],folder,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode',choices=('gpu','cpu'))
    parser.add_argument('--prepare-only',action='store_true')
    args=parser.parse_args()
    folder,pre=prepare(args.mode)
    if not args.prepare_only:
        if not (folder/'exitcode.txt').exists():
            simulate(folder,pre)
        require(not (folder/'comparison-receipt.json').exists(),'Existing comparison receipt')
        audit(folder,pre)
    else:
        print('PREPARED',folder,sha(folder/'diagnostic_preflight.json'))
