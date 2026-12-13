"""Replay historical access and probe observers on the nominal joint fixture."""
import csv
from pathlib import Path
import sys

from nominal_prepare import CONDITIONS, DIGEST, OUT, load, save, sha
from integrated_analyzer import observers
from phase3.contract import FIELDS, normalize

SLEW_METRIC = 'tOUTPUT_SLEW'  # Kept in the extension table until the common contract is revised.


class Results:
    def __init__(self, run):
        self.run=run
        self.items=[]
        self.gates=[]

    def gate(self,name,ok):
        self.gates.append(dict(check=name,pass_=bool(ok)))
        return bool(ok)

    def point(self,c,operation,metric,unit,value,*,bit=None,transition='na',basis=None,
              control=None, reason='',definition,edge_s=None,reference_s=None):
        if value is not None and metric!=SLEW_METRIC:
            value,unit=normalize(value,unit,metric)
        run_id=self.run.parent.name+'_'+self.run.name.lower()
        key=f'c{c["cycle"]:03}_{metric.lower()}_{bit if bit is not None else "word"}'
        key += f'_{basis}' if basis else ''
        row=dict(run_id=run_id,configuration='4x8',corner=self.run.name.lower(),
                 vdd_v=1.8,temp_c=27,operation=operation,metric=metric,bit=bit,value=value,unit=unit,
                 status='PASS' if value is not None else 'NOT_CHARACTERIZED',
                 transition=transition,measure=key,reason=reason if value is None else '')
        self.items.append(dict(row,cycle=c['cycle'],address=c['row'],pattern=c.get('pattern'),
             expected=c.get('expected'),definition=definition,basis=basis,control=control,
             observed_edge_s=edge_s,reference_edge_s=reference_s))


def observations(run):
    from phase3_rc_probe_report import read_waveform
    from phase3_rc_characterization import PUBLIC
    from review_phase3_bus_ss import Trace
    from run_phase3_integrated_ss import EXTRA
    from analyze_triple import ROW_WL, V
    from phase3_rc_read_path import WORDLINES

    aliases=load(run/'probes.json')
    nodes=load(run/'voltage_nodes.json')
    rows,cols=read_waveform(run/'waveform.dat',nodes,EXTRA,
        minimum_end=load(run/'schedule.json')['stop_ns']*1e-9-1e-15)
    # The archived parser verifies PUBLIC order but returns indices only for EXTRA and internal nodes.
    cols.update({signal: index for index, signal in enumerate(PUBLIC, 1)})
    cols.update({k:cols[v] for k,v in aliases.items() if v in cols})
    import numpy as np
    mat=np.asarray(rows).T
    signals={f'v(xdut.{name})':mat[cols[name]] for name in nodes}
    signals.update({V(old):mat[cols[label]] for old,label in zip(ROW_WL,WORDLINES)})
    return Trace(rows,cols),mat[0]*1e9,signals


