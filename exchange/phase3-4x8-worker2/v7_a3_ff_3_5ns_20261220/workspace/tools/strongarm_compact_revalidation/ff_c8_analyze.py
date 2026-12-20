"""Apply the sealed ownership observer to c8 and check the c9 readback."""
import csv
from pathlib import Path

import numpy as np

from ff_c8_prepare import BITS, CASES, FINE, REFERENCE, STOP, TARGET, WIDE, load, save, sha
from integrated_analyzer import observers


def observe(run):
    historical = observers(REFERENCE)
    import analyze_phase3_integrated_ss as legacy
    from measure_phase3_access_disable import measure_word
    from phase3_rc_probe_report import read_waveform
    from phase3_rc_read_path import LOCAL_CLOCKS
    from review_phase3_bus_ss import Trace, review_cycles
    from run_phase3_integrated_ss import EXTRA

    fixture = load(run/'fixture.json')['cycles']
    internals = load(run/'internals.json')
    rows, columns = read_waveform(run/'waveform.dat',internals['voltage_nodes'],EXTRA,
                                 minimum_end=STOP*1e-9-1e-15)
    columns.update({k:columns[v] for k,v in load(run/'probes.json').items()})
    # The frozen observer indexes by absolute cycle. The prefix retains the witness in c7.
    previous = legacy.analyze(rows,columns,fixture[:10])
    own = review_cycles(Trace(rows,columns),fixture[:9],previous)[8]
    assert own['cycle']==8 and own['kind']=='read_to_write'
    trace = Trace(rows,columns)
    write, read = fixture[8:10]
    matrix = np.asarray(rows).T
    t = matrix[0]*1e9
    phases = [legacy.high_phase(rows,columns,rec) for rec in (write,read)]
    lanes, storage = [], []
    for bit in range(8):
        expected = (read['expected']>>bit)&1
        aliases = dict(clock=LOCAL_CLOCKS[bit], d=f'_{75+bit}_.D',
                       q='_75_.Q' if bit==0 else f'_{87+bit}_.A',sense=f'_{43-bit}_.A1')
        sv = {role:matrix[columns[alias]] for role,alias in aliases.items()}
        sv['data'] = matrix[bit+2]
        lanes.append(historical.read_lane(t,sv,expected,read['rise_ns'],read['calibration']['weak_on_ns']))
        mapping = internals['probes']['columns'][str(bit)]['voltages']['cells'][str(write['row'])]
        signals = {f'v(xdut.{name})':matrix[columns[name]] for name in internals['voltage_nodes']}
        kept = historical.state_range(t,signals,mapping,write['fall_ns']+.55,read['rise_ns']+15.55,expected)
        storage.append(dict(kept,verdict=historical.result_range(kept)))
    readback = measure_word(rows,columns,read)
    checks = [p['operation_status'] for p in previous['cycles'][8:10]]
    checks += [p['verdict'] for p in lanes+storage]
    checks += ['PASS' if all(p[key] for key in ('wl_ok','mode_ok','address_ok')) else 'FAIL' for p in phases]
    checks.append('PASS' if readback['word_verification']=='VERIFIED' else 'INCONCLUSIVO')
    # Preserve the frozen full-width c8 decision and keep this local readback separate.
    return trace, own, dict(verdict=historical.join(checks), lanes=lanes, q_qb=storage,
                             word=readback, historical_c8_c9=previous['cycles'][8:10])


def interval(trace, lo, hi):
    times = np.asarray(trace.times)
    # Include the native samples that bracket both boundaries.
    start = np.searchsorted(times,lo,side='right')-1
    end = np.searchsorted(times,hi,side='left')+1
    return slice(start,end)


