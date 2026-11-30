#!/usr/bin/env python3
"""Export provisional P5 observations and explicit nominal coverage gaps."""
from __future__ import annotations

import argparse
import csv
import json
import math
from pathlib import Path

from phase3_p5_power_quiet import ROOT, PEX, BINDING, sha
from phase3_p5_control_pilot import require
import phase3_p5_read_arcs as read_arcs

BUILD = ROOT / 'build/phase3'
CORNERS = ('TT', 'SS', 'FF')
CONTROLS = ('CSb', 'OEb', 'WEb')
FIELDS = ('metric','corner','scope','cycle','bit','polarity','value','unit','status','source','source_sha256')


def collect(output, *, public_clk50=False):
    sources, rows, control_coverage, control_conditions = {}, [], {}, {}

    def register(relative):
        path = BUILD / relative
        sources[str(path.relative_to(ROOT))] = sha(path)
        return path

    def load(relative):
        path = register(relative)
        return json.loads(path.read_text())

    def add(metric, corner, scope, value, unit, source, cycle='', bit='', polarity='', status=None):
        path = str((BUILD/source).relative_to(ROOT))
        require(path in sources, 'Unregistered source')
        require(value is None or math.isfinite(value), 'Nonfinite measurement')
        rows.append(dict(metric=metric, corner=corner, scope=scope, cycle=cycle, bit=bit,
                         polarity=polarity, value=value, unit=unit,
                         status=status or ('PROVISIONAL' if value is not None else 'NOT_CHARACTERIZED'),
                         source=path, source_sha256=sources[path]))

    if public_clk50:
        source = str(read_arcs.OUTPUT.relative_to(BUILD))
        report = load(source)
        require(report == read_arcs.measure(), 'Public CLK50 report differs from sealed waveform replay')
        for corner in CORNERS:
            for event in report['corners'][corner]['events']:
                cycle = event['cycle']
                add('tACCESS', corner, 'public_CLK50_rise_to_full_word_valid',
                    event['taccess_ns'], 'ns', source, cycle)
                for lane in event['lanes']:
                    delay_ps = lane['tclk_to_data_ps']
                    add('tCLK_TO_DATA', corner, 'public_CLK50_fall_to_DATA50',
                        None if delay_ps is None else delay_ps / 1000,
                        'ns', source, cycle, lane['bit'], lane['expected'])
                    add('DATA_slew', corner, 'public_read_20_80_pct',
                        lane['data_slew_ps'], 'ps', source, cycle, lane['bit'], lane['expected'])
    else:
        access = 'timing_v6_247p5_access.json'
        report = load(access)
        require(PEX in report['geometry'], 'Wrong access PEX')
        for corner in CORNERS:
            for read in report['corners'][corner]['read_cycles']:
                add('tACCESS',corner,'integrated_full_word_fixture_rise_start',read['taccess_ns'],'ns',access,read['cycle'])

        transition = 'timing_v6_tclk_to_data.json'
        report = load(transition)
        require(report['conditions']['pex_sha256']==PEX, 'Wrong transition PEX')
        for corner in CORNERS:
            for event in report['corners'][corner]['events']:
                for lane in event['lanes']:
                    add('tCLK_TO_DATA',corner,'integrated_fixture_fall_start',lane.get('tclk_to_data_ns'),'ns',transition,
                        event['cycle'],lane['bit'],lane['expected'])

    release = 'timing_v6_idle_release.json'
    report = load(release)
    require(report['conditions']['pex_sha256']==PEX,'Wrong combined release geometry')
    for corner in CORNERS:
        result = report['corners'][corner]
        require(result['all_lanes_release_verified'],'Unverified combined release')
        for lane in result['lanes']:
            add('tDIS_combined_upper_ps',corner,'combined_CSb_OEb_read_to_idle',
                lane['delay_from_combined_idle_edge_ps'],'ps',release,12,lane['bit'])

    def control(corner, name, scope, events, source, conditions):
        control_conditions[f'{scope}/{corner}'] = conditions
        summary = control_coverage.setdefault(f'{name}/{corner}', [])
        for metric in ('tdis_upper_ps','ten_upper_ps'):
            measured = set()
            count = total = 0
            for event in events:
                for lane in event['bits']:
                    value = lane[metric]
                    total += 1
                    if value is not None:
                        count += 1
                        measured.add((lane['bit'],lane['data_bit']))
                    add(metric,corner,scope,value,'ps',source,event['cycle'],lane['bit'],lane['data_bit'])
            summary.append(dict(scope=scope,metric=metric,measured=count,total=total,
                                bit_polarities=len(measured),source=source))

    csb = 'p5_csb_isolated_pilot_20261128_reaudit.json'
    for corner in load(csb)['corners']:
        require(corner['physical_pex_sha256']==PEX and corner['binding_sha256']==BINDING,'Wrong CSb geometry')
        control(corner['corner'].upper(),'CSb','CSb_integrated_original_probe',corner['events'],csb,corner['conditions'])

    for family in ('p5_control_isolated_20261128','p5_control_isolated_20261128_v2',
                   'p5_control_isolated_20261128_recovery','p5_control_isolated_20261129_recovery',
                   'p5_control_long_probe_20261129'):
        for path in sorted((BUILD/family).glob('*/*/audit.json')):
            relative = str(path.relative_to(BUILD))
            audit = load(relative)
            preflight = path.parent/'preflight.json'
            pre = load(str(preflight.relative_to(BUILD)))
            require(pre['physical_pex_sha256']==PEX and pre['binding_sha256']==BINDING,'Wrong isolated control geometry')
            require(audit['preflight_sha256']==sha(preflight),'Wrong isolated control preflight')
            require(audit['waveform_sha256']==sha(path.parent/'waveform.dat') and
                    audit['log_sha256']==sha(path.parent/'ngspice.log'),'Wrong isolated control evidence')
            require((path.parent/'exitcode.txt').read_text().strip()=='0','Incomplete isolated control run')
            require(audit['control']==pre['control'] and audit['corner']==pre['corner'],'Wrong isolated control identity')
            require(all(sha(path.parent/name)==digest for name,digest in pre['input_hashes'].items()),'Isolated control input changed')
            control(audit['corner'],audit['control'],f"{audit['control']}_{family}",audit['events'],relative,pre['conditions'])

    internal = 'p5_internal_timing_20261128.json'
    report = load(internal)
    require(report['pex_sha256']==PEX,'Wrong internal timing geometry')
    for corner in CORNERS:
        summary = report['corners'][corner]['summary']
        for key in ('tREAD_INTERNAL_word','tREAD_INTERNAL_lane','tWL_TO_SCLK','ff_d_setup_envelope','ff_d_hold_envelope'):
            for stat in ('min_ns','mean_ns','max_ns'):
                scope = 'observed_right_censored' if key=='ff_d_hold_envelope' else 'observed_internal'
                add(f'{key}_{stat}',corner,scope,summary[key][stat],'ns',internal)

    quiet = 'p5_quiet_power_reaudit_20261128.json'
    report = load(quiet)
    require(report['physical_pex_sha256']==PEX and report['status']=='PASS','Wrong quiet-power evidence')
    for result in report['results']:
        add('P_'+result['mode'].upper(),result['corner'],'quiet_exact_window',result['measurement']['mean_power_w'],'W',quiet)

    for corner in CORNERS:
        source = f'power_v6_247p5/{corner}.json'
        report = load(source)
        require(report['physical_pex_sha256']==PEX,'Wrong energy geometry')
        for cycle in report['cycle_results']:
            if cycle['operation'] in ('read','write'):
                add('E_'+cycle['operation'].upper(),corner,'full_supply_cycle',cycle['energy_j'],'J',source,cycle['cycle'])

    def snm_manifest(directory, extraction_directory=None):
        manifest = load(f'{directory}/manifest.json')
        extraction_path = f'{extraction_directory or directory}/extraction.json'
        extraction = load(extraction_path)
        require(extraction['physical_pex_sha256']==PEX,'Wrong SNM extraction geometry')
        require(manifest['extraction_sha256']==sha(BUILD/extraction_path),'Wrong SNM extraction hash')
        require(manifest['status']=='PROVISIONAL','Unexpected SNM status')
        return manifest

    snm_manifest('p5_extracted_snm_nominal_20261128')
    for mode in ('hold','read'):
        source=f'p5_extracted_snm_nominal_20261128/{mode}/result.json'
        result=load(source)
        require(result['status']=='MEASURED' and result['returncode']==0,'Invalid nominal TT SNM')
        require(all(sha((BUILD/source).parent/name)==digest for name,digest in result['artifacts'].items()),'TT SNM artifact changed')
        add('SNM_'+mode.upper(),'TT','extracted_mos_clamped_terminals',result['snm_v'],'V',source)
    nominal='p5_extracted_snm_nominal_corners_20261129/summary.json'
    for corner, results in load(nominal)['corners'].items():
        directory=f'p5_extracted_snm_nominal_corners_20261129/{corner.upper()}'
        snm_manifest(directory)
        for result in results:
            require(result['status']=='MEASURED' and result['returncode']==0,'Invalid nominal SNM')
            require(result['manifest_sha256']==sha(BUILD/directory/'manifest.json'),'Wrong nominal SNM manifest')
            source=f"{directory}/{result['mode']}/{result['seed']}/result.json"
            require(load(source)==result,'Nominal SNM summary differs from result')
            require(all(sha((BUILD/source).parent/name)==digest for name,digest in result['artifacts'].items()),'Nominal SNM artifact changed')
            add('SNM_'+result['mode'].upper(),corner.upper(),'extracted_mos_clamped_terminals',result['snm_v'],'V',nominal)
    mismatch='p5_extracted_snm_recovery_20261129/summary.json'
    summary=load(mismatch)
    for role,directory in (('original','p5_extracted_snm_mismatch_20261128'),('recovery','p5_extracted_snm_recovery_20261129')):
        manifest = snm_manifest(directory,'p5_extracted_snm_mismatch_20261128' if role=='recovery' else None)
        require(summary[f'{role}_manifest_sha256']==sha(BUILD/directory/'manifest.json'),'Wrong mismatch manifest')
        if role=='recovery':
            require(manifest['original_manifest_sha256']==summary['original_manifest_sha256'],'Recovery origin mismatch')
    export_dir='p5_extracted_snm_export_20261129'
    export=load(f'{export_dir}/manifest.json')
    require(export['summary_sha256']==sha(BUILD/mismatch),'Wrong SNM export summary')
    for name,digest in export['outputs'].items():
        require(sha(register(f'{export_dir}/{name}'))==digest,'SNM export changed')
    require(export['sample_count']==sum(r['valid'] for r in summary['modes'].values()),'SNM sample count mismatch')
    for mode,result in summary['modes'].items():
        for stat in ('mean_v','sample_std_v','min_v','max_v','median_v'):
            add('SNM_'+mode.upper()+'_'+stat,'TT_MM',f"extracted_mos_clamped_terminals_n{result['valid']}",result['statistics'][stat],'V',mismatch)

    for name in CONTROLS:
        for corner in CORNERS:
            control_coverage.setdefault(f'{name}/{corner}',[])
    output.mkdir(parents=True,exist_ok=False)
    with (output/'metrics.csv').open('x',newline='') as stream:
        writer=csv.DictWriter(stream,fieldnames=FIELDS)
        writer.writeheader()
        writer.writerows(rows)
    with (output/'manifest.json').open('x') as stream:
        json.dump(dict(status='PROVISIONAL',electrical_qualification='NOT_CHARACTERIZED',signoff_achieved=False,
                       physical_pex_sha256=PEX,binding_sha256=BINDING,scope='Nominal pilot source-report consolidation; not independent re-audit or Liberty input',
                       conditions=dict(vdd_v=1.8,temp_c=27,nominal_slew_ps=50,nominal_load_ff=10),
                       row_count=len(rows),missing_value_count=sum(r['value'] is None for r in rows),
                       control_coverage=control_coverage,control_conditions=control_conditions,missing=['approved PVT/slew/load domain and limits','public setup/hold boundary measurements','complete isolated control coverage','accepted SNM scope','qualified Liberty and STA validation','independent review'],
                       sources=sources,metrics_sha256=sha(output/'metrics.csv'),collector_sha256=sha(Path(__file__))),stream,indent=2)
        stream.write('\n')
    print(f'{len(rows)} observations; {sum(r["value"] is None for r in rows)} unmeasured; PROVISIONAL')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('--public-clk50', action='store_true',
                        help='Use the audited public CLK50 timing and DATA slew pilot')
    args = parser.parse_args()
    collect(args.output, public_clk50=args.public_clk50)
