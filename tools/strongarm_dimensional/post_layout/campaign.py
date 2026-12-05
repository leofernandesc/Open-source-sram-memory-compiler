"""Prepare / run the 170 ns StrongARM 8×8 post-layout functional campaign."""
import argparse
import fcntl
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent), str(ROOT / 'tools/phase3_transfer')]
import pilot
from generate import save, sha
from review_read_q import edges, review_cycle
from archive import pack as pack_archive, verify as verify_archive

BUILD = ROOT / 'build/phase3'
PEX = BUILD / 'sram8x8_pex_try3'
P1 = BUILD / 'sram8x8_pilot/pilots_dec_alias'
OUT = BUILD / 'sram8x8_try3_functional'
GDS = BUILD / 'sram8x8_p2/try3/sram_8x8_wrapper.gds'
GDS_SHA = 'f1451a4d99297340da3d04da4449d47a499796819fe807626a97f982bcbe1004'
PEX_SHA = '96652f92f6ef8a5d697712f7fc9bd89c792df7ca6bf1e03df266d96fb8096992'
I_LIMIT = 50e-6
P1_ANALYZE = pilot.analyze
P1_VECTORS = pilot.vectors


def node(point):
    return 'xdut.' + point['binding_node']


def observation_map(physical):
    control = physical['control']
    driver = lambda role: node(control[role]['driver'])
    load = lambda role, terminal: node(control[role]['loads'][terminal])
    base = dict(clock='CLK', read_select=load('READ_SELECT','Xmapped12725.D'),
                read_capture_clk=load('CAPTURE_CLK01','Xmapped12725.CLK'),
                read_q=driver('READ_Q'), write_select=load('WRITE_SELECT','Xmapped12724.D'),
                write_q=driver('WRITE_Q'), pclk=driver('PCLK'), sclk=driver('SCLK'),
                we=driver('WE'), prech=load('PRECH','leaf_fabric_inst.PRECH'),
                pclk_decoder=load('PCLK','decoder_8_inst.PCLK'),
                pclk_row7=load('PCLK','Xqual7.B'),
                readq_pclk=load('READ_Q','Xmapped12739.A'),
                readq_sclk=load('READ_Q','Xmapped12837.A'),
                host='HOST_EN', wl=[node(x) for x in physical['wl_driver_outputs']],
                dec=[node(x) for x in physical['decoder_outputs']], columns=[], storage=[[] for _ in range(8)])
    for b,c in enumerate(physical['columns']):
        base['columns'].append(dict(data=f'DATA{b}', din=node(c['din']), write_d=node(c['data_d']),
            write_clk=node(c['data_ff_clk']), bl=node(c['bl_gate']), blb=node(c['blb_gate']),
            dout=node(c['data_dout']), sclk_local=node(c['sclk_tail_gate']), te_b=node(c['data_oe']),
            output_capture_clk=node(c['output_capture_clk']), output_capture_d=node(c['output_capture_d']),
            vdd=node(c['VDD']), vss=node(c['VSS'])))
    for row in (0,7):
        base['storage'][row] = [{key:node(c[key]) for key in ('q','qb','wl_left_gate','wl_right_gate')}
                                 for c in physical['cells'][row]]
    return base


def export_vectors(mapping):
    return P1_VECTORS(mapping) + [f'i(v_meter_{side}{b})' for side in ('host','dut') for b in range(8)]


def build_deck(original, binding, mapping):
    stimulus = original.split('.save ',1)[0]
    stimulus = stimulus.replace('* 8x8 StrongARM schematic load pilot',
                                '* 8x8 StrongARM try3 distributed RC functional pilot')
    for b in range(8):
        switch = f'S_HOST{b} HOST{b} DATA{b} HOST_EN 0 HOST_SWITCH'
        if stimulus.count(switch) != 1:
            raise ValueError('Chave do host não corresponde à P1.')
        stimulus = stimulus.replace(switch, f'V_meter_host{b} HOST{b} HOST_LINK{b} 0\n'
                                    f'S_HOST{b} HOST_LINK{b} DATA{b} HOST_EN 0 HOST_SWITCH')
    pins = binding.splitlines()[0].split()[2:]
    public = [f'DUT_{p}' if p.startswith('DATA') else p for p in pins]
    instance = 'XDUT ' + ' '.join(public) + ' sram_8x8_wrapper\n'
    for b in range(8):
        instance += f'V_meter_dut{b} DUT_DATA{b} DATA{b} 0\n'
    stimulus,count = re.subn(r'(?m)^XDUT .*\n',instance,stimulus)
    if count != 1:
        raise ValueError('Esperada uma instância de P1.')
    vecs = export_vectors(mapping)
    saves = '\n'.join('.save ' + ' '.join(vecs[i:i+12]) for i in range(0,len(vecs),12))
    control = original[original.index('.control\n'):]
    return stimulus + saves + '\n' + re.sub(
        r'(?m)^wrdata waveform\.dat .*$', 'wrdata waveform.dat ' + ' '.join(vecs), control)


