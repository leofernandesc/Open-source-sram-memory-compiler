"""Run archived acceptance observers and keep supplemental diagnostics separate."""
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

import numpy as np

from compact_prepare import OUT, PHASE, REF, baseline, load, save, sha


def supplemental(run, result):
    from review_phase3_bus_ss import (
        Trace, EXTRA, OUTPUT_ENABLES, HIGH, LOW, LIMIT_A, WITNESS_NS, CONTROL_OFF,
        currents, ge, le, bounded_current,
    )
    from phase3_rc_probe_report import read_waveform

    observations = load(run/'revised_ownership.json')
    eligible = [r for r in observations if r['verdict']=='INCONCLUSIVO' and r['operation']=='write'
                and r['release_verified'] and not r['overlap']]
    if not eligible:
        return {}
    rows, cols = read_waveform(run/'waveform.dat', load(run/'internals.json')['voltage_nodes'],
                               EXTRA, minimum_end=370e-9-1e-15)
    cols.update({k: cols[v] for k,v in load(run/'probes.json').items()})
    trace = Trace(rows, cols)
    evidence = {}
    for record in eligible:
        cycle = record['cycle']
        gap = record.get('initial_idle_bridged') or record.get('conductance_gap_isolated')
        probe = record.get('initial_idle_probe') or record.get('probe')
        if not (gap and probe and gap['samples'] >= 3 and
                gap['last_actual_ns'] - gap['first_actual_ns'] >= .05 and
                (record.get('initial_idle_probe') or record['conduction_verified']) and
                all(bit.get('release') for bit in probe['bits'])):
            continue
        window = record['strong_check']
        start, end = window['start_ns'], window['end_ns']
        index = int(np.searchsorted(trace.times, start))
        if not (index and index < len(trace.times)-1 and trace.times[index] == start and
                window['weak_host_off'] and not window['overlap']):
            continue
        prior, following = trace.times[index-1], trace.times[index+1]
        bit_evidence = []
        for bit, original in enumerate(window['bits']):
            host, dut, weak = currents(cols, bit, False)
            pad, te = bit+2, cols[OUTPUT_ENABLES[bit]]
            target = (result['cycles'][str(cycle)]['expected'] >> bit) & 1
            rail = [ge(pad,HIGH) if target else le(pad,LOW)]
            quiet = [*bounded_current(host), *bounded_current(dut)]
            suffix = trace.signal_window(start,end,[*rail,*quiet],suffix=True)
            if (not suffix or not original['disabled_gate'] or not original['strong_host_on'] or
                original['sustained_opposition'] or
                not trace.through(start,end,[ge(te,HIGH),le(cols['v(HOST_WEAK_EN)'],CONTROL_OFF)])):
                break
            settle = suffix['first_actual_ns']
            if not trace.through(max(settle, following),end,[*rail,*quiet]):
                break
            if original['charge_response'] is None:
                swing = trace.value(settle,pad)-trace.value(prior,pad)
                terminal = trace.value(start,dut)
                host_peak = trace.value(start,host)
                valid = (0 < abs(swing) < HIGH-LOW and abs(terminal)>LIMIT_A and
                         host_peak*swing>0 and terminal*swing<0 and
                         following-start<=WITNESS_NS and abs(trace.value(following,dut))<=LIMIT_A and
                         (trace.value(prior,pad)>=HIGH if target else trace.value(prior,pad)<=LOW))
                if not valid:
                    break
            else:
                swing = None
            bit_evidence.append(dict(bit=bit, release=probe['bits'][bit]['release'],
                 native_bracket_ns=[prior,start,following], pad_delta_v=swing,
                 dut_a=trace.value(start,dut), host_a=trace.value(start,host),
                 weak_a=trace.value(start,weak), quiet_suffix=suffix))
        if len(bit_evidence)==8:
            evidence[str(cycle)] = dict(raw=record['verdict'], complementary='PASS',
                                       isolation=gap, bits=bit_evidence)
    return evidence


def vectors(run, stage):
    if stage == 'c250':
        probes = load(run/'map.json')['probes']
    else:
        probes = load(run/'internals.json')['probes']
    columns = {int(bit): col['voltages'] for bit,col in probes['columns'].items()}
    names = dict(trunk=probes['control']['trunk'], clk='v(clk)')
    if 'driver_terminal' in probes['control']:
        names['driver'] = probes['control']['driver_terminal']
    for bit, col in columns.items():
        for key in ('sclk','vdd','vss'):
            names[f'{key}{bit}'] = col[key]
    names.update({k:columns[7][k] for k in ('bl','blb')})
    if (run/'diagnostics.json').is_file():
        names.update(load(run/'diagnostics.json'))
    elif stage=='c250':
        old = load(run/'map.json')['analysis_aliases']
        names.update({f'wl{i}':old[f'v(xdut.{code})'] for i,code in
                      enumerate(('rc8059','rc8084','rc8109','rc7944'))})
    else:
        mapped = load(run/'probes.json')
        for i in range(4):
            suffix = f'.wl_driver_{i}.WL' if i<3 else '.bitcell_6t_24.WL'
            label, = [x for x in mapped if x.endswith(suffix)]
            names[f'wl{i}'] = f'v(xdut.{mapped[label]})'
    return names


