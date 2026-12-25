"""Run the FF c8 convergence profiles sequentially and package their evidence."""
import argparse
import fcntl
import hashlib
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import shutil
import subprocess
import sys
import zipfile

from ff_c8_prepare import (BITS, BRANCH, CASES, DIGEST, IMAGE, OUT, REFERENCE, ROOT, SOURCE,
                           TARGET, TOOLS, git, load, original_inputs, sha)

spec = spec_from_file_location('archived_integrated_supervisor',
                               ROOT/'tools/strongarm_integrated/campaign.py')
archived = module_from_spec(spec)
spec.loader.exec_module(archived)
docker, save, now = archived.docker, archived.atomic_json, archived.now


def preflight(models=False):
    manifest = load(TARGET/'manifest.json')
    assert git('branch','--show-current')==BRANCH==manifest['branch']
    assert manifest['image']==IMAGE and manifest['profiles']==list(CASES)
    original_inputs()
    assert sha(SOURCE/'receipt.json')==manifest['original_receipt_sha256']
    for folder, key in ((TARGET,'files'),(ROOT,'runtime'),(OUT,'references')):
        for name,value in manifest[key].items():
            assert sha(folder/name)==value,(key,name)
    if models:
        docker('image','inspect',IMAGE,check=True,stdout=subprocess.DEVNULL)
        code = '''import hashlib, json, pathlib, sys
models = json.loads(pathlib.Path(sys.argv[1]).read_text())
assert len(models)==319 and pathlib.Path('/opt/ngspice/ngspice-44.2/bin/ngspice').is_file()
for p,h in models.items():
    assert hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()==h,p
'''
        docker('run','--rm',*archived.image_args(),'-B','-c',code,
               str((TARGET/'original_grid/model_hashes.json').relative_to(ROOT)),check=True)
        subprocess.run([sys.executable,'-B','-c','import numpy'],check=True)
    print('OFFLINE_READY | FF c8 | original, 8 fs, 4 fs, 4 fs com fase deslocada',flush=True)


