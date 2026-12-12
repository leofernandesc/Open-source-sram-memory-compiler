#!/usr/bin/env python3
"""Consolidate measured A4/A5 subsets from the independently audited A1 grid."""
from collections import Counter, defaultdict
from pathlib import Path
import math

import phase3_4x8_supervisor as s

OUT = s.BASE/'v7_a1_reuse_20261210'
NOMINAL = s.BASE/'leonardo_review_20261208/4x8_release_isolated'
COUNTS = dict(tDATA_ENABLE=48, tDATA_DISABLE=48, E_READ=16, E_WRITE=8,
              P_IDLE=12, P_READ_AVG=16, P_WRITE_AVG=8,
              tCLK_TO_DATA=64, tOUTPUT_SLEW=64, tACCESS=8)


def compact_cases():
    for batch in (s.V7_BATCH, s.V7_GRID_BATCH, s.V7_OMP_BENCH, s.V7_OMP_BATCH):
        data = s.v7_manifest(batch)
        for name, entry in data['cases'].items():
            if batch == s.V7_BATCH and entry['corner'] != 'TT':
                continue
            if batch == s.V7_GRID_BATCH and name != 'SS-25ps-5ff':
                continue
            run = batch/name/entry['corner']
            review = s.v7_review_case(batch, name)
            s.require(review and review['status'] == 'OBSERVED' and
                      review['coverage'] == {'PASS':516,'ALREADY_VALID':32},
                      'A1 compact coverage: '+name)
            s.require(s.read(run/'preflight.json')['physical_pex_sha256'] == s.V7_PEX_SHA and
                      len(s.read(run/'model_hashes.json')) == 319, 'A1 candidate/models: '+name)
            yield name, review['conditions'], review['measurements'], dict(
                kind='COMPACT_REAUDIT', source=run.relative_to(s.BASE).as_posix(),
                hashes=review['source_sha256'], model_manifest_sha256=s.sha(run/'model_hashes.json'))


def nominal_cases():
    for corner in ('TT','FF'):
        run = NOMINAL/'phase3_candidate_480_v7_nominal_acesso_io_potencia'/corner
        receipt = s.read(run/'receipt.json')
        review_path = NOMINAL/f'nominal_{corner}_offline_reaudit.json'
        review = s.read(review_path)
        data = s.read(run/'qualification.json')
        s.require(review['physical_pex_sha256'] == data['physical_pex_sha256'] == s.V7_PEX_SHA and
                  all(review['comparisons'].values()) and review['gate_pass'] == review['gate_count'] == 49 and
                  review['measurement_pass'] == 292 and review['qualification'] == 'PASS' and
                  review['qualification_sha256'] == s.sha(run/'qualification.json') and
                  review['waveform_sha256'] == s.sha(run/'waveform.dat') and
                  all(s.sha(run/n) == h for n,h in receipt['files'].items()) and
                  len(s.read(run/'model_hashes.json')) == 319, 'A1 nominal provenance: '+corner)
        yield f'{corner}-50ps-10ff', data['config'], data['measurements']+data['metric_extensions'], dict(
            kind='NOMINAL_REAUDIT', source=run.relative_to(s.BASE).as_posix(),
            hashes=dict(receipt=s.sha(run/'receipt.json'), qualification=review['qualification_sha256'],
                        waveform=review['waveform_sha256'], review=s.sha(review_path)),
            model_manifest_sha256=s.sha(run/'model_hashes.json'))


def consolidate():
    cases = {}
    grouped = defaultdict(list)
    measurements = []
    for name, conditions, rows, provenance in (*compact_cases(), *nominal_cases()):
        s.require(name not in cases, 'Duplicate A1 condition: '+name)
        selected = [x for x in rows if x['metric'] in COUNTS]
        s.require(Counter(x['metric'] for x in selected) == COUNTS and
                  all(x['status']=='PASS' and math.isfinite(x['value']) for x in selected),
                  'A1 subset coverage: '+name)
        expected_corner, slew, load = name.split('-')
        s.require(conditions['slew_ps']==int(slew[:-2]) and
                  conditions['load_ff']==int(load[:-2]) and conditions['vdd_v']==1.8 and
                  conditions['temp_c']==27 and conditions['period_ns']==20 and
                  conditions['duty_cycle']==.5 and all(x['corner'].upper()==expected_corner for x in selected),
                  'A1 condition identity: '+name)
        bus = [x for x in selected if x['metric'] in ('tDATA_ENABLE','tDATA_DISABLE')]
        expected = {(m,c,b,k) for m in ('tDATA_ENABLE','tDATA_DISABLE')
                    for c in ('CSb','OEb','WEb') for b in ('pad_0','pad_1') for k in range(8)}
        s.require({(x['metric'],x['control'],x['basis'],x['bit']) for x in bus} == expected,
                  'A1 control/pad/bit coverage: '+name)
        cases[name] = dict(provenance=provenance, counts=dict(Counter(x['metric'] for x in selected)),
                           conditions={k:conditions[k] for k in ('vdd_v','temp_c','period_ns','duty_cycle','slew_ps','load_ff')})
        for row in selected:
            key = (expected_corner,row['metric'],row.get('control'),row.get('basis'),row['unit'])
            grouped[key].append((row['value'],name,row['measure']))
            measurements.append(dict(case=name, **row))
    expected_names={f'{corner}-{slew}ps-{load}ff' for corner in ('TT','SS','FF')
                    for slew in (25,50,100) for load in (5,10,20)}
    s.require(set(cases)==expected_names,'Incomplete A1 grid')
    summaries=[]
    for (corner,metric,control,basis,unit), values in sorted(grouped.items(),key=lambda item: str(item[0])):
        low=min(values); high=max(values)
        summaries.append(dict(corner=corner,metric=metric,control=control,basis=basis,unit=unit,
                              count=len(values),minimum=low[0],minimum_case=low[1],minimum_measure=low[2],
                              maximum=high[0],maximum_case=high[1],maximum_measure=high[2]))
    result=dict(candidate=s.V7_PEX_SHA,status='OBSERVED_SUBSETS',qualification='PROVISIONAL',
                signoff_achieved=False,cases=cases,summary=summaries,measurements=measurements,
                remaining=dict(A3='Frequency and minimum high/low pulse sweeps',
                               A4='Review domain and tri-state qualification criteria',
                               A5='Static power with stopped clock and effective input capacitance'),
                runner_sha256=s.sha(Path(__file__)))
    OUT.mkdir(parents=True,exist_ok=True)
    path=OUT/'receipt.json'
    if path.exists():
        s.require(s.read(path)==result,'A1 reuse receipt drift')
    else:
        s.write(path,result)
    print(f'{len(cases)} conditions, {len(measurements)} observed measurements, SHA256 {s.sha(path)}')
    return path


if __name__=='__main__':
    consolidate()
