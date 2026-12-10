"""Measure bounded static power and signed effective input charge."""
import argparse
import hashlib
import json
from pathlib import Path

import numpy as np

from build import require

# Limits apply to this diagnostic only. Current limit retains the historical floor.
PAD_V = .010
BUS_A = 50e-6
SETTLE_A = .1e-6


def integral(y,x):
    return np.sum((y[1:]+y[:-1])*np.diff(x)*.5)


def close(a,b,rel,absolute):
    return abs(a-b) <= max(absolute,rel*max(abs(a),abs(b)))


def measure(t, data, plan, *, partial=False):
    require(np.all(np.diff(t)>0) and abs(t[-1]-plan['horizon_ns'])<1e-5, 'waveform horizon/time')
    require(all(np.isfinite(v).all() for v in data.values()), 'non-finite samples')

    def window(a,b):
        inside = t[(t>a)&(t<b)]
        require(len(inside)>=3 and t[0]<=a<b<=t[-1], f'insufficient native samples {a}–{b} ns')
        return np.r_[a,inside,b]

    def sample(key,x):
        return np.interp(x,t,data[key])

    def rail(key,x,v):
        return bool(np.max(np.abs(sample(key,x)-v))<=PAD_V)

    def mean(key,x):
        return float(integral(sample(key,x),x)/(x[-1]-x[0]))

    def bus_off(x,exclude=None):
        return all(np.max(np.abs(sample(f'i(v_dut{i})',x)))<=BUS_A
                   for i in range(8) if f'DATA{i}'!=exclude)

    def host_off(x):
        return rail('v(host_en)',x,0) and rail('v(host_weak_en)',x,0) and all(
            np.max(np.abs(sample(f'i(v_sense_{kind}{i})',x)))<=BUS_A
            for i in range(8) for kind in ('host','weak'))

    a,b = plan['static_ns']
    x = window(a,b)
    power = -data['v(vdd)']*data['i(vdd_src)']
    halves = [window(a,(a+b)/2),window((a+b)/2,b)]
    p = [float(integral(np.interp(y,t,power),y)*1e-9/((y[-1]-y[0])*1e-9)) for y in halves]
    static_isolated = (all(rail(f'v({pin.lower()})',x,v) for pin,v in plan['static_levels'].items())
                 and rail('v(vdd)',x,1.8) and rail('v(vss)',x,0) and host_off(x) and bus_off(x))
    excursion = float(np.ptp(np.interp(x,t,power)))
    static_ok = static_isolated and close(*p,.02,1e-9) and (
        excursion<=max(.05*max(map(abs,p)),2e-9)) and all(v>=0 for v in p)
    readbacks = []
    for r in plan['readback']:
        y = window(r['start_ns'],r['end_ns'])
        actual = []
        for i in range(8):
            v = sample(f'v(data{i})',y)
            actual.append(1 if min(v)>=1.44 else 0 if max(v)<=.36 else None)
        ok = (host_off(y) and rail('v(csb)',y,0) and rail('v(oeb)',y,0) and rail('v(web)',y,1.8)
              and all(rail(f'v(addr{i})',y,1.8*((r['address']>>i)&1)) for i in range(2))
              and all(v==((r['word']>>i)&1) for i,v in enumerate(actual)))
        readbacks.append(r | dict(bits_lsb_first=actual,passed=ok))
    read_ok = len(readbacks)==4 and all(r['passed'] for r in readbacks)
    pins = {}
    for pin,e in plan['pulse_windows'].items():
        edges = {}
        for n,t0 in enumerate((e['first_ns'],e['second_ns'])):
            low = e['baseline_v'] if n==0 else 1.8-e['baseline_v']
            high = 1.8-low
            pad = f'v({pin.lower()})'
            after_start, after_end = e.get('post_baseline_ns',(3.2,4))
            before, after = window(t0-.8,t0-.1),window(t0+after_start,t0+after_end)
            ib,ia = [mean(e['current'],z)*e['sign'] for z in (before,after)]
            def charge(duration):
                grid = np.union1d(window(t0,t0+duration), [round(t0+.05, 5)])
                baseline = ib+(ia-ib)*np.clip((grid-t0)/.05,0,1)
                return float(integral(e['sign']*sample(e['current'],grid)-baseline, grid)*1e-9)

            y = window(t0-.8,t0+after_end) if partial else window(t0,t0+4)
            q, short_q = charge(4), charge(3)
            swing = mean(pad,after)-mean(pad,before)
            ceff = q/swing if abs(swing)>1 else None
            deviations = [float(np.max(np.abs(e['sign']*sample(e['current'],z)-v)))
                          for z,v in ((before,ib),(after,ia))]
            steady = all(d<=max(SETTLE_A,.02*abs(i)) for d,i in zip(deviations,(ib,ia)))
            levels = plan['static_levels'] | {f'DATA{i}':0 for i in range(8)}
            quiet = all(rail(f'v({p.lower()})',y,v) for p,v in levels.items() if pin!=p)
            guards = (bus_off(y,pin) and rail('v(host_en)',y,1.8) and rail('v(host_weak_en)',y,0)
                      and rail('v(vdd)',y,1.8) and rail('v(vss)',y,0) and quiet
                      and all(abs(i)<=BUS_A for i in (ib,ia))
                      and all(np.max(np.abs(sample(f'i(v_sense_weak{i})',y)))<=BUS_A for i in range(8)))
            if partial:
                guards = guards and all(
                    np.max(np.abs(sample(f'i(v_sense_host{i})',y)))<=BUS_A
                    for i in range(8) if f'DATA{i}'!=pin)
            extended = charge(e['extended_charge_ns']) if 'extended_charge_ns' in e else None
            agreement = close(q,short_q,.02,.05e-15) and (
                extended is None or close(q,extended,.02,.05e-15))
            passed = (steady and guards and rail(pad,before,low) and rail(pad,after,high)
                      and agreement and ceff is not None and ceff>0)
            edges['rise' if high>low else 'fall'] = dict(
                passed=passed, settled=steady, guard=guards, q_c=q, short_q_c=short_q,
                swing_v=swing, baseline_a=[ib,ia], diagnostic_f=ceff,
                effective_f=ceff if passed and read_ok and (partial or static_ok) else None)
            if partial:
                edges['rise' if high>low else 'fall'].update(
                    baseline_deviation_a=deviations, charge_agreement=agreement, extended_q_c=extended)
        pins[pin]=edges
    status = 'PASS' if (static_ok and read_ok and all(
        r['passed'] for e in pins.values() for r in e.values())) else 'INCONCLUSIVE'
    result = dict(status=status, static=dict(passed=static_ok, halves_w=p,
                  power_w=sum(p)/2 if static_ok and read_ok else None), readbacks=readbacks, pins=pins)
    if partial:
        result['functional_status'] = 'PASS' if read_ok else 'FUNCTIONAL_FAILED'
        result['status'] = result['functional_status'] if not read_ok else (
            'PASS' if status=='PASS' else 'CHARACTERIZATION_GAPS')
        result['static'].update(isolated=static_isolated, excursion_w=excursion)
    return result