def run_profile(run):
    receipt = run/'receipt.json'
    if receipt.exists():
        data = load(receipt)
        assert data['physical_pex_sha256']==DIGEST
        assert all(sha(run/n)==h for n,h in data['files'].items())
        return data['result']
    name = 'sram-480-ff-c8-'+run.name.replace('_','-')
    launch = run/'launch.json'
    if not launch.exists():
        assert archived.container_state(name) is None and not (run/'attempt.json').exists()
        assert subprocess.run(['pgrep','-x','ngspice'],stdout=subprocess.DEVNULL).returncode==1
        # Includes the remaining profiles and room for the package.
        assert shutil.disk_usage(TARGET).free>=archived.DISC_SPACE,'Espaço livre abaixo de 1 GiB'
        command = ['run','-d','--init','--name',name,*archived.image_args(),'-B',
                   'tools/strongarm_uniform/run_once.py',str(run.relative_to(ROOT)),
                   '--timeout','7200','--stall','1200']
        save(launch,dict(utc=now(),command=['docker',*command],preflight_sha256=sha(run/'preflight.json')))
        with (run/'launcher.log').open('x') as log:
            docker(*command,stdout=log,stderr=subprocess.STDOUT,check=True)
    else:
        assert load(launch)['preflight_sha256']==sha(run/'preflight.json')
    if archived.container_state(name) is not None:
        with (run/'container_wait.log').open('a') as log:
            docker('wait',name,stdout=log,stderr=subprocess.STDOUT,check=True)
        save(run/'container_state.json',archived.container_state(name))
    if not (run/'simulation.json').exists():
        save(run/'simulation.json',dict(status='INCONCLUSIVE',termination='INTERRUPTED_NO_RUNNER_RECEIPT'))
    with (run/'analysis.log').open('a') as log:
        proc = subprocess.run([sys.executable,'-B',str(TOOLS/'ff_c8_analyze.py'),str(run)],
                              cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
    if proc.returncode:
        save(run/'decision.json',dict(verdict='INCONCLUSIVO',reason='OFFLINE_ANALYSIS_ERROR'))
    result = load(run/'decision.json')
    save(receipt,dict(profile=run.name, physical_pex_sha256=DIGEST, utc=now(), result=result,
                      files={p.name:sha(p) for p in sorted(run.iterdir()) if p.is_file()}))
    return result


def compare(results):
    if any(r['verdict']=='FAIL' or r.get('readback')=='FAIL' for r in results.values()):
        return dict(verdict='FAIL',reason='HISTORICAL_FUNCTIONAL_FAILURE')
    if set(results)!=set(CASES) or any('reason' in r for r in results.values()):
        return dict(verdict='INCONCLUSIVO',reason='INCOMPLETE_CAMPAIGN')
    selected = [load(TARGET/name/'port_metrics.json') for name in CASES]
    limits = {}
    for name, profile in CASES.items():
        if profile is not None:
            fs, wide, _ = profile
            step = results[name]['max_native_step_ps']
            # Numerical evidence of the achieved grid, independent from ownership rules.
            limits[name] = step['fine']<=fs/1000*1.15 and step['wide']<=wide/1000*1.15
    diagnostics = {}
    for bit in map(str,BITS):
        profiles = [p['bits'][bit] for p in selected]
        refined = profiles[1:]
        charge = [r['signed_dut_charge_fc'] for r in refined]
        swing = [r['worst_payload_overshoot_v'] for r in refined]
        span = [r['active_span_ps'] for r in refined]
        stable = (max(charge)-min(charge)<=max(abs(c) for c in charge)*.05 and
                  max(swing)-min(swing)<=.0001 and None not in span and max(span)-min(span)<=2 and
                  len({(r['charge_response'], bool(r['rejection_samples'])) for r in profiles[1:]})==1)
        diagnostics[bit] = dict(stable=stable, profiles={k:dict(
             active_span_ps=v['active_span_ps'],signed_dut_charge_fc=v['signed_dut_charge_fc'],
             overshoot_v=v['worst_payload_overshoot_v'],polarity_rejection=bool(v['rejection_samples']))
             for k,v in zip(CASES,profiles)})
    closed = (all(limits.values()) and all(v['stable'] for v in diagnostics.values()) and
              all(results[name]['verdict']=='PASS' and results[name]['readback']=='PASS'
                  for name in list(CASES)[1:]))
    bit6 = [bool(p['bits']['6']['rejection_samples']) for p in selected[1:]]
    diagnosis = ('PERSISTENT_POLARITY_REJECTION' if all(bit6) else
                 'GRID_SENSITIVE_POLARITY_REJECTION' if any(bit6) else
                 'ARCHIVED_REJECTION_NOT_REPRODUCED_ON_REFINED_GRIDS')
    return dict(verdict='PASS' if closed else 'INCONCLUSIVO', achieved_grid=limits,bit6_diagnosis=diagnosis,
                comparison=diagnostics, archived_raw='INCONCLUSIVO',
                numerical_tolerances=dict(charge_relative=.05, overshoot_v=.0001, active_span_ps=2))


def package():
    assert load(TARGET/'campaign.json')['status']=='CLOSED'
    manifest = load(TARGET/'manifest.json')
    files = {p.name:p for p in TARGET.iterdir() if p.is_file() and not p.name.startswith('.')}
    for name in CASES:
        for p in (TARGET/name).iterdir():
            if (p.is_file() and p.name not in {'binding.spice','waveform.dat','currents.dat'}
                    and not p.name.startswith('mos_part_')):
                files[f'{name}/{p.name}'] = p
    files['common/binding.spice'] = TARGET/'original_grid/binding.spice'
    for name in ('receipt.json','simulation.json','bench.spice'):
        files[f'original/{name}'] = SOURCE/name
    for path in manifest['runtime']:
        files[path] = ROOT/path
    for path in manifest['references']:
        if path.endswith(('.py','.json','.md')):
            files[path] = OUT/path
    files['README.md'] = TOOLS/'ff_c8_README.md'
    sums = ''.join(f'{sha(p)}  {n}\n' for n,p in sorted(files.items()))
    dest = ROOT.parent/'Downloads'
    dest.mkdir(exist_ok=True)
    output = dest/'phase3_candidate_480_v7_ff_c8_convergencia_v2_resultados.zip'
    temp = output.with_suffix('.tmp')
    with zipfile.ZipFile(temp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3) as z:
        for name,p in sorted(files.items()):
            z.write(p,name)
        z.writestr('SHA256SUMS',sums)
    with zipfile.ZipFile(temp) as z:
        for line in sums.splitlines():
            digest,name = line.split('  ',1)
            with z.open(name) as f:
                assert hashlib.file_digest(f,'sha256').hexdigest()==digest,name
    temp.replace(output)
    output.with_suffix('.zip.sha256').write_text(f'{sha(output)}  {output.name}\n')
    print(output,flush=True)


def campaign():
    with (TARGET/'.campaign.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        preflight(models=True)
        results = {}
        for name in CASES:
            print(now(),name,flush=True)
            result = results[name] = run_profile(TARGET/name)
            terminal = (result['verdict']=='FAIL' or result.get('readback')=='FAIL' or
                        'reason' in result)
            save(TARGET/'campaign.json',dict(results=results,status='STOPPED' if terminal else
                                            'COMPLETE' if len(results)==len(CASES) else 'RUNNING'))
            if terminal:
                break
        verdict = compare(results)
        save(TARGET/'campaign.json',dict(results=results,status='CLOSED',summary=verdict))
        package()
        print(verdict['verdict'],flush=True)
        return 0 if verdict['verdict']=='PASS' else 1


if __name__=='__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--check',action='store_true')
    group.add_argument('--run',action='store_true')
    group.add_argument('--zip',action='store_true')
    args = parser.parse_args()
    if args.check:
        preflight(models=True)
    elif args.run:
        sys.exit(campaign())
    else:
        with (TARGET/'.campaign.lock').open('a') as lock:
            fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
            preflight()
            package()