def read_metrics(trace,c,r):
    from measure_phase3_access_disable import measure_word
    from phase3_rc_characterization import crossing, valid_suffix_start
    from analyze_phase3_integrated_ss import high_phase
    from review_phase3_bus_ss import CONTROL_OFF, LIMIT_A, bounded_current, currents, le
    rows,cols=trace.rows,trace.cols
    detail=measure_word(rows,cols,c)
    phase=high_phase(rows,cols,c)
    end=detail['observation_end_s']
    fall=detail['clk_fall50_s']
    blank=[le(cols['v(HOST_WEAK_EN)'],CONTROL_OFF)]
    for bit in range(8):
        host,_,weak=currents(cols,bit,False)
        blank+=bounded_current(host)+bounded_current(weak)
    clean=trace.through(fall*1e9,end*1e9,blank)
    word_ok=(detail['word_verification']=='VERIFIED' and all(phase[k] for k in ('wl_ok','mode_ok','address_ok')) and clean)
    writes=[]
    if c['kind']=='read':
        for b,obs in enumerate(detail['bits']):
            target=(c['expected']>>b)&1
            previous=(c['previous_word']>>b)&1
            assert previous!=target
            direction='rise' if target else 'fall'
            d=2+b
            marks=[crossing(rows,d,fall,end,v,direction) for v in
                   ((.36,.9,1.44) if target else (1.44,.9,.36))]
            stable=valid_suffix_start(rows,d,fall,end,target)
            valid=word_ok and obs['transition']==direction and all(len(v)==1 for v in marks)
            if valid:
                low,mid,high=(m[0] for m in marks)
                valid=(obs['local_capture_s'] <= low < mid < high and stable is not None
                       and stable<=high+1e-15)
            writes.append((b,direction,marks,valid))
        word_ok &= all(x[-1] for x in writes)
        access=(max(detail['word_verified_from_s'],*(m[2][0] for _,_,m,_ in writes))-
                detail['clk_rise50_s']) if word_ok else None
        r.point(c,'read','tACCESS','s',access,definition='public rising CLK50 to new word in 20/80% bands, held to end',
                reference_s=detail['clk_rise50_s'],reason='word, capture or transition window unverified')
        for b,direction,marks,valid in writes:
            r.point(c,'read','tCLK_TO_DATA','s',marks[1][0]-fall if valid else None,
                    bit=b,transition=direction,definition='public falling CLK50 to unique DATA50, new bit verified through end',
                    edge_s=marks[1][0] if valid else None,reference_s=fall,
                    reason='clock edge, data thresholds or functional observation invalid')
            r.point(c,'read',SLEW_METRIC,'s',marks[2][0]-marks[0][0] if valid else None,
                    bit=b,transition=direction,definition='DATA20→80% (rise) or DATA80→20% (fall), unique ordered crossings',
                    edge_s=marks[2][0] if valid else None,reference_s=marks[0][0] if valid else None,
                    reason='data slew not established')
    r.gate(f'c{c["cycle"]}: captured public read',word_ok)
    return word_ok,detail


def output_metrics(trace,c,r):
    from review_phase3_bus_ss import inspect_probe, probe_transition, ge, le, CONTROL_OFF, bounded_current, currents
    cols=trace.cols
    control=c['control']
    ctrl=cols[f'v({control})']
    disabled=(control!='WEb')
    turnoff=trace.edge(f'v({control})',c['disable_ns'],c['disable_ns']+.1,.9,disabled)
    turnon=trace.edge(f'v({control})',c['enable_ns'],c['enable_ns']+.1,.9,not disabled)
    start=c['probe_on_ns']+.1
    release_end=c['enable_ns']-.05
    end=c['probe_off_ns']-.05
    fixed=[le(cols['v(HOST_EN)'],CONTROL_OFF),ge(cols['v(HOST_WEAK_EN)'],CONTROL_OFF),ge(cols['_84_.Q'],1.44),
           le(cols['_83_.Q'],.36)]
    for other,b in [('CSb',0),('OEb',0),('WEb',1)]:
        if other!=control:
            fixed.append(ge(cols[f'v({other})'],1.44) if b else le(cols[f'v({other})'],.36))
    for b in range(8):
        q=cols['_75_.Q' if b==0 else f'_{87+b}_.A']
        fixed.append(ge(q,1.44) if (c['expected']>>b)&1 else le(q,.36))
        fixed+=bounded_current(currents(cols,b,False)[0])
    held=trace.through(start,end,fixed)
    all_ok=[]
    details=[]
    proof=probe_transition(trace,c['expected']^255,start,turnoff,release_end)
    for b,off in enumerate(proof['bits']):
        bit=(c['expected']>>b)&1
        first=inspect_probe(trace,b,1-bit,turnon,end,c['probe_off_ns']-.01,True)
        dis=off['release']['first_actual_ns'] if held and off['conduction'] and off['release'] else None
        en=first['conduction']['first_actual_ns'] if dis is not None and first['conduction'] else None
        details.append(dict(bit=b,disable=off,enable=first['conduction']))
        for tag,anchor,event,edge in [('DIS',turnoff,dis,'rise' if disabled else 'fall'),
                                      ('ENABLE',turnon,en,'fall' if disabled else 'rise')]:
            metric='tDATA_DISABLE' if tag=='DIS' else 'tDATA_ENABLE'
            r.point(c,'bus',metric,'s',(event-anchor)*1e-9 if event is not None else None,
                    bit=b,transition=edge,control=control,basis=f'pad_{bit}',
                    definition=f'{control}50 to first native {tag} witness under opposed 1k, DATA held={bit}; 50uA floor',
                    edge_s=event*1e-9 if event is not None else None,reference_s=anchor*1e-9,
                    reason='isolated control, held Q, drive/release or native witness missing')
        all_ok.append(dis is not None and en is not None)
    r.gate(f'c{c["cycle"]}: {control} probe, DATA=0x{c["expected"]:02X}',all(all_ok))
    return dict(cycle=c['cycle'],control=control,held=held,disable50_ns=turnoff,enable50_ns=turnon,bits=details)