def identity():
    receipt = pilot.load(PEX/'manifest.json')
    if (receipt['status'] != 'PASS_DISTRIBUTED_RC_DC_LVS_AND_PROBES'
            or receipt['gds_sha256'] != sha(GDS) or receipt['gds_sha256'] != GDS_SHA
            or receipt['extracted_sha256'] != sha(PEX/'extracted_rc.spice')
            or receipt['extracted_sha256'] != PEX_SHA):
        raise ValueError('Identidade try3 não confere com o PEX aprovado.')
    pilot.verify(PEX,{n:receipt['artifacts'][n] for n in ('binding.spice','physical_probes.json','parasites.json')})
    probes = pilot.load(PEX/'physical_probes.json')
    if probes['binding_sha256'] != sha(PEX/'binding.spice') or probes['pex_sha256'] != PEX_SHA:
        raise ValueError('Mapeamento desvinculado do PEX.')
    return probes


def prepare(path):
    approved = identity()
    historic = pilot.load(P1/'manifest.json')
    pilot.verify(P1,historic['files'])
    config = observation_map(approved['probes'])
    binding = (PEX/'binding.spice').read_text()
    allowed = {'VDD','VSS','CLK','CSb','OEb','WEb',*[f'ADDR{x}' for x in range(3)],
               *[f'DATA{x}' for x in range(8)]}
    formals = binding.splitlines()[0].split()
    if formals[:2]!=['.subckt','sram_8x8_wrapper'] or len(formals[2:])!=17 or set(formals[2:])!=allowed:
        raise ValueError('Contrato de 17 pinos divergente.')
    nodes = {token.lower() for line in binding.splitlines() if line.startswith(('X','R','C'))
             for token in line.split()[1:(5 if line.startswith('X') else 3)]}
    hierarchy = [v[len('v(xdut.'):-1] for v in export_vectors(config) if v.startswith('v(xdut.')]
    if set(hierarchy)-nodes or 'C_PILOT_' in binding:
        raise ValueError('Sondas sem nós RC ou cargas internas diagnósticas presentes.')
    path.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(PEX/'binding.spice',path/'loaded.spice')
    for name in ('schedule.json','sky130_models.json'):
        shutil.copyfile(P1/name,path/name)
    save(path/'probes.json',config)
    for corner in pilot.CORNERS:
        source = (P1/f'{corner}.spice').read_text()
        deck = build_deck(source,binding,config)
        p1_external = lambda t: re.findall(r'(?m)^(?:V_(?!meter_)|C_DATA|\.lib|\.temp|\.options|\.model|tran )[^\n]+',t)
        assert p1_external(source)==p1_external(deck), corner
        (path/f'{corner}.spice').write_text(deck)
    save(path/'manifest.json',{
        'state':'PREPARED','scope':'try3 P3 pilot; no P1 qualification promoted',
        'gds_sha256':GDS_SHA,'pex_sha256':PEX_SHA,'pex_manifest_sha256':sha(PEX/'manifest.json'),
        'binding_sha256':approved['binding_sha256'],'p1_manifest_sha256':sha(P1/'manifest.json'),
        'image':pilot.IMAGE,'ngspice':pilot.NGSPICE,'stop_ns':170,
        'resource_defaults':pilot.DEFAULT_RESOURCES,'runner_sha256':sha(Path(pilot.__file__)),
        'observer_sha256':sha(HERE.parent/'review_read_q.py'),'adapter_sha256':sha(Path(__file__)),
        'files':{f.name:sha(f) for f in path.iterdir() if f.is_file()},
        'electrical':{'voltage_v':1.8,'temp_c':27,'period_ns':20,'slew_ps':50,'load_ff_per_bit':10},
        'ownership_scope':'passive observation; active opposite-drive high-Z challenge not exercised'})