def diagnostics(run, stage):
    wave = run/'waveform.dat'
    expected = load(run/'simulation.json')['waveform_sha256']
    assert sha(wave) == expected
    with wave.open() as stream:
        header = stream.readline().lower().split()
    mapping = vectors(run,stage)
    names = [name for name,label in mapping.items() if label.lower() in header]
    table = np.loadtxt(wave, skiprows=1, usecols=[0, *(header.index(mapping[k].lower()) for k in names)])
    t = table[:,0]*1e9
    values = dict(zip(names, table[:,1:].T))
    if stage == 'integrated':
        windows = [(str(c['cycle']), c['rise_ns']-.1, c['fall_ns']-.01, c['row'])
                   for c in load(run/'fixture.json')['cycles'] if c['operation'] in ('read','write')]
    else:
        analysis = load(run/'analysis.json')
        from analyze_variant import existing_observers
        observer, _ = existing_observers(REF/"build/phase3")
        windows = [(str(key), start-.1, start+19.9, row)
                   for key,(start,row,_) in observer.READS.items()]
    result = {}
    for key, start, end, row in windows:
        use = (t>=start)&(t<=end)
        tt = t[use]
        if len(tt)<2:
            continue
        def crossing(name):
            if name not in values:
                return None
            yy = values[name][use]
            hit = np.flatnonzero((yy[:-1]<.9)&(yy[1:]>=.9))
            if not len(hit):
                return None
            j = hit[0]
            return float(tt[j]+(.9-yy[j])*(tt[j+1]-tt[j])/(yy[j+1]-yy[j]))
        wl_in, wl, clk = (crossing(n) for n in (f'wl_in{row}',f'wl{row}','clk'))
        sclk = [crossing(f'sclk{i}') for i in range(8)]
        result[key] = dict(row=row, sclk50_ns=sclk, trunk50_ns=crossing('trunk'),
            sclk_skew_ps=(max(sclk)-min(sclk))*1000 if None not in sclk else None,
            wl50_ns=wl, wl_input50_ns=wl_in, wl_from_clk_ns=wl-clk if None not in (wl,clk) else None,
            wl_propagation_ns=wl-wl_in if None not in (wl,wl_in) else None,
            col7_bl_minus_blb_mv_at_sclk50=(float(np.interp(sclk[7],t,values['bl']-values['blb']))*1000
                                          if sclk[7] is not None else None),
            rails_v=[dict(vdd_min=float(values[f'vdd{i}'][use].min()),
                          vss_max=float(values[f'vss{i}'][use].max())) for i in range(8)])
    analysis = load(run/'analysis.json')
    measured = analysis['reads'] if stage=='c250' else analysis['cycles']
    for key, observation in result.items():
        lanes = measured[key].get('lanes', [])
        observation['d_margin_to_capture_ns'] = [lane.get('d_correct_margin_ns') for lane in lanes]
    return dict(waveform_sha256=expected, cycles=result)


def analyze(run, stage):
    if stage=='c250':
        spec = spec_from_file_location(
            'strongarm_compact_campaign', Path(__file__).resolve().with_name('campaign.py'))
        campaign = module_from_spec(spec)
        spec.loader.exec_module(campaign)
        import analyze_c250
        analyze_c250.PINNED = load(OUT/'manifest.json')['identity']
        analyze_c250.reverify = lambda _physical, case: campaign.verify_case(case)
        analyze_c250.evaluate(REF/'build/phase3', PHASE, None, run)
    else:
        from integrated_analyzer import analyze as archived
        archived(run)
    raw = load(run/'qualification.json')
    sim = load(run/'simulation.json')
    if sim['status'] != 'COMPLETED':
        return dict(raw=raw, gate='INCONCLUSIVE')
    analysis = load(run/'analysis.json')
    ownership = supplemental(run, analysis) if stage=='integrated' else {}
    if ownership:
        save(run/'ownership_complementary.json', dict(waveform_sha256=sim['waveform_sha256'],
             currents_sha256=sim['currents_sha256'], raw_observer_sha256=sha(run/'revised_ownership.json'),
             cycles=ownership))
    if stage=='integrated':
        cycles = analysis['cycles']
        flags = [item['verdict'] for item in cycles.values()]
        flags += [item['ownership'] if key not in ownership else 'PASS' for key,item in cycles.items()]
        gate = 'FAIL' if 'FAIL' in flags else 'PASS' if flags and set(flags)=={'PASS'} else 'INCONCLUSIVE'
    else:
        verdict = raw['verdict']
        gate = 'PASS' if verdict==f'PHYSICAL_UNIFORM_C250_PASS_{run.name}' else (
            'FAIL' if verdict==f'PHYSICAL_UNIFORM_C250_FAIL_{run.name}' else 'INCONCLUSIVE')
    old = baseline(stage,run.name)
    for filename, digest in load(OUT/'manifest.json')['comparisons'][f'{stage}/{run.name}'].items():
        assert sha(old/filename)==digest
    decision = dict(raw=raw, gate=gate, ownership_complementary=sorted(ownership))
    save(run/'decision.json', decision)
    observed = diagnostics(run,stage)
    previous = diagnostics(old,stage) if (old/'waveform.dat').is_file() else {'status':'NOT_OBSERVED'}
    deltas = {}
    for key, current in observed['cycles'].items():
        reference = previous.get('cycles', {}).get(key, {})
        deltas[key] = {metric:current[metric]-reference[metric] for metric in
                       ('sclk_skew_ps','wl_from_clk_ns','col7_bl_minus_blb_mv_at_sclk50')
                       if current.get(metric) is not None and reference.get(metric) is not None}
    save(run/'vs_macro_r05.json',dict(raw_candidate=raw, raw_macro_r05=load(old/'qualification.json'),
                                    candidate=observed, macro_r05=previous, delta=deltas,
                                    method='50% de 1,8 V, interpolação no bracket nativo; diagnóstico'))
    return decision


if __name__ == '__main__':
    run = Path(sys.argv[2]).resolve()
    decision = analyze(run, sys.argv[1])
    save(run/'decision.json', decision)
    print(decision)