def energy_metrics(trace,cycles,io_ok,r):
    from analyze_phase3_integrated_ss import high_phase
    from phase3_rc_characterization import supply_energy
    from review_phase3_bus_ss import CONTROL_OFF, bounded_current, currents, ge, le
    rows,cols=trace.rows,trace.cols
    pins=load(r.run/'internals.json')['probes']['columns']
    needed={c['energy_ref'] for c in cycles if c.get('energy_ref') is not None}
    energy={}
    for c in cycles:
        j=c['cycle']
        if c.get('energy_ref') is None and j not in needed:
            continue
        start,end=c['start_ns'],c['end_ns']
        rise50=trace.edge('v(CLK)',c['rise_ns'],c['rise_ns']+.1,.9,True)
        fall50=trace.edge('v(CLK)',c['fall_ns'],c['fall_ns']+.1,.9,False)
        full=(abs(end-start-20)<1e-6 and abs(fall50-rise50-10)<1e-4)
        clean=[le(cols['v(HOST_WEAK_EN)'],CONTROL_OFF)]
        for bit in range(8):
            host,_,weak=currents(cols,bit,False)
            clean+=bounded_current(weak)
            if c['operation']!='write':
                clean += bounded_current(host)
        if c['operation']!='write':
            clean.append(le(cols['v(HOST_EN)'],CONTROL_OFF))
        ok=full and trace.through(start,end,clean)
        # Compare the observed initial word in each row at the paired boundaries.
        # A new write is allowed to change that word only after the start boundary.
        checks=[]
        for row,word in enumerate(c['initial_contents']):
            assert word is not None
            for bit in range(8):
                levels=pins[str(bit)]['voltages']['cells'][str(row)]
                q, qb=(cols[levels[n][7:-1]] for n in ('q','qb'))
                checks += [ge(q,1.44),le(qb,.36)] if (word>>bit)&1 else [le(q,.36),ge(qb,1.44)]
        ok &= (trace.through(start,end,checks) if c['kind']=='idle' else
               all(sign*trace.value(start,col)+bias>=0 for col,sign,bias in checks))
        if j in needed:
            phase=high_phase(rows,cols,c)
            ok &= all(phase[k] for k in ('wl_ok','mode_ok','address_ok'))
            r.gate(f'c{j}: matched clocked idle without probe',ok)
        else:
            pair=cycles[c['energy_ref']]
            assert pair['row']==c['row'] and pair['initial_contents']==c['initial_contents']
            ok &= io_ok.get(j,False)
        energy[j]=supply_energy(rows,start*1e-9,end*1e-9) if ok else None
    for c in cycles:
        n=c['cycle']
        if n not in energy:
            continue
        raw=energy[n]
        if n in needed:
            r.point(c,'idle','P_IDLE','W',raw/20e-9 if raw is not None else None,basis='gross',
                    definition='one full 20 ns idle cycle; VDD rail only, clock active, host/weak disabled',
                    reference_s=c['start_ns']*1e-9,edge_s=c['end_ns']*1e-9,reason='idle not verified')
        else:
            pair=c['energy_ref']
            base=energy[pair]
            op=c['operation']
            r.gate(f'c{n}: {op} energy and paired c{pair}',raw is not None and base is not None)
            for tag,e in [('gross',raw),('incremental',raw-base if raw is not None and base is not None else None)]:
                for metric,dim,amount in [(f'E_{op.upper()}','J',e),
                        (f'P_{op.upper()}_AVG','W',e/20e-9 if e is not None else None)]:
                    r.point(c,op,metric,dim,amount,basis=tag,
                            definition=f'-VDD*I(VDD_SRC), cycle 20 ns, clock/precharge included; {tag} with c{pair} paired idle',
                            reference_s=c['start_ns']*1e-9,edge_s=c['end_ns']*1e-9,
                            reason='readback/operation/isolated measurement window or idle absent')
    return energy


