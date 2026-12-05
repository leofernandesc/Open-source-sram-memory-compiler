#!/usr/bin/env python3
"""Build a provisional, traceable P10 inventory for the selected physical 4x8 macro."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
import subprocess

from phase3_p5_coverage_snapshot import ROOT, BUILD, GDS, PEX, BINDING, CORNERS
from phase3_p5_coverage_snapshot import checked, read_json, require, sha, snapshot
from phase3_replay_v6_integrated import INPUT, validate
from phase3_replay_integrated_idle import check_models


def inventory(refinement: Path, plan_snapshot: Path) -> dict:
    sources = {}

    def record(path: Path, expected: str | None = None) -> dict:
        if expected is not None:
            checked(path, expected)
        digest = sha(path)
        sources[str(path.relative_to(ROOT))] = digest
        return {'path': str(path.relative_to(ROOT)), 'sha256': digest}

    view_dir = BUILD / 'delivery_20261130/4x8'
    # The candidate views are sealed against their own receipts and the P4 identity.
    view_path = view_dir / 'manifest.json'
    view = read_json(view_path)
    require(view['status'] == 'PASS_CANDIDATE_VIEW_INTERFACE' and view['depth'] == 4 and
            view['mos'] == 1785 and len(view['pins']) == 16 and view['size_um'] == [540,380] and
            view['qualification'] == 'NOT_CHARACTERIZED' and view['signoff_achieved'] is False,
            'Unexpected candidate view identity or qualification')
    record(view_path)
    for name, digest in view['artifacts'].items():
        record(view_dir/name, digest)
    for name, digest in view['receipts'].items():
        record(ROOT/name, digest)
    baseline = ROOT/'build/phase6_area_p6_20261129/baseline'
    physical = read_json(baseline/'results.json')
    require(physical['status'] == 'PASS_GEOMETRY_LVS' and physical['drc'] == 0 and
            physical['lvs'] == 'UNIQUE_MATCH' and physical['mos'] == 1785,
            'Physical DRC/LVS gate failed')
    archive_copy = BUILD/'4x8_delivery_physical_evidence_20261205'
    provenance = read_json(archive_copy/'provenance.json')
    require(provenance['source_geometry_receipt_sha256'] == sha(baseline/'results.json'),
            'Archived geometry receipt mismatch')
    record(archive_copy/'provenance.json')
    missing = {name for name in physical['artifacts'] if not (baseline/name).is_file()}
    require(set(provenance['files']) == missing, 'Archived geometry evidence coverage mismatch')
    for name, digest in physical['artifacts'].items():
        if name in missing:
            require(provenance['files'][name]['sha256'] == digest, 'Archived artifact provenance mismatch')
            record(archive_copy/name, digest)
        else:
            record(baseline/name, digest)
    for entry in read_json(baseline/'manifest.json')['artifacts'].values():
        record(ROOT/entry['copied_to'], entry['sha256'])
    pex = read_json(baseline/'pex_manifest.json')
    stats = pex['extraction_stats']
    require(pex['status'] == 'PASS_RC_STRUCTURE' and pex['gds_sha256'] == GDS and
            pex['geometry_receipt_sha256'] == sha(baseline/'results.json') and
            stats['netlist_sha256'] == PEX and stats['mos'] == 1785 and
            set(stats['ports']) == set(view['pins']) and pex['capacitance_audit']['different'] == 0 and
            not pex['power_connectivity']['rails_short_through_resistors'], 'PEX structure mismatch')
    require(view['artifacts']['sram_4x8_wrapper.gds'] == GDS and
            view['artifacts']['sram_4x8_wrapper.lef'] == sha(baseline/'sram_4x8.lef'),
            'Physical view lineage mismatch')
    behavioral_dir = ROOT/'build/phase6_verilog_20261129/4x8'
    behavioral = read_json(behavioral_dir/'manifest.json')
    require(behavioral['status'] == 'PASS_BEHAVIORAL_VIEW' and
            behavioral['regression']['checks'] == view['behavioral_checks'] == 15619 and
            behavioral['outputs']['sram_4x8.v'] == view['artifacts']['sram_4x8_wrapper.v'],
            'Behavioral view lineage mismatch')
    for name,digest in behavioral['inputs'].items():
        record(ROOT/name,digest)
    for name,digest in behavioral['outputs'].items():
        record(behavioral_dir/name,digest)

    p4_path = BUILD/'phase3_p4_v6_status_20261125.json'
    p4 = read_json(p4_path)
    record(p4_path)
    identity = p4['physical_identity']
    require(p4['status'] == 'CLOSED_TECHNICAL' and p4['p4_technical_decision']['status'] == 'PASS' and
            (identity['gds_sha256'],identity['pex_sha256'],identity['binding_sha256']) == (GDS,PEX,BINDING) and
            identity['lef_sha256'] == view['artifacts']['sram_4x8_wrapper.lef'], 'P4 identity mismatch')
    require(set(p4['integrated_370ns']) == set(CORNERS), 'Missing integrated corner')
    nominal = {}
    for corner in CORNERS:
        folder = INPUT/corner
        pre = validate(folder,corner)
        models = check_models(folder)
        receipt = read_json(folder/'simulation.json')
        declared = p4['integrated_370ns'][corner]
        require(receipt['status'] == 'COMPLETED' and receipt['returncode'] == 0 and
                receipt['simulation_ns'] == 370 and not receipt['errors'] and
                models['sha256_matches'] == receipt['model_check']['sha256_matches'] == 319 and
                models['manifest_sha256'] == receipt['model_check']['manifest_sha256'],
                f'{corner}: incomplete integrated simulation')
        require(all(declared[key]=='PASS' for key in ('classification_gate','lane_coverage_gate','receipt_integrity_gate','p1_replay_gate')) and
                declared['functional_cycles_pass']==declared['functional_cycles_total']==18 and
                declared['read_lanes_pass']==declared['read_lanes_expected']==72,
                f'{corner}: incomplete P4 historical electrical checks')
        record(folder/'simulation.json',declared['simulation_json_sha256'])
        record(folder/'preflight.json',declared['preflight_sha256'])
        require(receipt['preflight_sha256']==declared['preflight_sha256'] and
                receipt['waveform_sha256']==declared['waveform_sha256'], f'{corner}: receipt lineage')
        for name,digest in pre['outputs'].items():
            record(folder/name,digest)
        for name,key in (('waveform.dat','waveform_sha256'),('currents.dat','currents_sha256'),('ngspice.log','log_sha256')):
            record(folder/name,receipt[key])
        nominal[corner] = {'cycles_pass':18,'read_lanes_pass':72,'models_verified':319,
                           'raw_ownership_inconclusive_cycles':declared['ownership_raw_inconclusive_cycles'],
                           'conditions':pre['conditions'],'waveform_sha256':receipt['waveform_sha256']}

    ownership_ref = p4['ownership_supplement_consolidation']
    ownership_path = ROOT/ownership_ref['path']
    record(ownership_path,ownership_ref['sha256'])
    ownership = read_json(ownership_path)
    require(ownership['status']=='ACCEPTED_UNDER_P2_PROTOCOL_FOR_P4' and
            ownership['p4_review']['status']=='PASS' and
            ownership['integrated_wave_sha256']=={c:nominal[c]['waveform_sha256'] for c in CORNERS},
            'P4 ownership lineage mismatch')
    record(ROOT/'docs/phase3_p2_decisao_tecnica_20261125.md',ownership['method_decision_sha256'])
    record(ROOT/'docs/phase3_p4_validacao_pex_v6_20261125.md')
    for event in ownership['events']:
        require(event['source_waveform_sha256']==nominal[event['corner']]['waveform_sha256'] and
                event['source_unchanged'] is True and event['raw_verdict']=='INCONCLUSIVO',
                'Ownership source mismatch')
        record(ROOT/event['source_report'],event['source_report_sha256'])
    neg=ownership['p2_negative_controls']
    record(ROOT/neg['source'],neg['source_sha256'])
    require(neg['count']==7 and neg['all_completed_and_fault_detected'] is True,'P2 fault coverage mismatch')

    coverage = snapshot(refinement)
    record(refinement)
    require(coverage['gds_sha256']==GDS and coverage['physical_pex_sha256']==PEX and
            coverage['binding_sha256']==BINDING and coverage['signoff_achieved'] is False,
            'P5 snapshot lineage mismatch')
    # Link each handoff requirement to the independently identified evidence sources.
    export = BUILD/'p5_metrics_pos_controles_20261201'
    record(export/'manifest.json',coverage['metric_manifest_sha256'])
    record(export/'metrics.csv',coverage['metrics_sha256'])
    metric_manifest=read_json(export/'manifest.json')
    for name,digest in metric_manifest['sources'].items():
        record(ROOT/name,digest)
    legacy_path=BUILD/'p5_addr_queue_reaudit_20261203.json'
    record(legacy_path,coverage['addr']['legacy']['report_sha256'])
    snm_path=BUILD/'p5_extracted_snm_export_20261129/manifest.json'
    record(snm_path,coverage['snm']['manifest_sha256'])
    liberty_path=BUILD/'p5_read_liberty_pilot_20261202_v2/manifest.json'
    sta_path=BUILD/'p5_read_liberty_sta_20261202_v2/receipt.json'
    record(liberty_path,coverage['liberty']['manifest_sha256'])
    record(sta_path,coverage['liberty']['receipt_sha256'])
    for corner,receipt in coverage['liberty']['corners'].items():
        record(liberty_path.parent/f'sram_4x8_read_pilot_{corner.lower()}.lib',receipt['lib_sha256'])
        for ext in ('log','tcl','exitcode'):
            record(sta_path.parent/f'{corner.lower()}.{ext}',receipt[f'{ext}_sha256'])
    plan = plan_snapshot.resolve()
    require(plan.is_file() and plan.is_relative_to(BUILD), 'Plan snapshot must be within phase3 evidence')
    record(plan)
    record(Path(__file__))
    rows = []
    def row(number, item, state, pending, *evidence):
        refs = [str(path.relative_to(ROOT)) for path in evidence]
        require(all(ref in sources for ref in refs), 'Unverified requirement evidence')
        rows.append({'requirement':number,'item':item,'state':state,'pending':pending,'evidence':refs})
    metric_path=export/'metrics.csv'
    row(1,'Sense definitivo','TECHNICAL_EVIDENCE','P3 team acceptance',p4_path,ROOT/'docs/phase3_p4_validacao_pex_v6_20261125.md')
    row(2,'Integração física','TECHNICAL_EVIDENCE','P10 cross-review',view_path,baseline/'results.json')
    row(3,'DRC','TECHNICAL_EVIDENCE','P10 cross-review',baseline/'results.json',archive_copy/'magic.log')
    row(4,'LVS','TECHNICAL_EVIDENCE','P10 cross-review',baseline/'results.json',archive_copy/'lvs_verified.log')
    row(5,'PEX','TECHNICAL_EVIDENCE','P10 cross-review',baseline/'pex_manifest.json',baseline/'extracted_rc.spice')
    row(6,'PVT funcional','PARTIAL','Approved PVT grid and nonnominal full electrical audit',p4_path,plan)
    row(7,'Integrado','NOMINAL_TECHNICAL_EVIDENCE','Approved domain and independent replay',p4_path)
    row(8,'Barramento','NOMINAL_TECHNICAL_EVIDENCE','PVT drive/release and ownership coverage',ownership_path,p4_path)
    row(9,'Acesso','PROVISIONAL','Approved PVT/slew/load grid',metric_path,BUILD/'p5_read_arcs_v6_20261130.json')
    row(10,'Desabilitação','PROVISIONAL','Full domain and SS nominal enable coverage',metric_path,BUILD/'timing_v6_idle_release.json')
    row(11,'Setup','PARTIAL','Read/write address, data and control brackets',refinement,legacy_path)
    row(12,'Hold','PARTIAL','Read/write address, data and control brackets',refinement,legacy_path)
    row(13,'Potência estática','PROVISIONAL','Approved domain and measurement acceptance',metric_path,BUILD/'p5_quiet_power_reaudit_20261128.json')
    for number,item in ((14,'Potência dinâmica'),(15,'Energia')):
        row(number,item,'PROVISIONAL','Approved domain and measurement acceptance',metric_path,*(BUILD/f'power_v6_247p5/{c}.json' for c in CORNERS))
    row(16,'SNM','PROVISIONAL','Approved method, scope and domain',metric_path,BUILD/'p5_extracted_snm_nominal_corners_20261129/summary.json')
    row(17,'Monte Carlo','PROVISIONAL','Approved mismatch scope and population',snm_path,snm_path.parent/'samples.csv',snm_path.parent/'attempts.csv')
    row(18,'Slew/carga','PARTIAL','Executed and audited nonnominal grid',metric_path,plan)
    row(19,'Geração Liberty','EXPERIMENTAL','Qualified complete tables and conditional arcs',liberty_path)
    row(20,'Validação Liberty','EXPERIMENTAL','STA/SPICE comparisons including interpolation',sta_path)
    row(21,'Configurações adicionais','OUTSIDE_4X8_SCOPE','Separate 8x8/32x8 requirement',plan)
    row(22,'Documentação e entrega','PARTIAL','Final release, cross-review and independent reproduction',view_path,plan)
    return {'schema':'phase3_4x8_provisional_delivery_inventory_v1',
            'source_git_head':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'status':'INCOMPLETE','electrical_qualification':'NOT_CHARACTERIZED','signoff_achieved':False,
            'plan_snapshot': {'original_path': 'docs/phase3_plano_fechamento_20261124.md',
                              'path': str(plan.relative_to(ROOT)), 'sha256': sources[str(plan.relative_to(ROOT))]},
            'physical_identity':identity,'nominal_integrated':nominal,'ownership_review':ownership['p4_review'],
            'coverage':coverage,'requirements':rows,'sources':sources,
            'limitations':['Source integrity and historical classification inventory only.',
                           'P4 technical closure does not constitute P3 team acceptance.',
                           'P1 independent external reproduction and P7/P8 domain acceptance remain pending.',
                           'This is an inventory; the evidence package and qualified library remain pending.']}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('refinement',type=Path)
    parser.add_argument('output',type=Path)
    parser.add_argument('--plan-snapshot',type=Path,required=True)
    args=parser.parse_args()
    result=inventory(args.refinement.resolve(), args.plan_snapshot)
    with args.output.open('x') as stream:
        json.dump(result,stream,indent=2)
        stream.write('\n')
    print(f'{len(result["requirements"])} requirements; {len(result["sources"])} directly sealed sources; {sha(args.output)}')


if __name__=='__main__':
    main()