def resource_check(path, limits, pending):
    observed = pilot.available(path)
    target = limits['memory_mib'] - limits['swap_mib'] + limits['host_margin_mib']
    print(f'RAM: {observed["ram_mib"]} MiB disponíveis / {target} MiB de referência (informativo)', flush=True)
    required = {'swap_mib': limits['swap_mib'] + limits['swap_margin_mib'] if limits['swap_mib'] else 0,
                'disk_mib': limits['disk_margin_mib'] + pending * limits['output_mib']}
    blockers = []
    for key, label in [('swap_mib', 'Swap'), ('disk_mib', 'Disco')]:
        ok = observed[key] >= required[key]
        print(f'{label}: {observed[key]} MiB disponíveis / {required[key]} MiB exigidos '
              f'{"OK" if ok else "BLOQUEADO"}', flush=True)
        if not ok:
            blockers.append(label)
    if blockers:
        raise RuntimeError('Recursos insuficientes: ' + ', '.join(blockers))
    capabilities = subprocess.check_output(
        ['docker', 'info', '--format', '{{.MemoryLimit}} {{.SwapLimit}}'], text=True).strip()
    if capabilities != 'true true':
        raise RuntimeError('O Docker precisa aplicar os limites de memória e swap.')


def preflight(path, limits):
    receipt = pilot.load(path/'manifest.json')
    if (receipt['adapter_sha256'] != sha(Path(__file__))
            or receipt['observer_sha256'] != sha(HERE.parent/'review_read_q.py')
            or receipt['pex_manifest_sha256'] != sha(PEX/'manifest.json')
            or receipt['binding_sha256'] != identity()['binding_sha256']
            or receipt['binding_sha256'] != sha(path/'loaded.spice')):
        raise ValueError('Proveniência da campanha mudou.')
    import numpy
    pilot.preflight(path)
    resource_check(path,limits,pilot.pending_runs(path))


