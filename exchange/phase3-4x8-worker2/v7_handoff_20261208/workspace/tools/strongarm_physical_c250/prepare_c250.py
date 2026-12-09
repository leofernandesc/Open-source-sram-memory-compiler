"""Bind each C250 corner to the audited macro_r05 netlist and unchanged fixture."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re
import sys

TOOLS = Path(__file__).resolve().parents[1]
ROOT = TOOLS.parent
sys.path.insert(0, str(TOOLS/'strongarm_physical_ss'))
from prepare_ss import (CLOSURE, PINNED, TRIPLE, check_receipt, compare_rc_cards, imports,
                        load, save, sha)
from build_variant import PINNED as V6

CORNERS = ('TT','SS','FF')
SELECTOR = re.compile(r'^\.lib "/opt/pdks/sky130A/libs.tech/ngspice/sky130\.lib\.spice" (tt|ss|ff)$', re.M)
IDENTITY = {'gds':'macro_r05/sram_4x8.gds','lef':'macro_r05/sram_4x8.lef',
            'pex':'pex_verified/extracted_rc.spice'}
VIRTUAL_PATHS = {'TT':'strongarm_uniform_20261127/TT','SS':'strongarm_uniform_20261127/SS',
                 'FF':'strongarm_uniform_ff_20261201_tentativa2/FF'}
FLAT_FILES = ('binding.spice','fabric.spice','map.json','model_hashes.json','topology.json')
SETUP = {'nominal_v':1.8,'temp_c':27,'max_step_ps':25,'stop_ns':250}


def source_runs(source, project_phase3, corner):
    assert corner in CORNERS
    v6 = (source/TRIPLE/'physical_qualification/FF' if corner=='FF'
          else source/CLOSURE/'c250'/corner)
    return {'v6':v6, 'virtual':project_phase3/VIRTUAL_PATHS[corner]}


def normalized_fixture(bench):
    skip = ('.save ','wrdata ','.include "strongarm_pex.spice"','.include "buf_1.spice"')
    return [line for line in SELECTOR.sub('.lib <sky130 corner>',bench).splitlines()
            if not line.startswith(skip)]


def ref_receipt(run, tag, corner, expected_deck, model_sha):
    files = ('bench.spice','model_hashes.json','map.json','preflight.json','analysis.json','simulation.json')
    missing = [name for name in files if not (run/name).is_file()]
    if missing:
        return {'status':'NOT_OBSERVED','missing':missing,'corner':corner,'path':str(run)}
    p = load(run/'preflight.json')
    observed = load(run/'analysis.json')
    expected = load(run/'simulation.json')
    deck = (run/'bench.spice').read_text()
    assert run.name == corner and p['corner'] == corner.lower()
    assert SELECTOR.findall(deck) == [corner.lower()]
    assert all(p[key]==value for key,value in SETUP.items())
    assert p['gate']=='READY'
    assert all(sha(run/name)==p['outputs'][name] for name in ('bench.spice','model_hashes.json','map.json'))
    assert normalized_fixture(deck)==normalized_fixture(expected_deck)
    assert sha(run/'model_hashes.json')==model_sha
    assert load(run/'map.json')['physical_pex_sha256']==V6['pex']
    assert observed['simulation']['waveform_sha256']==expected['waveform_sha256']
    assert expected['status']=='COMPLETED' and expected['simulation_ns']==250
    assert observed.get('corner',corner).upper()==corner
    if tag=='virtual':
        assert observed['verdict']=='VIRTUAL_UNIFORM_PASS'
    return {'status':'VERIFIED','path':str(run),'corner':corner,
            'files':{name:sha(run/name) for name in files}}


def reverify(physical, case):
    assert {key:sha(physical/path) for key,path in IDENTITY.items()}==PINNED
    p = load(case/'preflight.json')
    assert p['pinned']==PINNED and p['corner']==case.name.lower()
    assert p['gate']=='READY' and p['active_strongarm']==8 and p['native_sense']==0
    assert all(p[key]==value for key,value in SETUP.items())
    assert all(sha(case/name)==digest for name,digest in p['outputs'].items())
    assert all(sha(physical/name)==digest for name,digest in p['input_hashes'].items())
    assert SELECTOR.findall((case/'bench.spice').read_text())==[p['corner']]
    return p


def prepare(ref, project_phase3, physical, ss, output):
    baseline=dict((k,sha(physical/name)) for k,name in IDENTITY.items())
    assert baseline==PINNED
    geo=check_receipt(physical/'macro_r05','results.json')
    pex=check_receipt(physical/'pex_verified','manifest.json')
    assert geo['status']=='PASS_GEOMETRY_LVS' and geo['drc']==0 and geo['lvs']=='UNIQUE_MATCH'
    assert pex['status']=='PASS_RC_STRUCTURE_DC_LVS'
    assert pex['geometry_receipt_sha256']==sha(physical/'macro_r05/results.json')
    assert pex['gds_sha256']==baseline['gds'] and pex['lef_sha256']==baseline['lef']
    scope=load(physical/'scope.json')
    assert [scope['counts'][k] for k in ('strongarm_tt_v0','bitcell_6t','sky130_fd_sc_hd__buf_1')]==[8,32,16]
    original=reverify(physical,ss)
    sealed_ss=load(ss.parent/'manifest.json')
    assert sealed_ss['verdict']=='PHYSICAL_UNIFORM_C250_PASS_SS' and sealed_ss['identity']==PINNED
    assert sealed_ss['preflight_sha256']==sha(ss/'preflight.json')
    for name in (*FLAT_FILES,'bench.spice','preflight.json','simulation.json','qualification.json'):
        key=str(Path('build/phase3')/ss.parent.name/'SS'/name)
        assert sealed_ss['files'][key]==sha(ss/name), name
    receipt=load(ss/'simulation.json')
    assert receipt['status']=='COMPLETED' and receipt['simulation_ns']==250
    assert sha(ss/'waveform.dat')==receipt['waveform_sha256']
    assert sha(ss/'currents.dat')==receipt['currents_sha256']

    # Repeat the checksum-level X/R/C comparison against the physical input.
    PhysicalMap, trace, *_ = imports(ref)
    from build_variant import Circuit,node
    raw=(physical/IDENTITY['pex']).read_text()
    ext=(physical/'pex_verified/phase3_rc_flat.ext').read_text()
    assert '.sense_amp_' not in ext
    pmap=PhysicalMap(raw,ext)
    assert pmap.binding==(ss/'binding.spice').read_text()
    body=compare_rc_cards(raw,pmap)
    trace.__globals__['BITS']=tuple(range(8))
    probes,aliases=trace(pmap)
    mapping=load(ss/'map.json')
    # The measurement adds the driver terminal and aligns the trunk by coordinates.
    archived=load(physical/'pex_verified/physical_probes.json')
    assert json.loads(json.dumps({'probes':probes,'aliases':aliases}))==archived
    assert mapping['physical_pex_sha256']==baseline['pex'] and mapping['gds_sha256']==baseline['gds']
    circuit=Circuit(body)
    clk=circuit.group(node(mapping['probes']['control']['trunk']))
    topology=load(ss/'topology.json')
    core=[r for b in topology['columns'].values() for r in b['roles'].values()]
    assert len(set(core))==len(core)==88 and set(core)<=circuit.mos.keys()
    assert Counter(m[4] for name,m in circuit.mos.items() if m[1] in clk)=={
        'sky130_fd_pr__nfet_01v8':8,'sky130_fd_pr__pfet_01v8':32}

    deck=(ss/'bench.spice').read_text()
    assert SELECTOR.findall(deck)==['ss']
    assert all(f'C_PHASE3_LOAD{i} DATA{i} 0 10f' in deck.splitlines() for i in range(8))
    assert 'tran 10p 250n 0 25p' in deck.splitlines() and '.temp 27' in deck.splitlines()
    assert 'VDD_SRC VDD 0 PWL(0 0 1n 1.8)' in deck.splitlines()
    models=load(ss/'model_hashes.json')
    assert len(models)==319
    assert all(sha(Path(name))==digest for name,digest in models.items())
    audit={}
    for corner in CORNERS:
        case=output/('SS_replay/SS' if corner=='SS' else corner)
        new=SELECTOR.sub(lambda m:m[0][:-2]+corner.lower(),deck)
        assert SELECTOR.findall(new)==[corner.lower()] and normalized_fixture(new)==normalized_fixture(deck)
        refs=source_runs(ref/'build/phase3',project_phase3,corner)
        verdicts={tag:ref_receipt(run,tag,corner,new,sha(ss/'model_hashes.json')) for tag,run in refs.items()}
        case.mkdir(parents=True)
        (case/'bench.spice').write_text(new)
        for name in FLAT_FILES:
            (case/name).write_bytes((ss/name).read_bytes())
        p=dict(original,corner=corner.lower(),references=verdicts,
               baseline_ss_preflight_sha256=sha(ss/'preflight.json'),
               baseline_ss_manifest_sha256=sha(ss.parent/'manifest.json'),
               preparer_sha256=sha(Path(__file__)),outputs={f.name:sha(f) for f in case.iterdir()})
        save(case/'preflight.json',p)
        audit[corner]={'directory':str(case.relative_to(output)),'references':verdicts,
                       'preflight_sha256':sha(case/'preflight.json')}
    tt=(output/'TT/bench.spice').read_text()
    ff=(output/'FF/bench.spice').read_text()
    assert SELECTOR.sub('',tt)==SELECTOR.sub('',ff)==SELECTOR.sub('',deck)
    save(output/'preparation.json',dict(status='READY_FOR_SS_REPLAY',identity=baseline,model_files=319,
         cards={'MOS':1845,'R':16900,'C':13065},clock_gates=40,strongarm=8,
         difference='Only the selector of the authenticated SKY130 .lib section',cases=audit))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    cmd=sub.add_parser('prepare')
    for field in ('reference','project_phase3','physical','ss','output'):
        cmd.add_argument(field,type=Path)
    cmd=sub.add_parser('verify')
    cmd.add_argument('physical',type=Path)
    cmd.add_argument('case',type=Path)
    a=parser.parse_args()
    if a.action=='prepare':
        prepare(*(getattr(a,k).resolve() for k in ('reference','project_phase3','physical','ss','output')))
    else:
        print(json.dumps(reverify(a.physical,a.case)))
