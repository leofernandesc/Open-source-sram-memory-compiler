import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

root = Path('/work')
base = Path(__file__).resolve().parent.parent
queue = base / 'diagnostic_queue'
sys.path.insert(0, str(root / 'tools'))
from phase6_public_capture_diagnostic_queue import check_pex, verify_attempt, save
from phase3_rc_extraction import sha256

state = dict(status='WAITING_FOR_PEX', qualification='NOT_CHARACTERIZED', signoff_achieved=False,
             pid=os.getpid(), source=str(base/'pex'), stream=str(base/'physical/stream'),
             runner_sha256=sha256(Path(__file__)), attempts=[])

def now():
    return datetime.now(ZoneInfo('America/Manaus'))

def update(status, **fields):
    state.update(status=status, updated_at=now().isoformat(), **fields)
    save(queue/'status.json', state)
    print(status, fields, flush=True)

def checkpoint(message):
    stamp = now().strftime('%d/%m/%Y, %Hh%M')
    entry = f'\n## Checkpoint — {stamp} (Manaus)\n\n- {message} `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.\n'
    for name in ('docs/phase3_plano_fechamento_20261124.md', 'docs/memoria_continuidade_sram_20261129.md', 'docs/plano_finalizacao_proposta_20261129.md'):
        path = root/name
        data = path.read_text()
        marker = '## Checkpoint — 03/12/2026, 23h29 (Manaus)'
        if marker not in data:
            raise ValueError(f'Checkpoint marker missing: {name}')
        path.write_text(data.replace(marker, entry+'\n'+marker, 1))
    for name in ('memory/memory-ip/run_state.md','memory/pd/run_state.md'):
        path = root/name
        with path.open('a') as out:
            out.write(entry)
    subprocess.run(['git','diff','--check'], cwd=root, check=True)

def run(script, args, log):
    with log.open('x') as out:
        result = subprocess.run([sys.executable, str(root/'tools'/script), *map(str,args)], cwd=root, stdout=out, stderr=subprocess.STDOUT)
    return result.returncode

with (queue/'queue.lock').open('a') as lock:
    fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
    update('WAITING_FOR_PEX')
    try:
        with (root/'build/phase3/.eco_simulator.lock').open('a') as eda_lock:
            fcntl.flock(eda_lock, fcntl.LOCK_EX)
            pex = check_pex(base/'pex', base/'physical/stream')
        digest = sha256(base/'pex/manifest.json')
        update('PEX_VERIFIED', pex_manifest_sha256=digest, raw_extraction=pex['raw_extraction'], power_connectivity=pex['power_connectivity'])
        checkpoint(f'PEX do ECO 8×8 cinco estágios aprovada por auditoria independente `check_pex`, manifesto SHA256 `{digest}`, identidade GDS `{pex["gds_sha256"]}`, MOS {pex["raw_extraction"]["mos"]}, zero divergências capacitivas residuais e conectividade de alimentação verificada. Fila serial `{queue.relative_to(root)}`.')
        for corner in ('TT','SS','FF'):
            folder = base/f'{corner}_read_path_r7'
            attempt = dict(corner=corner, folder=str(folder.relative_to(root)))
            state['attempts'].append(attempt)
            update(f'PREPARING_{corner}')
            rc = run('phase6_public_sense_delay_probe.py', [base/'pex', base/'physical/stream',folder,corner,7,'--stages',5],queue/f'{corner}_prepare.log')
            attempt['prepare_exit'] = rc
            if rc:
                raise RuntimeError(f'{corner} fixture preparation exit {rc}')
            update(f'RUNNING_{corner}', fixture_manifest_sha256=sha256(folder/'manifest.json'))
            rc = run('phase6_public_read_path_probe.py',['run',base/'pex',base/'physical/stream',folder],queue/f'{corner}_run.log')
            attempt['wrapper_exit'] = rc
            proof = verify_attempt(folder,base/'pex',corner,7)
            attempt.update(proof)
            if proof['simulator_exit'] != 0:
                raise RuntimeError(f'{corner} simulator exit {proof["simulator_exit"]}')
            margin_rc = run('phase6_public_sense_capture_margin.py',[folder,folder/'capture_margin_audit.json'],queue/f'{corner}_margin.log')
            attempt['margin_exit'] = margin_rc
            if margin_rc:
                raise RuntimeError(f'{corner} margin audit exit {margin_rc}')
            margin = json.loads((folder/'capture_margin_audit.json').read_text())
            path = json.loads((folder/'read_path_audit.json').read_text())
            passed = (rc == 0 and proof['state']=='PASS_PUBLIC_RC' and proof['cycles_passed']==proof['cycles_total']==4
                      and proof['read_bits_passed']==proof['read_bits_total']==8
                      and margin['valid_read_bits']==8 and min(margin['sense_order_ns'])>0
                      and all(bit['stage']=='OBSERVED_CORRECT' for bit in path['bits']))
            attempt.update(valid_read_bits=margin['valid_read_bits'], sense_order_ns=margin['sense_order_ns'],
                           margin_sha256=sha256(folder/'capture_margin_audit.json'), read_path_sha256=sha256(folder/'read_path_audit.json'), passed=passed)
            update(f'{corner}_DIAGNOSTIC_{"PASS" if passed else "FAIL"}')
            checkpoint(f'ECO 8×8 cinco estágios, piloto {corner} linha 7, wrapper exit {rc}, ngspice exit {proof["simulator_exit"]}, {proof["cycles_passed"]}/4 ciclos, {proof["read_bits_passed"]}/8 bits, {margin["valid_read_bits"]}/8 válidos na captura, WL→SCLK {margin["sense_order_ns"]} ns. Recibo `{proof["receipt_sha256"]}`, audit `{proof["audit_sha256"]}`, margin `{attempt["margin_sha256"]}`, read path `{attempt["read_path_sha256"]}`. Gate diagnóstico {"PASS" if passed else "FAIL"}, evidências em `{folder.relative_to(root)}`. Necessária cobertura completa para caracterização.')
            if not passed:
                update('DIAGNOSTIC_GATE_FAILED', failed_corner=corner)
                raise SystemExit(1)
        update('PVT_DIAGNOSTIC_PASS_FULL_COVERAGE_PENDING')
    except Exception as exc:
        update('ERROR', error=f'{type(exc).__name__}: {exc}')
        raise