def read_export(case, sim, name, vectors=None):
    with (case/f'{name}.dat').open('rb') as f:
        require(hashlib.file_digest(f,'sha256').hexdigest()==sim[f'{name}_sha256'], name)
        f.seek(0)
        cols=f.readline().decode().lower().split()
        samples=np.loadtxt(f,ndmin=2)
    require(bool(cols) and cols[0]=='time' and len(cols)==len(set(cols))==samples.shape[1],
            f'{name}: column schema')
    if vectors is not None:
        require(cols[1:]==vectors, f'{name}: unexpected vectors')
    require(len(samples)>=4 and np.isfinite(samples).all(), f'{name}: finite native samples')
    t=samples[:,0]*1e9
    require(abs(t[0])<=1e-5 and np.all(np.diff(t)>0), f'{name}: native time')
    return t, dict(zip(cols[1:],samples[:,1:].T))


def load_waveform(case, plan, sim):
    require(not sim['errors'] and sim['returncode']==0, 'monitor receipt')
    t, data = read_export(case, sim, 'waveform', plan.get('vectors'))
    tc, currents = read_export(case, sim, 'currents', ['v(vdd)', 'i(vdd_src)'])
    require(abs(t[-1]-plan['horizon_ns'])<=1e-5 and np.array_equal(t,tc)
            and all(np.array_equal(data[k],v) for k,v in currents.items()), 'exports disagree')
    return t, data


def failed_simulation(sim):
    return bool(sim.get('errors')) or (sim.get('termination')=='PROCESS_EXIT' and
                                       (sim.get('returncode') or 0)>0)


def analyze(case, *, reanalyze_v3=False):
    plan=json.loads((case/'plan.json').read_text())
    sim=json.loads((case/'simulation.json').read_text())
    if sim['status']!='COMPLETED':
        status = 'SIMULATION_FAILED' if failed_simulation(sim) else 'INCOMPLETE'
        return dict(status=status, simulation=sim)
    t, data = load_waveform(case, plan, sim)
    if plan.get('kind')=='pilot':
        settled=t>=plan['horizon_ns']-.5
        rails=dict(vdd=1.8,vss=0,clk=0,csb=1.8,oeb=1.8,web=1.8,addr0=0,addr1=0,
                   host_en=0,host_weak_en=0)
        checks = {pin: bool(np.max(np.abs(data[f'v({pin})'][settled]-v))<=PAD_V)
                  for pin,v in rails.items()}
        passed = np.count_nonzero(settled)>=3 and all(checks.values())
        return dict(status='PASS' if passed else 'INCONCLUSIVE', kind='pilot',
                    end_ns=float(t[-1]), native_samples=len(t), final_rails=checks,
                    electrical_measurements=0)
    return measure(t,data,plan,partial=reanalyze_v3 or plan.get('version')==4)


if __name__ == '__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('case',type=Path)
    case=p.parse_args().case
    print(json.dumps(analyze(case), indent=2, allow_nan=False))
