"""Consolidate sealed reports offline without changing their verdicts."""
import collections
import csv
import json
from pathlib import Path

from advance import OUT,FOLLOW,RUN,ROOT,load,sha,DIGEST

DEST=ROOT/'build/phase3/strongarm_nominal_consolidado_20261203'


def read_source(path, name, purpose, corner):
    r=load(path/'receipt.json')
    assert r.get('physical_pex_sha256',r.get('pex'))==DIGEST
    for f in (name,'schedule.json','simulation.json','bench.spice'):
        assert sha(path/f)==r['files'][f],f
    summary=load(path/name)
    sim=load(path/'simulation.json')
    assert sim['status']=='COMPLETED' and r['files']['waveform.dat']==sim['waveform_sha256']
    return dict(id=purpose,corner=corner,path=str(path.relative_to(ROOT)),receipt_sha256=sha(path/'receipt.json'),
                waveform_sha256=sim['waveform_sha256'],report_sha256=sha(path/name),original=summary,
                schedule=load(path/'schedule.json'),elapsed_s=sim['elapsed_s'])


def main():
    DEST.mkdir(exist_ok=False)
    results=[read_source(OUT/c,'qualification.json',f'nominal_{c}',c) for c in ('TT','SS','FF')]
    results+=[read_source(FOLLOW,'followup_result.json','ss_ten_followup','SS'),
              read_source(RUN,'result.json','ss_public_advance','SS')]
    nominal=load(OUT/'campaign.json')
    assert all(nominal['results'][c]['status']=='PASS' for c in ('TT','FF'))
    assert nominal['results']['SS']['status']=='NOT_CHARACTERIZED'
    meta=[]
    rows=[]
    for source in results:
        q=source['original']
        sched=source['schedule']['cycles']
        meta.append({k:v for k,v in source.items() if k!='original'} | dict(
            verdict=q.get('status',q.get('qualification')),conditions=source['schedule']['conditions']))
        measurements=[*q['measurements'],*q.get('metric_extensions',[])]
        for p in measurements:
            if source['id']=='ss_ten_followup' and p['metric']!='tDATA_ENABLE':
                continue
            cycle=sched[p['cycle']]
            refs=cycle.get('energy_ref')
            idle=sched[refs] if refs is not None else None
            rows.append(dict(source=source['id'],source_verdict=meta[-1]['verdict'],receipt_sha256=source['receipt_sha256'],
                tag=cycle.get('tag'),public_advance_ns=cycle.get('advance_ns',0),
                source_word=cycle.get('previous_word'),initial_contents=cycle.get('initial_contents'),
                host_enable_ns=cycle.get('host_enable_ns'),host_payload_ns=cycle.get('host_payload_ns'),
                control_start_ns=cycle.get('control_start_ns'),probe_on_ns=cycle.get('probe_on_ns'),
                probe_off_ns=cycle.get('probe_off_ns'),paired_idle_cycle=refs,
                paired_idle_window_ns=[idle['start_ns'],idle['end_ns']] if idle else None,
                applicability=('PONTO_OPERACIONAL_ALTERNATIVO' if source['id']=='ss_public_advance'
                         else 'SONDA_JANELA_ESTENDIDA' if source['id']=='ss_ten_followup' else 'FIXTURE_ORIGINAL'),
                period_ns=20,duty_cycle=.5,load_ff=10,slew_ps=50,**p))
    nominal_ss=[r for r in rows if r['source']=='nominal_SS']
    new=results[-1]['original']
    follow=results[-2]['original']
    assert len([r for r in rows if r['source']=='ss_ten_followup' and r['status']=='PASS'])==24
    assert all(v['valid'] for v in new['trials'].values())
    bad=new['reads']['28']
    assert bad['expected_word']=='0x00' and all(b['d_at_capture_v']>=1.44 for b in bad['bits'])
    assert all(not v['pass_'] for v in new['gates'] if (v['check'].startswith(('c28:','c30:','c31:'))))
    coverage=[]
    for s in meta:
        groups=collections.Counter((r['metric'],r['status']) for r in rows if r['source']==s['id'])
        coverage.extend(dict(source=s['id'],metric=k[0],status=k[1],count=v) for k,v in sorted(groups.items()))
    gaps=[r for r in rows if r['value'] is None]
    assert all(r['status']!='PASS' for r in gaps)
    status=dict(nominal_original=nominal,sen_enable=dict(old_missing=24,followup_pass=24,scope='extended_probe_window'),
       ss_advance=dict(trials=new['trials'],bad_prep=dict(cycle=26,address=3,expected='0x00',
           observed_d_word='0xFF',evidence_cycle=28),invalid_idle_cycle=30,invalid_write_energy_cycle=31,
           followup_timing='not setup/hold characterization'),
       note='Original nulls retained. Alternative-condition data is separate; nominal SS remains NOT_CHARACTERIZED.')
    detail=dict(schema_version=1,pex_sha256=DIGEST,source_conditions=meta,status=status,
                coverage=coverage,measurements=rows)
    (DEST/'consolidado.json').write_text(json.dumps(detail,indent=2,ensure_ascii=False,allow_nan=False)+'\n')
    for fn,table in [('medicoes',rows),('lacunas',gaps),('cobertura',coverage)]:
        keys=list(dict.fromkeys(k for r in table for k in r))
        with (DEST/(fn+'.csv')).open('w',newline='') as f:
            w=csv.DictWriter(f,keys);w.writeheader()
            for r in table:
                w.writerow({k:json.dumps(v) if isinstance(v,list) else v for k,v in r.items()})
    print(len(rows),len(gaps),len(nominal_ss))


if __name__=='__main__':
    main()