def analyze(path, working, corner):
    import numpy as np

    # Reuse P1 observers on the same native scale. The RC adapter retains
    # their individual verdicts before applying endpoint/causality checks.
    raw_report = P1_ANALYZE(path, working, corner)
    mapping = pilot.load(path/'probes.json')
    with (working/'waveform.dat').open() as f:
        header = f.readline().lower().split()
        values = np.loadtxt(f, ndmin=2)
    w = dict(zip(header,values.T,strict=True))
    t = w['time'] * 1e9

    def volts(node_name):
        return w[f'v({node_name.lower()})']

    def at(node_name, time_ns):
        return float(np.interp(time_ns,t,volts(node_name)))

    def stable(node_name, state, begin, end):
        if end <= begin or not np.any((t >= begin) & (t <= end)):
            return False
        data = volts(node_name)[(t > begin) & (t < end)]
        levels = [at(node_name,begin),at(node_name,end),*data]
        return bool(min(levels)>=1.44 if state else max(levels)<=.36)

    def crossings(node_name, threshold, begin, end, rising=True):
        return list(edges(t,volts(node_name),threshold,begin,end,rising))

    def peak(signal, begin, end):
        window = w[signal][(t>=begin)&(t<=end)]
        return float(np.max(np.abs(window))) if len(window) else None

    previous_read = False
    retained = {}
    host = volts(mapping['host'])
    global_overlap = (t>=3) & (host>.36)
    contention = []
    for b,col in enumerate(mapping['columns']):
        overlap = t[global_overlap & (volts(col['te_b'])<1.44)]
        contention.append({'bit':b,'samples':len(overlap),
                           'first_ns':float(overlap[0]) if len(overlap) else None})

    for case in raw_report['cases']:
        op,row,word,start = (case[key] for key in ('operation','row','word','clock_ns'))
        rise = case['public_clk50_ns']
        fall = crossings(mapping['clock'],.9,rise+9,rise+11,False)[0][1]
        plateau = (rise+1,fall-.5)
        causal = []
        tested = dict(case['checks'])
        if op=='read':
            # The former +1 ns READ_Q sample remains in the raw P1 checks.
            # Apply the approved causal observer to the request receivers,
            # decoder and the eight local sense activation gates.
            tested.pop('read_q')
            for key, sclk in [('readq_pclk',mapping['sclk']),
                              *(('readq_sclk',c['sclk_local']) for c in mapping['columns'])]:
                observed = mapping | {'read_q':mapping[key],'pclk':mapping['pclk_decoder'],'sclk':sclk}
                causal.append(review_cycle(t,w,observed,case,previous_read))
            tested['read_q_causal'] = all(x['pass'] for x in causal)
        case['causal_rc'] = causal
        owned = []
        lanes = []
        we = crossings(mapping['we'],.36,rise,fall)
        pclk = crossings(mapping['pclk_decoder'],.36,rise,fall)
        if op in ('read','write'):
            tested['pclk_decoder_active'] = len(pclk)==1
            tested['pclk_far_qualifier_active'] = len(crossings(mapping['pclk_row7'],.36,rise,fall))==1
        for bit,col in enumerate(mapping['columns']):
            expected = (word >> bit) & 1
            if op=='write':
                begin,end = start-4+.25,fall-1
                ownership = stable(mapping['host'],1,begin,end) and stable(col['te_b'],1,begin,end)
            elif op=='read':
                begin,end = fall+2,fall+3
                ownership = stable(mapping['host'],0,rise,fall+3) and stable(col['te_b'],0,begin,end)
            else:
                begin,end = plateau
                ownership = stable(mapping['host'],0,begin,end) and stable(col['te_b'],1,begin,end)
            current = peak(f'i(v_meter_host{bit})',begin,end)
            mac = peak(f'i(v_meter_dut{bit})',begin,end)
            owned.append({'bit': bit,'window_ns':[begin,end],
                          'gate_ok':ownership,'peak_host_a':current,'peak_dut_a':mac,
                          'pass':ownership and current is not None and current<=I_LIMIT})
            additional = {'bit':bit}
            if op=='write':
                # DIN may change after capture. Require the correct
                # value before the native WE20 bracket and through the pulse.
                early = we[0][0] if len(we)==1 else rise
                additional['din_before_we20_ok'] = early>rise and stable(
                    col['din'],expected,early,fall-.5)
            if op=='read':
                cell = mapping['storage'][row][bit]
                sclk = crossings(col['sclk_local'],.9,rise,fall)
                clk_out = crossings(col['output_capture_clk'],.9,fall,fall+2)
                early_wl = [crossings(cell[name],.9,rise,fall) for name in ('wl_left_gate','wl_right_gate')]
                additional['wl_before_local_sense_ok'] = len(sclk)==1 and all(
                    len(x)==1 and x[0][1]<sclk[0][1] for x in early_wl)
                diff = (at(col['bl'],sclk[0][1])-at(col['blb'],sclk[0][1])) * (2*expected-1) if len(sclk)==1 else None
                additional['signed_bl_diff_at_local_sclk50_v'] = diff
                additional['local_differential_ok'] = diff is not None and diff>=.005
                d = at(col['output_capture_d'],clk_out[0][1]) if len(clk_out)==1 else None
                additional['output_ff_d_at_capture_v'] = d
                additional['output_ff_d_ok'] = d is not None and (d>=1.44 if expected else d<=.36)
            lanes.append(additional)
        if op=='write':
            retained[row]=word
        retention=[]
        for rr,payload in retained.items():
            start_check = fall-.5 if op=='write' and row==rr else rise
            end_check = fall+2
            for bit,cell in enumerate(mapping['storage'][rr]):
                expected = (payload >> bit)&1
                retention.append(dict(row=rr,bit=bit,window_ns=[start_check,end_check],
                                      pass_retention=stable(cell['q'],expected,start_check,end_check)
                                        and stable(cell['qb'],not expected,start_check,end_check)))
        # Keep the original trunk-referenced evidence in lanes. Its 5 mV
        # threshold applies at each physical sense gate in the RC verdict.
        legacy_ok = all(v for lane in case['lanes'] for key,v in lane.items()
                        if key.endswith('_ok') and key!='differential_ok')
        lane_ok = legacy_ok and all(v for lane in lanes for key,v in lane.items() if key.endswith('_ok'))
        tested['ownership_observation'] = all(b['pass'] for b in owned)
        tested['retention'] = all(r['pass_retention'] for r in retention)
        case.update(rc_checks=tested,physical_lanes=lanes,ownership=owned,retention=retention,
                    rc_pass=all(tested.values()) and lane_ok)
        previous_read = op=='read'
    return dict(raw_report,scope='try3 distributed RC / 170 ns',
                raw_p1_checkpoint_status=raw_report['status'],
                status='PASS_PILOT' if all(c['rc_pass'] for c in raw_report['cases'])
                and not any(c['samples'] for c in contention) else 'FAIL_PILOT',
                no_host_enable_overlap=contention,
                ownership_scope='TE_B, host and terminal currents under existing P1 stimulus; no opposing high-Z probe')