def audit(run,r,reference=None,*,observed=None):
    replay=observers(reference or OUT/'source/integrated/reference')
    from analyze_phase3_integrated_ss import high_phase
    from run_phase3_eco_pex import protocol_checks
    plan=load(run/'schedule.json')
    cycles=plan['cycles']
    trace,t,signals=observations(run) if observed is None else observed
    internals=load(run/'internals.json')
    io_ok,output,reads={},[],{}
    for c in cycles:
        if c['kind'] in ('read','prime'):
            io_ok[c['cycle']],reads[c['cycle']]=read_metrics(trace,c,r)
        if c['kind']=='output':
            output.append(output_metrics(trace,c,r))
    protocol=protocol_checks(trace.rows,trace.cols,cycles)
    overlap=all(check['status']=='PASS' for check in protocol if check['kind']=='no_strong_host_ebuf_overlap')
    r.gate('historical no strong-host and SRAM-drive overlap',overlap)
    retention={}
    for c in (c for c in cycles if c['kind']=='write'):
        j=c['cycle']
        phase=high_phase(trace.rows,trace.cols,c)
        target=cycles[c['readback_cycle']]
        checks=[p['status'] for p in protocol if p['cycle']==j and p['kind'] in
                ('write_data_ready_before_we20','no_steady_host_current')]
        lanes=[]
        for b in range(8):
            pins=internals['probes']['columns'][str(b)]['voltages']['cells'][str(c['row'])]
            expected=(c['expected']>>b)&1
            lane=replay.state_range(t,signals,pins,c['fall_ns']+.55,target['fall_ns']+5,expected)
            lane['verdict']=replay.result_range(lane)
            lanes.append(lane)
        retention[j]=lanes
        good=(overlap and len(checks)==16 and all(k=='PASS' for k in checks)
              and all(l['verdict']=='PASS' for l in lanes) and io_ok[target['cycle']]
              and all(phase[k] for k in ('wl_ok','mode_ok','address_ok')))
        io_ok[j]=r.gate(f'c{j}: write/retention and readback c{target["cycle"]}',good)
    # A timing row can only come from a verified stored word, independent of energy acceptance.
    for row in r.items:
        if row['operation']=='read' and row['cycle'] in reads and row['value'] is not None:
            origin=cycles[row['cycle']]['write_cycle']
            if not io_ok[origin]:
                row.update(value=None,status='NOT_CHARACTERIZED',reason='source write/retention unverified')
    for c in (c for c in cycles if c['kind']=='read'):
        io_ok[c['cycle']] &= io_ok[c['write_cycle']]
    energy=energy_metrics(trace,cycles,io_ok,r)
    return dict(reads=reads,output=output,retention=retention,write_checks=protocol,energy_j=energy)


def analyze(run):
    sim=load(run/'simulation.json')
    checks=load(run/'preflight.json')
    cfg=load(run/'config.json')
    assert all(sha(run/n)==h for n,h in checks['outputs'].items())
    for name,key in [('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),
                     ('ngspice.log','log_sha256')]:
        if (run/name).is_file() and key in sim:
            assert sha(run/name)==sim[key],name
    r=Results(run)
    evidence=audit(run,r) if sim['status']=='COMPLETED' else {}
    functional=bool(r.gates) and all(gate['pass_'] for gate in r.gates)
    status=('ERROR' if sim['status']!='COMPLETED' else 'PASS' if functional and
            all(row['status']=='PASS' for row in r.items) else 'NOT_CHARACTERIZED')
    save(run/'observations.json',evidence)
    main,extra=[],[]
    for item in r.items:
        (extra if item['metric']==SLEW_METRIC else main).append(item)
    for name,rows in [('metrics.csv',main),('metrics_extensions.csv',extra)]:
        with (run/name).open('w',newline='') as f:
            w=csv.DictWriter(f,fieldnames=FIELDS,extrasaction='ignore')
            w.writeheader()
            w.writerows(rows)
    save(run/'qualification.json',dict(schema_version=1,config=cfg,status=status,simulation=sim,
         electrical_simulation_performed=(run/'attempt.json').exists(),physical_pex_sha256=DIGEST,
         sram_characterized=False,scope='sram',measurement_scope='nominal_access_io_dynamic_power_only',
         historical_integrated_ff_ownership='INCONCLUSIVE',
         functional_validation=dict(status='PASS' if functional else 'NOT_CHARACTERIZED',checks=r.gates),
         measurements=main,metric_extensions=extra))
    print(run.name,status,flush=True)


if __name__=='__main__':
    analyze(Path(sys.argv[1]).resolve())
