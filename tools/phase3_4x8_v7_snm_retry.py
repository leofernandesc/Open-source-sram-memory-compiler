#!/usr/bin/env python3
"""Audit v7 bitcells and run a pinned-model, clamped-terminal SNM pilot."""
from collections import Counter
import csv
import fcntl
import json
import os
from pathlib import Path
import re
import sys
import time

import phase3_4x8_supervisor as s
from phase3_p5_extracted_snm import make_deck, pinned, WORDLINES
from run_phase3_snm import reported_seed, read_vtc, butterfly

SOURCE = s.V7_OMP_BATCH / 'SS-50ps-5ff/SS'
PEX = s.V7_PEX_SHA
BINDING = '501cae6ba92e84fa20a446ddb8abd6035045b5df958e54fcfa7c7bc6586f60be'
OUT = s.BASE / 'v7_snm_pilot_retry_20261210'
IMAGE = 'isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8'
LIB = '/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice'
OLD_LIB = '/opt/pdks/sky130A/libs.tech/combined/continuous/sky130.lib.spice'

def extract():
    preflight = json.loads((SOURCE / 'preflight.json').read_text())
    if (preflight['physical_pex_sha256'] != PEX or
            preflight['outputs']['binding.spice'] != BINDING or
            preflight['gate'] != 'READY'):
        raise ValueError('Physical reference identity changed')
    for name, digest in preflight['outputs'].items():
        pinned(SOURCE / name, digest)
    parent = {}

    def root(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    cards = []
    for line in (SOURCE / 'binding.spice').read_text().splitlines():
        fields = line.split()
        if line.startswith('R'):
            parent[root(fields[1])] = root(fields[2])
        elif line.startswith('X'):
            cards.append(fields)
    for card in cards:
        for node in card[1:5]:
            root(node)
    sizes = Counter(root(node) for node in parent)
    probes = json.loads((SOURCE / 'probes.json').read_text())
    columns = json.loads((SOURCE / 'internals.json').read_text())['probes']['columns']

    def probe_node(value):
        match = re.fullmatch(r'v\(xdut\.(\w+)\)', value)
        if not match:
            raise ValueError(f'Unexpected probe {value}')
        return match[1]

    cells = []
    used = set()
    for row in range(4):
        for bit in range(8):
            voltages = columns[str(bit)]['voltages']
            storage = voltages['cells'][str(row)]
            nodes = {name: root(probe_node(storage[name])) for name in ('q', 'qb')}
            nodes.update({name: root(probe_node(voltages[name])) for name in ('bl', 'blb')})
            nodes.update(wl=root(probes[WORDLINES[row]]), vdd=root('VDD'), vss=root('VSS'))
            if len(set(nodes.values())) != 7 or any(sizes[nodes[n]] != 1 for n in ('q', 'qb')):
                raise ValueError(f'Ambiguous or distributed storage at {row}/{bit}')
            names = {node: name for name, node in nodes.items()}
            devices = []
            roles = []
            for card in cards:
                terminals = [root(node) for node in card[1:5]]
                if not {nodes['q'], nodes['qb']}.intersection(terminals):
                    continue
                d, g, s, b = (names.get(node, node) for node in terminals)
                model = card[5]
                for q, qb, bl in [('q', 'qb', 'bl'), ('qb', 'q', 'blb')]:
                    if (d, g, s, b, model) == (q, qb, 'vdd', 'vdd', 'sky130_fd_pr__pfet_01v8'):
                        role = q + '_pu'
                        break
                    if (d, g, s, b, model) == (q, qb, 'vss', 'vss', 'sky130_fd_pr__nfet_01v8'):
                        role = q + '_pd'
                        break
                    if {d, s} == {q, bl} and (g, b, model) == ('wl', 'vss', 'sky130_fd_pr__nfet_01v8'):
                        role = q + '_access'
                        break
                else:
                    raise ValueError(f'Unexpected storage connection {row}/{bit}: {card}')
                if card[0] in used or set(x.split('=')[0] for x in card[6:]) != {'ad','pd','as','ps','w','l'}:
                    raise ValueError(f'Unexpected or reused extracted device {card[0]}')
                used.add(card[0])
                roles.append(role)
                devices.append(dict(role=role, original=card, terminals=[d,g,s,b]))
            if sorted(roles) != sorted(q + '_' + role for q in ('q','qb') for role in ('pu','pd','access')):
                raise ValueError(f'Invalid 6T topology {row}/{bit}: {roles}')
            cells.append(dict(row=row, bit=bit, nodes=nodes, devices=devices))
    if len(used) != 192:
        raise ValueError('Expected 192 unique MOS in 32 cells')
    return dict(physical_pex_sha256=PEX, inputs=preflight['outputs'], cells=cells)


def signature(cell):
    return sorted((d['role'], tuple(d['terminals']), d['original'][5],
                   tuple(sorted(d['original'][6:]))) for d in cell['devices'])


def historical(extraction):
    original = s.BASE / 'p5_extracted_snm_mismatch_20261128'
    old = s.read(original/'extraction.json')
    manifest = s.read(original/'manifest.json')
    s.require(s.sha(original/'extraction.json') == manifest['extraction_sha256'], 'Historical extraction hash')
    s.require(len(old['cells']) == len(extraction['cells']) == 32, 'Bitcell count')
    matching = []
    for a,b in zip(extraction['cells'],old['cells']):
        s.require((a['row'],a['bit']) == (b['row'],b['bit']), 'Bitcell position')
        if signature(a) == signature(b):
            matching.append([a['row'],a['bit']])
    export = s.BASE/'p5_extracted_snm_export_20261129'
    data = s.read(export/'manifest.json')
    s.require(s.sha(original/'manifest.json') == data['original_manifest_sha256'], 'Historical manifest hash')
    recovery = s.BASE/'p5_extracted_snm_recovery_20261129'
    s.require(s.sha(recovery/'manifest.json') == data['recovery_manifest_sha256'], 'Recovery manifest hash')
    for name,digest in data['outputs'].items():
        pinned(export/name,digest)
    rows = list(csv.DictReader((export/'samples.csv').open()))
    keys = set()
    counts = Counter()
    for row in rows:
        seed = int(row['seed'])
        key = (row['mode'],row['corner'],seed)
        s.require(key not in keys, 'Duplicate historical seed')
        keys.add(key)
        work = s.ROOT/row['directory']
        s.require(work.is_relative_to(original) or work.is_relative_to(recovery), 'Unexpected historical path')
        pinned(work/'result.json',row['result_sha256'])
        pinned(work/'vtc.dat',row['vtc_sha256'])
        result = s.read(work/'result.json')
        s.require(result['status']=='MEASURED' and result['seed']==seed==result['seed_reported']
                  and result['mode']==row['mode'] and result['corner']==row['corner'], 'Historical case identity')
        for name,digest in result['artifacts'].items():
            pinned(work/name,digest)
        replay = butterfly(*read_vtc(work/'vtc.dat',1.8,.001).T)
        s.require(replay['classification']==result['classification']==row['classification']
                  and abs(replay['snm_v']-float(row['snm_v']))<=1e-9, 'Historical measurement drift')
        counts[row['mode']] += 1
    s.require(dict(counts)=={'hold':240,'read':240}, 'Historical MC count')
    nominal = {}
    for corner in ('TT','SS','FF'):
        for mode in ('hold','read'):
            base = s.BASE/'p5_extracted_snm_nominal_20261128' if corner=='TT' else s.BASE/'p5_extracted_snm_nominal_corners_20261129'/corner
            work = base/mode if corner=='TT' else base/mode/'1001'
            result = s.read(work/'result.json')
            for name,digest in result['artifacts'].items():
                pinned(work/name,digest)
            replay = butterfly(*read_vtc(work/'vtc.dat',1.8,.001).T)
            s.require(replay['classification']==result['classification']=='BISTABLE'
                      and abs(replay['snm_v']-result['snm_v'])<=1e-9, 'Historical nominal drift')
            nominal[f'{corner}-{mode}'] = dict(snm_v=replay['snm_v'],result_sha256=s.sha(work/'result.json'))
    return dict(matching_cells=matching, cells_total=32, historical_nominal=nominal,
                historical_mismatch_counts=dict(counts), historical_export_sha256=s.sha(export/'manifest.json'),
                historical_extraction_sha256=s.sha(original/'extraction.json'),
                historical_model_closure=manifest['model_config']['sha256'],
                status='SAME_CLAMPED_TOPOLOGY_DIFFERENT_MODEL_LIBRARY',
                limitation='Historical 18-file continuous library differs from the v7 319-file ngspice library. No automatic transfer of statistical results.')


def docker():
    return ['docker','run','--rm','--pull','never','--network','none',
            '--mount',f'type=bind,source={OUT},target=/snm',
            '--user',f'{os.getuid()}:{os.getgid()}']


def check_models():
    code = """
from pathlib import Path
import hashlib,json,re
p=Path('/snm/model_hashes.json')
hashes=json.loads(p.read_text())
lib=Path('/opt/pdks/sky130A/libs.tech/ngspice/sky130.lib.spice')
assert len(hashes)==319 and str(lib.resolve()) in hashes
for name,digest in hashes.items():
    with Path(name).open('rb') as stream:
        h=hashlib.sha256()
        for block in iter(lambda: stream.read(1024*1024), b''):
            h.update(block)
        assert h.hexdigest()==digest,name
text=lib.read_text()
for corner in ('tt','ss','ff','tt_mm','ss_mm','ff_mm'):
    section=re.findall(r'^\\.lib[ \\t]+'+corner+r'\\s*\\n(.*?)^\\.endl(?:[ \\t]+\\w+)?[ \\t]*$',text,re.M|re.S|re.I)
    assert len(section)==1,corner
    assert re.search(r'(?im)^\\.param\\s+mc_mm_switch='+str(int(corner.endswith('_mm')))+r'\\s*$',section[0]),corner
    assert re.search(r'(?im)^\\.param\\s+mc_pr_switch=0\\s*$',section[0]),corner
print('319 pinned models; six model sections verified')
"""
    return s.command([*docker(),'--entrypoint','python3',IMAGE,'-c',code],capture=True,timeout=60).strip()


def prepare():
    s.require(not (OUT/'manifest.json').exists(), 'Pilot manifest already exists')
    extraction = extract()
    history = historical(extraction)
    s.require(len(history['matching_cells'])==32,'v7 clamped topology differs')
    OUT.mkdir(exist_ok=True)
    for name,value in [('extraction.json',extraction),('historical-audit.json',history),
                       ('model_hashes.json',s.read(SOURCE/'model_hashes.json'))]:
        path=OUT/name
        if path.exists():
            s.require(s.read(path)==value,'Prepared input drift: '+name)
        else:
            s.write(path,value)
    model_check = check_models()
    cases = {}
    for corner in ('tt','ss','ff'):
        for mode in ('hold','read'):
            for section,seed in [(corner,1001),(corner+'_mm',20001),(corner+'_mm',20002)]:
                name=f'{section}-{mode}-{seed}'
                work=OUT/name
                work.mkdir(exist_ok=True)
                deck=make_deck(extraction['cells'][0],mode,section,seed)
                s.require(deck.count(OLD_LIB)==1,'Unexpected deck model path')
                deck=deck.replace(OLD_LIB,LIB)
                s.require(sum(line.startswith('X') for line in deck.splitlines())==6,'Expected 6 extracted MOS')
                deck_path=work/'bench.spice'
                if deck_path.exists():
                    s.require(deck_path.read_text()==deck,'Prepared deck drift: '+name)
                else:
                    deck_path.write_text(deck)
                cases[name]=dict(corner=section,mode=mode,seed=seed,deck_sha256=s.sha(work/'bench.spice'))
    data=dict(candidate_pex_sha256=PEX,binding_sha256=BINDING,owner='M1',image=IMAGE,
              source_sha256=s.sha(Path(__file__)),measurement_sha256=s.sha(Path(__file__).with_name('phase3_snm_measure.py')),
              legacy_deck_sha256=s.sha(Path(__file__).with_name('phase3_p5_extracted_snm.py')),
              deck_template_sha256=s.sha(s.ROOT/'sims/run_bitcell_snm_mismatch.py'),
              extraction_sha256=s.sha(OUT/'extraction.json'),history_sha256=s.sha(OUT/'historical-audit.json'),
              model_manifest_sha256=s.sha(OUT/'model_hashes.json'),model_check=model_check,
              row=0,bit=0,vdd_v=1.8,temp_c=27,step_v=.001,cases=cases,
              qualification='DIAGNOSTIC_ONLY',signoff_achieved=False)
    s.write(OUT/'manifest.json',data)
    print('PREPARED',len(cases),'cases',s.sha(OUT/'manifest.json'))


def validate():
    data=s.read(OUT/'manifest.json')
    for path,key in [(Path(__file__),'source_sha256'),(Path(__file__).with_name('phase3_snm_measure.py'),'measurement_sha256'),
                     (Path(__file__).with_name('phase3_p5_extracted_snm.py'),'legacy_deck_sha256'),
                     (s.ROOT/'sims/run_bitcell_snm_mismatch.py','deck_template_sha256'),
                     (OUT/'extraction.json','extraction_sha256'),(OUT/'historical-audit.json','history_sha256'),
                     (OUT/'model_hashes.json','model_manifest_sha256')]:
        pinned(path,data[key])
    s.require(data['candidate_pex_sha256']==PEX and data['binding_sha256']==BINDING and data['image']==IMAGE
              and data['owner']=='M1' and len(data['cases'])==18,'SNM campaign identity')
    for name,case in data['cases'].items():
        pinned(OUT/name/'bench.spice',case['deck_sha256'])
    return data


def audit_case(work,case):
    result=s.read(work/'result.json')
    s.require(result['manifest_sha256']==s.sha(OUT/'manifest.json')
              and all(result[k]==case[k] for k in ('corner','mode','seed','deck_sha256')),
              'SNM result identity')
    for name,digest in result['artifacts'].items():
        pinned(work/name,digest)
    if result['status']=='MEASURED':
        replay=butterfly(*read_vtc(work/'vtc.dat',1.8,.001).T)
        s.require(replay['classification']==result['classification'] and abs(replay['snm_v']-result['snm_v'])<=1e-9,
                  'SNM replay drift')
    return result


def run_case(name,case):
    work=OUT/name
    if (work/'result.json').exists():
        return audit_case(work,case)
    s.require(not any((work/n).exists() for n in ('attempt.json','ngspice.log','vtc.dat')),'Interrupted SNM case preserved: '+name)
    s.write(work/'attempt.json',dict(at=s.now(),manifest_sha256=s.sha(OUT/'manifest.json')))
    start=time.monotonic()
    result=dict(case,manifest_sha256=s.sha(OUT/'manifest.json'),status='ERROR')
    try:
        import subprocess
        with (work/'ngspice.log').open('x') as log:
            proc=subprocess.run([*docker(),'--init','--cpus','1','--memory','2g','-e','OMP_NUM_THREADS=1','-w',f'/snm/{name}','--entrypoint','timeout',IMAGE,'120','/opt/ngspice/ngspice-44.2/bin/ngspice','-n','-b','bench.spice'],
                                stdout=log,stderr=subprocess.STDOUT,timeout=150)
        result['returncode']=proc.returncode
        log=(work/'ngspice.log').read_text(errors='replace')
        result['seed_reported']=reported_seed(log)
        if proc.returncode or result['seed_reported']!=case['seed'] or not re.search(r'^ngspice-\S+ done\s*$',log,re.M) or re.search(r'dc simulation aborted|analysis aborted|no convergence|timestep too small|^\s*(?:fatal|error):',log,re.I|re.M):
            raise ValueError('Incomplete DC sweep or seed mismatch')
        result.update(butterfly(*read_vtc(work/'vtc.dat',1.8,.001).T),status='MEASURED')
    except (OSError,ValueError,subprocess.TimeoutExpired) as exc:
        result['error']=str(exc)
    result['elapsed_s']=time.monotonic()-start
    result['artifacts']={p.name:s.sha(p) for p in work.iterdir() if p.is_file()}
    s.write(work/'result.json',result)
    return audit_case(work,case)


def status():
    if not (OUT/'manifest.json').exists():
        return {'status':'NOT_PREPARED'}
    data=s.read(OUT/'manifest.json')
    return dict(status='PILOT',cases={name:s.read(OUT/name/'result.json')['status'] if (OUT/name/'result.json').exists()
                                       else 'ATTEMPT' if (OUT/name/'attempt.json').exists() else 'PREPARED' for name in data['cases']},
                receipt_sha256=s.sha(OUT/'receipt.json') if (OUT/'receipt.json').exists() else None)


def step():
    if not (OUT/'manifest.json').exists():
        return False
    data=validate()
    if (OUT/'receipt.json').exists():
        return False
    with (s.BASE/'.eco_simulator.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        check_models()
        # Run one corner at a time, nominal first; retain each attempt and result.
        pending=[name for name in data['cases'] if not (OUT/name/'result.json').exists()]
        if pending:
            first=data['cases'][pending[0]]['corner'].split('_')[0]
            for name in pending:
                if data['cases'][name]['corner'].split('_')[0]==first:
                    run_case(name,data['cases'][name])
            s.checkpoint(f'SNM v7 piloto {first.upper()}: {status()}; domínio 1,8 V/27 °C; 319 modelos; terminais clamped.')
            return True
        results={name:audit_case(OUT/name,case) for name,case in data['cases'].items()}
        measured=sum(r['status']=='MEASURED' for r in results.values())
        s.write(OUT/'receipt.json',dict(status='PILOT_MEASURED' if measured==18 else 'PILOT_REVIEW_REQUIRED',
                                      measured=measured,attempted=18,manifest_sha256=s.sha(OUT/'manifest.json'),
                                      results={n:dict(status=r['status'],snm_v=r.get('snm_v'),result_sha256=s.sha(OUT/n/'result.json')) for n,r in results.items()},
                                      qualification='DIAGNOSTIC_ONLY',signoff_achieved=False))
        s.checkpoint(f'SNM v7 piloto {measured}/18 medidas; recibo SHA256 {s.sha(OUT/"receipt.json")}. MC de produção e aprovação do domínio pendentes.')
        return True


if __name__=='__main__':
    if sys.argv[1]=='prepare':
        prepare()
    elif sys.argv[1]=='validate':
        print('Validated',len(validate()['cases']),'decks')
    elif sys.argv[1]=='status':
        print(status())
    else:
        raise SystemExit('Use prepare, validate or status; supervisor owns simulation.')
