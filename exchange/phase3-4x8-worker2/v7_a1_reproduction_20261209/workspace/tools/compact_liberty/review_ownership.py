"""Offline functional ownership assessment on archived native samples."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from build import PEX, archive, dump, require, sha
from prepare_v4 import checked_archive

HI, LO = 1.44, .36
FLOOR, VDD, WITNESS_NS = 50e-6, 1.8, .05
TE = ('_87_.TE_B', *(f'_{59-b}_.Y' for b in range(1,7)), '_35_.Y')
PROFILES = ('original_grid','grid_8fs','grid_4fs','grid_4fs_shift')
HISTORY = 'build/phase3/strongarm_compact_revalidation_20261203/integrated/'


def grid(t,start,end):
    require(t[0]<=start<end<=t[-1],'truncated observation window')
    return np.r_[start,t[(t>start)&(t<end)],end]


def positive_run(width, state):
    edges=np.flatnonzero(np.diff(np.r_[False,state,False].astype(int)))
    return max((float(sum(width[a:b])) for a,b in zip(edges[::2],edges[1::2])),default=0.)


def pin_assessment(t,pad,te,host,macro,weak,expected,*,start,end,capture):
    x=grid(t,start,end)
    v,g,ih,im,iw=(np.interp(x,t,s) for s in (pad,te,host,macro,weak))
    # Split intervals at the relevant thresholds before integrating opposed current.
    splits=[]
    for v0,levels in ((g,(LO,HI)),(ih,(-FLOOR,FLOOR)),(im,(-FLOOR,FLOOR))):
        for level in levels:
            mask=(v0[:-1]-level)*(v0[1:]-level)<0
            splits.extend((x[:-1][mask]+np.diff(x)[mask]*(level-v0[:-1][mask])/np.diff(v0)[mask]).tolist())
    d=np.sort(np.unique(np.r_[x,splits]))
    width=np.diff(d)
    mid=(d[1:]+d[:-1])/2
    mg,h,m=(np.interp(mid,x,s) for s in (g,ih,im))
    opposed=(h*m<0)&(np.minimum(abs(h),abs(m))>=FLOOR)
    confirmed=opposed&(mg<=LO)
    possible=opposed&(mg<HI)
    # Sum unsigned competing charge; VDD*Q is an energy proxy, not die dissipation.
    h_edge,m_edge=[np.interp(d,x,s) for s in (ih,im)]
    shared=(np.minimum(abs(h_edge),abs(m_edge))[:-1]+np.minimum(abs(h_edge),abs(m_edge))[1:])*.5
    charge=float(np.dot(width[possible],shared[possible])*1e-9)
    duration=positive_run(width,confirmed)
    quiet=(abs(ih)<=FLOOR)&(abs(im)<=FLOOR)
    valid=v>=HI if expected else v<=LO
    bad=np.flatnonzero(~(quiet&valid))
    settled_index=bad[-1]+1 if len(bad) else 0
    settle=float(x[settled_index]) if settled_index<len(x) else None
    max_step=float(max(np.diff(x)))
    disabled=bool(np.all(g>=HI))
    verified=(disabled and settle is not None and settle<=capture and max_step<=.02501
              and np.max(np.abs(iw))<=FLOOR and end-capture>=WITNESS_NS
              and np.count_nonzero((t>=capture)&(t<=end))>=3)
    status='FAIL' if duration>=WITNESS_NS and charge>=FLOOR*WITNESS_NS*1e-9 else (
        'PASS' if verified else 'INCONCLUSIVE')
    transient=slice(0,settled_index+1)
    q=float(np.dot(np.diff(x[transient]),(im[transient][1:]+im[transient][:-1])*.5)*1e-9)
    return dict(status=status, min_te_b_v=float(min(g)), settle_ns=settle,
                margin_to_clk_ns=None if settle is None else capture-settle,
                overlap_duration_ns=duration, possible_overlap_charge_c=charge,
                possible_overlap_energy_proxy_j=VDD*charge, transient_dut_charge_c=q,
                overshoot_v=float(max(v)-VDD if expected else -min(v)), max_step_ns=max_step)


def verified(z, prefix, receipt, name):
    data=z.read(f'{prefix}/{name}')
    require(sha(data)==receipt['files'][name],f'{prefix}/{name}')
    return data


def wave(z,prefix,receipt,name,probes):
    path=f'{prefix}/{name}'
    with z.open(path) as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==receipt['files'][name],path)
    requested=['time','v(clk)','v(host_en)','v(host_weak_en)']
    requested.extend(f'v(xdut.{probes[label].lower()})' for label in TE)
    for b in range(8):
        requested.extend((f'v(data{b})',f'i(v_sense_host{b})',f'i(v_dut{b})',f'i(v_sense_weak{b})'))
    with z.open(path) as f:
        columns=f.readline().decode().lower().split()
        a=np.loadtxt(f,usecols=[columns.index(s) for s in requested]).T
    require(np.isfinite(a).all() and np.all(np.diff(a[0])>0),path)
    return a[0]*1e9,a[1:4],a[4:12],a[12:].reshape(8,4,-1)


def case(arrays, observation, write, passed, verified_capture=None):
    t,(clock,host_gate,weak_gate),tes,pins=arrays
    gap=observation.get('conductance_gap_isolated')
    start=observation['strong_check']['start_ns']
    end=observation['strong_check']['end_ns']
    a,b=write['rise_ns'],write['rise_ns']+.1
    x=grid(t,a,b)
    v=np.interp(x,t,clock)
    require(v[0]<.9<v[-1] and np.all(np.diff(v)>=0),'public capture edge')
    capture=float(np.interp(.9,v,x)) if verified_capture is None else verified_capture
    gates=grid(t,start,end)
    host_only=np.min(np.interp(gates,t,host_gate))>=.8 and np.max(np.interp(gates,t,weak_gate))<=.8
    gap_ok=False
    if gap:
        lo,hi=gap['first_actual_ns'],gap['last_actual_ns']
        select=(t>=lo)&(t<=hi)
        gap_ok=(int(np.count_nonzero(select))>=3 and hi-lo>=WITNESS_NS
                and np.max(abs(pins[:,1:,select]))<=FLOOR and np.min(tes[:,select])>=HI)
    checks=bool(passed and host_only and gap_ok and observation['conduction_verified']
                and observation['release_verified'])
    bits=[pin_assessment(t,pad,tes[b],host,macro,weak,(write['expected']>>b)&1,
                         start=start,end=end,capture=capture)
          for b,(pad,host,macro,weak) in enumerate(pins)]
    status='FAIL' if any(v['status']=='FAIL' for v in bits) else (
        'PASS' if checks and all(v['status']=='PASS' for v in bits) else 'INCONCLUSIVE')
    return dict(status=status,raw_status=observation['verdict'],checks=checks,bits=bits,
                public_clk50_ns=capture, readback_passed=passed, scope='measured read-to-write handoff')


def evaluate(fine,historical, witness=None):
    fine_hash,manifest=checked_archive(fine)
    archive_h,old_hash=archive(historical.parent,historical.name)
    profiles,controls={},{}

    with archive_h as z:
        for c in ('TT','SS','FF'):
            prefix=HISTORY+c
            receipt_raw=z.read(prefix+'/receipt.json')
            r=json.loads(receipt_raw)
            require(r['physical_pex_sha256']==PEX,c)
            load=lambda n:json.loads(verified(z,prefix,r,n))
            o=load('revised_ownership.json')
            cases=[v for v in o if v['kind']=='read_to_write' and
                   (v['verdict']=='PASS' or (c=='FF' and v['cycle']==8))]
            arr=wave(z,prefix,r,'waveform.dat',load('probes.json'))
            f=load('fixture.json')['cycles']
            a=load('analysis.json')['cycles']
            for event in cases:
                cycle=event['cycle']
                written=a[str(cycle)]
                read=a[str(written['readback_cycle'])]
                passing=(written['verdict']==read['verdict']=='PASS' and
                         written['expected']==read['expected'])
                if witness:
                    witnesses=('receipt.json','revised_ownership.json','fixture.json','analysis.json','probes.json')
                    witness(f'{c}:c{cycle}',arr,event,f[cycle],passing,z,prefix,witnesses)
                controls[f'{c}:c{cycle}']=case(arr,event,f[cycle],passing)|dict(
                    receipt_sha256=sha(receipt_raw),waveform_sha256=r['files']['waveform.dat'])
    z,_=archive(fine.parent,fine.name)
    with z:
        for p in PROFILES:
            rr=z.read(p+'/receipt.json')
            r=json.loads(rr)
            require(r['physical_pex_sha256']==PEX and
                    all(manifest[f'{p}/{n}']==h for n,h in r['files'].items() if f'{p}/{n}' in manifest)
                    and r['files']['binding.spice']==manifest['common/binding.spice'],p)
            load=lambda n:json.loads(verified(z,p,r,n))
            o=load('raw_ownership_c8.json')
            f=load('fixture.json')['cycles']
            a=load('readback_c9.json')
            arr=wave(z,p,r,'waveform_c8_to_readback.dat',load('probes.json'))
            passing=a['verdict']=='PASS' and a['word']['word_verification']=='VERIFIED' and f[8]['expected']==f[9]['expected']
            if witness:
                witnesses=('receipt.json','raw_ownership_c8.json','fixture.json','readback_c9.json',
                           'port_metrics.json','decision.json','probes.json')
                witness(p,arr,o,f[8],passing,z,p,witnesses)
            profiles[p]=case(arr,o,f[8],passing)|dict(receipt_sha256=sha(rr),crop_sha256=r['files']['waveform_c8_to_readback.dat'],
                      original_port_metrics=load('port_metrics.json'))
    refined=[profiles[p]['original_port_metrics']['bits'] for p in PROFILES[1:]]
    charge_spread={}
    for b in ('3','5','6'):
        q=[abs(v[b]['signed_dut_charge_fc']) for v in refined]
        charge_spread[b]=(max(q)-min(q))/max(q)
    controls_pass=all(v['status']=='PASS' for v in controls.values() if v['raw_status']=='PASS')
    passed=(controls_pass and 'FF:c8' in controls and controls['FF:c8']['status']=='PASS'
            and all(v['status']=='PASS' for v in profiles.values()) and max(charge_spread.values())<=.05)
    return dict(assessment='PASS_DERIVED' if passed else 'INCONCLUSIVE_DERIVED',
                historical_integrated_FF='INCONCLUSIVE',profiles=profiles,historical_cases=controls,
                archived_refined_charge_relative_spread=charge_spread, archives={fine.name:fine_hash,historical.name:old_hash})


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for name in ('fine','historical','output'):
        p.add_argument(name,type=Path)
    a=p.parse_args()
    require(not a.output.exists(),'choose a fresh output')
    report=evaluate(a.fine,a.historical)
    dump(a.output,report)
    print(report['assessment'],{k:v['status'] for k,v in report['historical_cases'].items()},
          {k:v['status'] for k,v in report['profiles'].items()})
