#!/usr/bin/env python3
"""Independently replay sealed v7 pilot DC traces without modifying original results."""
from pathlib import Path
import numpy as np
import phase3_4x8_supervisor as s
from phase3_snm_measure import read_vtc, TRACE_EPS_V

SOURCE = s.BASE / 'v7_snm_pilot_retry_20261210'
OUT = s.BASE / 'v7_snm_endpoint_replay_20261210'
MANIFEST = 'fe5c9c0f36383f2743af859174738fcbae8b508f38de8ea6b6a82b0859ed9593'
RECEIPT = '6151a3062b98b3e7240fe7b720f2ceb6d1e06afc6ff672521b020807514efc02'
K = np.sqrt(2.)


def roots(nodes, values):
    """Only isolated sign-changing roots; reject tangent/coincident ambiguities."""
    zeros = np.flatnonzero(values == 0)
    for i in zeros:
        s.require(0 < i < len(nodes)-1 and values[i-1]*values[i+1] < 0,
                  'Endpoint, tangent or coincident exact zero needs review')
    crosses = np.flatnonzero(values[:-1]*values[1:] < 0)
    interpolated = nodes[crosses] - values[crosses]*(nodes[crosses+1]-nodes[crosses])/(values[crosses+1]-values[crosses])
    return np.sort(np.r_[nodes[zeros], interpolated])


def measure(vin, left, right):
    s.require(np.all(np.diff(vin)>0) and np.all(np.isfinite([vin,left,right])), 'Invalid DC grid')
    for v in (left,right):
        s.require(np.all(np.diff(v)<=TRACE_EPS_V), 'Nonmonotone VTC')
        s.require(v.min()>vin[0] and v.max()<vin[-1], 'VTC outside strict interpolation domain')
    lx,ly=(vin-left)/K,(vin+left)/K
    rx,ry=((right-vin)/K)[::-1],((right+vin)/K)[::-1]
    s.require(np.all(np.diff(lx)>0) and np.all(np.diff(rx)>0), 'Ambiguous rotated domain')
    low,high=max(lx[0],rx[0]),min(lx[-1],rx[-1])
    u=np.union1d(lx,rx); u=u[(u>=low)&(u<=high)]
    gap=np.interp(u,lx,ly)-np.interp(u,rx,ry)
    # Independent fixed-point representation: enumerate all breakpoints of R(L(x))-x.
    preimages=[]
    for a,b,la,lb in zip(vin[:-1],vin[1:],left[:-1],left[1:]):
        if la==lb:
            continue
        knots=vin[(vin>min(la,lb))&(vin<max(la,lb))]
        preimages.extend(a+(knots-la)*(b-a)/(lb-la))
    q=np.union1d(vin,preimages)
    h=np.interp(np.interp(q,vin,left),vin,right)-q
    rotated=roots(u,gap)
    fixed=roots(q,h)
    fixed_u=(fixed-np.interp(fixed,vin,left))/K
    s.require(len(rotated)==len(fixed)==3 and np.allclose(rotated,fixed_u,atol=1e-12,rtol=0),
              'Independent root counts/positions do not agree on three intersections')
    lobes=[]
    for a,b in zip(rotated,rotated[1:]):
        inside=gap[(u>a)&(u<b)]
        s.require(inside.size>0 and np.all(inside*inside[0]>0), 'Unresolved or mixed-sign lobe')
        lobes.append(float(np.max(np.abs(inside))/K))
    s.require(min(lobes)>0, 'Collapsed lobe')
    return dict(snm_v=min(lobes),lobes_v=lobes,intersection_u_v=rotated.tolist(),
                independent_fixed_points_v=fixed.tolist(),independent_intersection_u_v=fixed_u.tolist(),
                max_root_difference_v=float(np.max(np.abs(rotated-fixed_u))),
                endpoint_gaps_v=[float(gap[0]),float(gap[-1])])


def regression():
    x=np.array([0.,1.,2.,3.,4.])
    s.require(np.allclose(roots(x,np.array([-1.,0.,1.,-1.,1.])),[1.,2.5,3.5]), 'Root regression')
    for values in ([0.,1.,2.,3.,4.],[1.,0.,1.,2.,3.],[-1.,0.,0.,1.,2.]):
        try:
            roots(x,np.array(values))
        except RuntimeError:
            continue
        raise RuntimeError('Ambiguous zero accepted')
    # Linear weak inverter has one fixed point, never a bistable result.
    try:
        measure(x,3.-x*.5,3.-x*.5)
    except RuntimeError:
        return
    raise RuntimeError('Monostable inverter accepted')


def replay():
    regression()
    manifest=s.read(SOURCE/'manifest.json'); receipt=s.read(SOURCE/'receipt.json')
    s.require(s.sha(SOURCE/'manifest.json')==MANIFEST and s.sha(SOURCE/'receipt.json')==RECEIPT, 'Sealed source identity')
    s.require(manifest['candidate_pex_sha256']==s.V7_PEX_SHA and receipt['manifest_sha256']==MANIFEST, 'Candidate identity')
    s.require(len(manifest['cases'])==len(receipt['results'])==18 and set(manifest['cases'])==set(receipt['results']), 'Case inventory')
    s.require(s.sha(SOURCE/'model_hashes.json')==manifest['model_manifest_sha256'] and len(s.read(SOURCE/'model_hashes.json'))==319, 'Model manifest identity')
    s.require(s.sha(Path(__file__).with_name('phase3_snm_measure.py'))==manifest['measurement_sha256'], 'Original measurement identity')
    results={}
    for name,case in manifest['cases'].items():
        folder=SOURCE/name; path=folder/'result.json'; old=s.read(path); summary=receipt['results'][name]
        s.require(s.sha(path)==summary['result_sha256'] and old['status']==summary['status'], 'Sealed result '+name)
        s.require(old['manifest_sha256']==MANIFEST and old['returncode']==0 and old['seed_reported']==case['seed'] and old['deck_sha256']==case['deck_sha256'], 'Simulation identity '+name)
        s.require(all(s.sha(folder/f)==digest for f,digest in old['artifacts'].items()), 'Artifact identity '+name)
        x,l,r=read_vtc(folder/'vtc.dat',manifest['vdd_v'],manifest['step_v']).T
        item=measure(x,l,r)
        if old['status']=='MEASURED':
            s.require(abs(item['snm_v']-old['snm_v'])<=1e-12, 'Previously measured SNM drift '+name)
        item.update(original_status=old['status'],original_error=old.get('error'),source_result_sha256=s.sha(path),vtc_sha256=s.sha(folder/'vtc.dat'))
        results[name]=item
    data=dict(status='DIAGNOSTIC_ONLY_REPLAY_18_OF_18',candidate=s.V7_PEX_SHA,source_manifest_sha256=MANIFEST,source_receipt_sha256=RECEIPT,script_sha256=s.sha(Path(__file__)),original_measured=11,offline_recovered=7,case_count=len(results),qualification='NOT_CHARACTERIZED',signoff_achieved=False,limitation='Sampled piecewise-linear pilot only; independent fixed-point and rotated roots agree. Original receipt stays unchanged. Finer-sweep convergence, domain approval and production Monte Carlo still required.',results=results)
    OUT.mkdir(parents=True,exist_ok=True); path=OUT/'receipt.json'
    if path.exists():
        s.require(s.read(path)==data,'Replay receipt drift')
    else:
        s.write(path,data)
    print(path,s.sha(path))
    for name,item in results.items():
        if item['original_status']=='ERROR':
            print(name,round(item['snm_v']*1000,6),'mV')


if __name__=='__main__':
    replay()