def port_metrics(trace, own):
    from review_phase3_bus_ss import HIGH, LOW, LIMIT_A, bounded_current, currents, ge, le
    strong = own['strong_check']
    time = np.asarray(trace.times)
    start,end = strong['start_ns'],strong['end_ns']
    limits = dict(fine=(FINE[0]+16,FINE[1]-16), wide=(168_520_300,168_619_700))
    steps = {name:float(np.diff(time[interval(trace,a*1e-6,b*1e-6)]).max()*1000)
             for name,(a,b) in limits.items()}
    out = {}
    for bit in BITS:
        sign = 1 if (0x55>>bit)&1 else -1
        host,dut,weak = currents(trace.cols,bit,False)
        pad = bit+2
        rail = ge(pad,HIGH) if sign>0 else le(pad,LOW)
        suffix = trace.signal_window(start,end,[rail,*bounded_current(host),*bounded_current(dut)],suffix=True)
        start_idx = np.searchsorted(time,start)
        end_idx = np.searchsorted(time,suffix['first_actual_ns'],side='right') if suffix else np.searchsorted(time,end,side='right')
        local = np.asarray([row for row in trace.rows[start_idx:end_idx]])[:,[pad,host,dut,weak]]
        dt = time[start_idx:end_idx]
        active = np.abs(local[:,2])>LIMIT_A
        bad = active & ((sign*local[:,2]>0)|(sign*local[:,1]<=0))
        before = trace.rows[start_idx-1][pad]
        swing = (local[-1,0]-before)*sign
        # The already approved residual witness needs DATA already in the target band,
        # a sub-swing and a return to the floor at the first following native sample.
        residual_limits_met = ((before>=HIGH if sign>0 else before<=LOW)
                               and 0 < abs(swing) < HIGH-LOW and abs(local[1,2])<=LIMIT_A)
        out[str(bit)] = dict(
            worst_payload_overshoot_v=float(max(sign*(local[:,0]-(1.8 if sign>0 else 0.)))),
            native_above_floor_count=int(active.sum()),
            active_span_ps=float(np.ptp(dt[active])*1000) if active.any() else None,
            signed_dut_charge_fc=float(np.sum((local[1:,2]+local[:-1,2])*.5*np.diff(dt))*1e6),
            first_after_closure_dut_a=float(local[1,2]),
            signed_swing_v=float(swing), data_before_closure_v=float(before),
            residual_prerequisites_met=bool(residual_limits_met),
            rejection_samples=[dict(ns=float(t), data_v=float(d), host_a=float(h), dut_a=float(i))
                               for t,(d,h,i,w) in zip(dt[bad],local[bad])],
            charge_response=strong['bits'][bit]['charge_response'] is not None,
            quiet_suffix=suffix)
    return dict(closure=own['host_closure'], max_native_step_ps=steps, bits=out)


def segment(path, output, start, end):
    with path.open() as src, output.open('w') as dst:
        dst.write(src.readline())
        for line in src:
            if start <= float(line.split(maxsplit=1)[0])*1e9 <= end:
                dst.write(line)


def model_components(run, trace):
    """Native BSIM4 observations and explicit PEX charge, each kept separate."""
    probes = load(TARGET/'instrumentation.json')
    low, high = 168.520, 168.620
    full = np.asarray(trace.times)
    times = full[(full>=low)&(full<=high)]*1e-9
    s = {}
    for i in range(0,len(probes['vectors']),70):
        name = 'currents.dat' if i==0 else f'mos_part_{i//70:02}.dat'
        crop = run/f'takeover_{name}'
        segment(run/name,crop,low,high)
        with crop.open() as f:
            header = f.readline().lower().split()
        batch = probes['vectors'][i:i+70]
        assert len(header)==len(set(header)) and header[0]=='time'
        needed = [header.index(v.lower()) for v in batch]
        cut = np.loadtxt(crop,skiprows=1)
        assert cut.shape==(len(times),len(header)) and np.isfinite(cut).all()
        assert np.allclose(times,cut[:,0],rtol=0,atol=1e-21)
        s.update(zip(batch,cut[:,needed].T))
    dt = np.diff(times)
    fields = ['bit','start_s','end_s','pex_displacement_avg_a','output_endpoint_charge_rate_model_a',
              'channel_id_abs_sum_avg_a','junction_abs_sum_avg_a','gate_and_gidl_abs_sum_avg_a']
    mean = lambda a: (a[1:]+a[:-1])/2
    zero = np.zeros(len(times))
    with (run/'component_intervals.csv').open('w',newline='') as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        for bit, config in probes['bits'].items():
            q_ext = sum((v['ff']*1e-15*(s.get(v['vectors'][0],zero)-s.get(v['vectors'][1],zero))
                         for v in config['crossing_caps'].values()), zero)
            q_out = zero.copy()
            channel, junction, leak = zero.copy(),zero.copy(),zero.copy()
            for dev in config['devices'].values():
                vec = dev['vectors']
                def vec_abs(*keys):
                    return sum((np.abs(s[vec[k]]) for k in keys),zero)
                q_out += s[vec['q'+dev['output_terminal']]]
                channel += vec_abs('id')
                junction += vec_abs('ibd','ibs')
                leak += vec_abs('igidl','igisl','igd','igs','igcd','igcs')
            writer.writerows(zip([bit]*len(dt),times[:-1],times[1:],np.diff(q_ext)/dt,
                                 np.diff(q_out)/dt,mean(channel),mean(junction),mean(leak)))


def analyze(run):
    sim = load(run/'simulation.json')
    if sim['status']!='COMPLETED':
        return dict(verdict='INCONCLUSIVO',reason=sim['termination'])
    for filename,key in [('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),
                         ('ngspice.log','log_sha256')]:
        assert sha(run/filename)==sim[key],filename
    trace, own, readback = observe(run)
    metrics = port_metrics(trace,own)
    save(run/'raw_ownership_c8.json',own)
    save(run/'readback_c9.json',readback)
    save(run/'port_metrics.json',metrics)
    model_components(run,trace)
    segment(run/'waveform.dat',run/'waveform_c8_to_readback.dat',163.9,STOP)
    return dict(verdict=own['verdict'], readback=readback['verdict'],
                max_native_step_ps=metrics['max_native_step_ps'])


if __name__ == '__main__':
    import sys
    path = Path(sys.argv[1]).resolve()
    save(path/'decision.json',analyze(path))
