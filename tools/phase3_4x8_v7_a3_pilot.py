#!/usr/bin/env python3
"""Prepare isolated SS v7 clock-width diagnostic decks; no electrical admission."""
from pathlib import Path
import shutil
import sys
import phase3_4x8_supervisor as s
import phase3_4x8_v7_a2_ss_pilot as source

OUT = s.BASE/'v7_a3_clock_pilot_20261212'
WIDTHS = ((10,10),(8,10),(10,8),(8,8))


def schedule(high, low):
    p = source.schedule()
    period = high + low
    for c in p['cycles']:
        rise = 10 + period*c['cycle']
        fall = rise+high
        c.update(rise_ns=rise, fall_ns=fall, start_ns=rise-5.5,
                 end_ns=rise+period-5.5,
                 control_start_ns=rise-5 if c['kind']=='write' else rise-3)
        if c['kind']=='write':
            c.update(host_enable_ns=rise-3.5, host_payload_ns=rise-4.9,
                     host_off_ns=fall+1)
            s.require(c['host_off_ns']+.05 < rise+period-5,
                      'Host release must precede earliest next control')
        if c['kind'] in ('read','prime'):
            c['calibration'] = dict(weak_on_ns=fall+low-4)
        s.require(c['start_ns'] < rise < fall < c['end_ns'], 'Invalid cycle window')
    p['stop_ns'] = p['cycles'][-1]['end_ns']+1
    p['conditions'].update(period_ns=period,duty_cycle=high/period)
    for key in ('target_cycle','target_bit','expected_target_word','previous_target_word','timing_reference'):
        p.pop(key)
    p.update(programmed_high_ns=high, programmed_low_ns=low,
             timing_reference='Public CLK 50% crossings; report measured high, low and period.',
             required_witnesses=['complete native waveform and unique clock edges',
                 'all four rows written and read back, complementary consecutive reads',
                 '32-bit retention, address/mode/WL, internal capture, host ownership',
                 'read valid before next control or clock; no artificial reset or IC'],
             qualification='DIAGNOSTIC_ONLY')
    return p


def prepare():
    s.require(s.sha(source.V7_BATCH/'manifest.json')==source.V7_MANIFEST_SHA,'Source manifest')
    manifest=s.read(source.V7_BATCH/'manifest.json')
    pre=s.read(source.SOURCE/'preflight.json')
    s.require(s.sha(source.SOURCE/'preflight.json')==manifest['cases']['SS-50ps-5ff']['preflight_sha256'],'Source preflight')
    s.require(pre['physical_pex_sha256']==s.V7_PEX_SHA and all(s.sha(source.SOURCE/n)==h for n,h in pre['outputs'].items()),'Source identity')
    s.require(len(s.read(source.SOURCE/'model_hashes.json'))==319,'Model count')
    sys.path.insert(0,str(s.V7/'tools/strongarm_nominal'))
    from nominal_prepare import waveform_sources
    cases={}
    for high,low in WIDTHS:
        plan=schedule(high,low)
        points=waveform_sources(plan)
        clk=points['CLK']
        rises=[b[0]-0.025 for a,b in zip(clk,clk[1:]) if a[1]==0 and b[1]==1]
        falls=[b[0]-0.025 for a,b in zip(clk,clk[1:]) if a[1]==1 and b[1]==0]
        s.require(len(rises)==len(falls)==len(plan['cycles']), 'Clock edge count')
        s.require(all(abs(b-a-high)<1e-9 for a,b in zip(rises,falls)), 'High width')
        s.require(all(abs(b-a-low)<1e-9 for a,b in zip(falls,rises[1:])), 'Low width')
        name=f'SS-high{high}ns-low{low}ns'
        run=OUT/name/'SS'; run.mkdir(parents=True,exist_ok=True)
        deck=source.replace_sources((source.SOURCE/'bench.spice').read_text(),points,plan['stop_ns'])
        for n in source.INPUTS:
            if not (run/n).exists(): shutil.copyfile(source.SOURCE/n,run/n)
            s.require(s.sha(run/n)==s.sha(source.SOURCE/n),'Copied input '+n)
        values={'bench.spice':deck,'schedule.json':plan,'config.json':dict(**plan['conditions'],timeout_s=9000,memory_mb=3072)}
        for n,value in values.items():
            if (run/n).exists():
                s.require((run/n).read_text()==value if n=='bench.spice' else s.read(run/n)==value,'Existing '+n+' drift')
            elif n=='bench.spice': (run/n).write_text(value)
            else:s.write(run/n,value)
        pf=dict(gate='PENDING_VARIABLE_CLOCK_OBSERVER',execution_eligible=False,physical_pex_sha256=s.V7_PEX_SHA,stop_ns=plan['stop_ns'],outputs={n:s.sha(run/n) for n in (*source.INPUTS,*values)})
        if (run/'preflight.json').exists():s.require(s.read(run/'preflight.json')==pf,'Preflight drift')
        else:s.write(run/'preflight.json',pf)
        cases[name]=dict(preflight_sha256=s.sha(run/'preflight.json'),high_ns=high,low_ns=low,period_ns=high+low)
    data=dict(candidate=s.V7_PEX_SHA,image=manifest['image'],source_manifest_sha256=source.V7_MANIFEST_SHA,model_manifest_sha256=s.sha(source.SOURCE/'model_hashes.json'),runner_sha256=s.sha(Path(__file__)),waveform_source_sha256=s.sha(s.V7/'tools/strongarm_nominal/nominal_prepare.py'),status='PREPARED_PENDING_OBSERVER',qualification='DIAGNOSTIC_ONLY',execution_eligible=False,signoff_achieved=False,cases=cases)
    path=OUT/'manifest.json'
    if path.exists():s.require(s.read(path)==data,'Manifest drift')
    else:s.write(path,data)
    print(path,s.sha(path),len(cases),'cases')

if __name__=='__main__':prepare()