def bundle(path, archive):
    prepared=pilot.load(path/'manifest.json')
    pilot.verify(path,prepared['files'])
    files=[path/'manifest.json',*(path / f for f in prepared['files'])]
    results=[]
    for c in pilot.CORNERS:
        folder=path/c
        receipt=folder/'receipt.json'
        if receipt.is_file():
            recorded=pilot.load(receipt)
            pilot.verify(folder,recorded['files'])
            files.extend([receipt,*(folder/n for n in recorded['files'] if n!='loaded.spice')])
            results.append(recorded['status'])
    if not results:
        return
    files += [Path(__file__), Path(pilot.__file__), HERE.parent/'generate.py', HERE.parent/'decoder.py',
              HERE.parent/'review_read_q.py', HERE/'README.md', PEX/'manifest.json']
    if archive.exists():
        verify_archive(archive)
        print(f'ZIP já verificado: {archive}',flush=True)
        return
    # Compressed archive creation needs scratch space, bounded by the input
    # size plus margin in the destination filesystem.
    if shutil.disk_usage(archive.parent).free < sum(x.stat().st_size for x in files)+256*pilot.MIB:
        raise RuntimeError('Disco insuficiente para o ZIP; os resultados foram preservados.')
    temporary=archive.with_name(archive.stem+'.packing.zip')
    pack_archive(ROOT,temporary,[str(x.relative_to(ROOT)) for x in files])
    temporary.replace(archive)
    temporary.with_suffix('.zip.sha256').unlink()
    archive.with_suffix('.zip.sha256').write_text(f'{sha(archive)}  {archive.name}\n')
    print(f'ZIP verificado: {archive}',flush=True)


def execute(path, limits, archive):
    with (BUILD/'.eco_simulator.lock').open('a') as eda, (path/'.run.lock').open('a') as lock:
        for handle in (eda,lock):
            fcntl.flock(handle,fcntl.LOCK_EX | fcntl.LOCK_NB)
        preflight(path,limits)
        # Run the unchanged supervisor with this campaign's observation
        # adapter. Historical P1 code and receipts retain their hashes.
        legacy_analyze, legacy_vectors, legacy_resources = pilot.analyze, pilot.vectors, pilot.resource_check
        pilot.analyze, pilot.vectors, pilot.resource_check = analyze, export_vectors, resource_check
        try:
            pilot.run_cases(path,limits)
        finally:
            pilot.analyze,pilot.vectors,pilot.resource_check = legacy_analyze,legacy_vectors,legacy_resources
            if any((path/c/'receipt.json').is_file() and
                   pilot.load(path/c/'receipt.json')['status']!='PASS_PILOT' for c in pilot.CORNERS) or all(
                       (path/c/'receipt.json').is_file() for c in pilot.CORNERS):
                bundle(path,archive)


def status(path):
    free=pilot.available(path)
    print(f'RAM livre {free["ram_mib"]} MiB | swap {free["swap_mib"]} MiB | disco {free["disk_mib"]} MiB')
    for c in pilot.CORNERS:
        d=path/c
        receipt=d/'receipt.json'
        if receipt.is_file():
            r=pilot.load(receipt)
            sim=pilot.load(d/'simulation.json')
            print(f'{c}: {r["status"]} | {sim["wall_s"]:.0f} s')
        elif (d/'ngspice.log').is_file():
            log=d/'ngspice.log'
            with log.open('rb') as f:
                f.seek(max(0,log.stat().st_size-65536))
                text=f.read().decode(errors='replace')
            refs=re.findall(r'Reference value\s*:\s*([.\deE+-]+)',text)
            simulated=f'{float(refs[-1])*1e9:.2f}/170 ns' if refs else 'início'
            print(f'{c}: tentativa sem recibo | tempo simulado {simulated}')
        else:
            print(f'{c}: aguardando')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    sub=parser.add_subparsers(dest='action',required=True)
    for key in ('prepare','check','run','status','zip'):
        cmd=sub.add_parser(key)
        cmd.add_argument('path',type=Path,nargs='?',default=OUT)
        if key in ('check','run'):
            cmd.add_argument('--resources',type=Path)
        if key in ('run','zip'):
            cmd.add_argument('--zip',type=Path,default=Path.home()/'Downloads/sram8x8_try3_funcional.zip')
    a=parser.parse_args()
    path=a.path.resolve()
    if not path.is_relative_to(BUILD.resolve()):
        parser.error('Use uma campanha sob build/phase3.')
    if a.action != 'status' and a.action != 'zip':
        branch = subprocess.check_output(['git','branch','--show-current'],cwd=ROOT,text=True).strip()
        if branch != 'feature/sram8x8-strongarm-leonardo':
            parser.error('Use feature/sram8x8-strongarm-leonardo.')
    if a.action=='prepare':
        prepare(path)
    elif a.action=='check':
        preflight(path,pilot.policy(a.resources))
    elif a.action=='run':
        execute(path,pilot.policy(a.resources),a.zip.resolve())
    elif a.action=='status':
        status(path)
    else:
        bundle(path,a.zip.resolve())


if __name__=='__main__':
    main()
