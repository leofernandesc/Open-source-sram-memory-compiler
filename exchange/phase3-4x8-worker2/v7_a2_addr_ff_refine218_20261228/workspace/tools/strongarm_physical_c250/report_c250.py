"""Summarize the physically validated C250 corners with explicit measurement scope."""
import argparse
from pathlib import Path

from prepare_c250 import CORNERS, CLOSURE, ROOT, load, save, sha, source_runs
from analyze_c250 import disambiguate_reference
from analyze_variant import first_mid

REPORT = Path('docs/phase3_oito_strongarm_fisico_tt_ss_ff_20261202.md')
ABSENT = 'NOT_OBSERVED'


def fmt(value, n=3):
    return ABSENT if value is None else f'{value:.{n}f}'.replace('.',',')


def interval(values, digits=3):
    data = [v for v in values if v is not None]
    return f'{fmt(min(data),digits)}–{fmt(max(data),digits)}' if data else ABSENT


def cases(run):
    return {corner:run/('SS_replay/SS' if corner=='SS' else corner) for corner in CORNERS}


def measured(qualification):
    return 'reads' in qualification


def reference_margins(source, project, corner, case):
    receipt = load(case/'preflight.json')
    paths = source_runs(source,project,corner)
    values = {}
    for tag,path in paths.items():
        expected = receipt['references'][tag]
        if expected['status']!='VERIFIED' or not (path/'analysis.json').is_file():
            values[tag] = {'status':ABSENT}
            continue
        assert sha(path/'analysis.json')==expected['files']['analysis.json']
        result = load(path/'analysis.json')
        readout = disambiguate_reference(result)
        assert all(row['verdict']=='PASS' for row in readout.values())
        groups = {b:[r['lanes'][b]['electrical'].get('joint_d_sense_margin_ns')
                      for r in readout.values()] for b in range(8)}
        all_lanes = min((x for values in groups.values() for x in values if x is not None),default=None)
        strong = min((x for b in (3,6,7) for x in groups[b] if x is not None),default=None)
        values[tag] = dict(status='PASS', all_lanes_ns=all_lanes,published_ns=strong if tag=='v6' else all_lanes,
                           analysis_sha256=expected['files']['analysis.json'])
        published = (source/CLOSURE/'c250'/corner/'qualification.json') if tag=='v6' else (path/'qualification.json')
        if published.is_file():
            archived=load(published)
            assert archived['joint_margin_ns'][0]==values[tag]['published_ns'], (tag,corner,values[tag])
            values[tag]['published_receipt_sha256']=sha(published)
    return values


def func_word(value):
    return ABSENT if value is None else f'`0x{value:02X}`'


def details(lines, case, q, result):
    report = load(case/'electrical_comparison.json')['cycles']
    power = load(case/'power.json')
    timing = load(case/'timing_samples.json')['rows']
    lines.extend(['',
        '| Ciclo | Esperado | D | Q | DATA +11 / +11,5 ns |',
        '|---:|---:|---:|---:|---:|'])
    for c,r in q['reads'].items():
        data=' / '.join(func_word(v) for v in r['observed'])
        lines.append(f"| {c} | {func_word(r['expected'])} | {func_word(r['d'])} | {func_word(r['q'])} | {data} |")
    bus=result['bus']
    read_pass=sum(value['verdict']=='PASS' for value in bus['reads'].values())
    write_pass=sum(value['verdict']=='PASS' for value in bus['writes'].values())
    lines.extend(['',f'Barramento C250 com {read_pass}/4 leituras de host aberto e '
                  f'{write_pass}/6 escritas sem oposição sustentada na janela estável.',
        '',
        '| Ciclo | Δ tap80 → tronco (ps) | Δ driver → tronco (ps) | Slew ↑ / ↓ (ps) | Δ v6 (ps) | Δ virtual (ps) | Skew tails (ps) |',
        '|---:|---:|---:|---:|---:|---:|---:|'])
    for c,stage in report.items():
        ref=lambda name: stage['refs'].get(name,{}).get('trunk_delta_physical_minus_reference_ps')
        trunk=stage['trunk']
        lines.append(f"| {c} | {fmt(stage['trunk_after_tap80_ps'],1)} | {fmt(stage['trunk_after_driver_ps'],1)} | "
                     f"{fmt(trunk['up_slew_ps'],1)} / {fmt(trunk['down_slew_ps'],1)} | "
                     f"{fmt(ref(f'v6_physical_{case.name.lower()}'),1)} | "
                     f"{fmt(ref(f'uniform_virtual_{case.name.lower()}'),1)} | {fmt(stage['skew_tail_50_ps'],3)} |")
    lines.extend(['','Δ v6 e Δ virtual comparam a subida de 50% no tronco na mesma posição física.',
                  '', '| Bit | Menor margem de D (ns) | Menor margem de SA/SAB (ns) | Menor margem conjunta (ns) |',
                  '|---:|---:|---:|---:|'])
    for b in range(8):
        observations=[r for r in timing if r['bit']==b]
        vals=[min((r[name] for r in observations if r[name] is not None),default=None)
              for name in ('d_margin_ns','sense_margin_ns','joint_margin_ns')]
        lines.append(f"| {b} | "+' | '.join(map(fmt,vals))+' |')
    lanes=q['limiting_lane']
    if lanes:
        lines.extend(['',f"A menor margem foi de **{fmt(lanes['joint_margin_ns'])} ns**, no "
                      f"ciclo {lanes['cycle']}, bit {lanes['bit']}, limitada por **{lanes['limiter']}**."])
    lines.extend(['','| Ciclo | VDD min (V) | VSS max (mV) | VDD−VSS min (V) | Instante (ns) |',
                  '|---:|---:|---:|---:|---:|'])
    for c,entry in power['cycles'].items():
        window=entry.get('clock_active')
        if not window:
            lines.append(f'| {c} | {ABSENT} | {ABSENT} | {ABSENT} | {ABSENT} |')
            continue
        values=window['lanes'].values()
        diff=window['min_delta']
        lines.append(f"| {c} | {fmt(min(v['vdd_min']['value_v'] for v in values),4)} | "
                     f"{fmt(1000*max(v['vss_max']['value_v'] for v in values),2)} | "
                     f"{fmt(diff['value_v'],4)} | {fmt(diff['time_ns'])} |")
    extremes=[(v['differential_min']['value_v'],v['differential_min']['time_ns'],c,int(bit))
              for c,entry in power['cycles'].items()
              for bit,v in entry.get('clock_active',{}).get('lanes',{}).items()]
    if extremes:
        v,when,c,bit=min(extremes)
        capture=result['reads'][c]['lanes'][bit]['electrical'].get('capture_ns')
        if capture is not None:
            relative= 'após' if when>=capture else 'antes de'
            lines.extend(['',f"O menor diferencial de alimentação foi {fmt(v,4)} V no ciclo {c}, "
                          f"bit {bit}, {fmt(abs(when-capture))} ns {relative} sua captura."])
    polar=q['early_bitline_polarities']
    recovery=q['latest_recovery_ns']
    lines.extend(['',f"Polaridade esperada de BLB−BL no primeiro cruzamento do tail em "
                  f"{polar['expected']}/{polar['recorded']} caminhos observados pelo marcador de 1 µA.",
                  f"Picos de tail de {interval(q.get('tail_peak_ua') or [],2)} µA. "
                  f"Sobreposição tail/reset de {interval(q.get('tail_reset_rise_ps') or [],2)} ps e "
                  f"tail/PRECH de {interval(q.get('tail_prech_fall_ps') or [],2)} ps após captura, "
                  "com o mesmo marcador de 1 µA. "
                  f"A última recuperação medida foi em {fmt(recovery)} ns.",
                  'A alimentação usa o terminal de VDD do PMOS de reset de SA e o VSS local do tail. '
                  'O JSON de potência registra amplitudes, duração diagnóstica acima de 10 mV e simultaneidade.'])
    overlaps=[(c,l['bit'],i) for c,v in report.items() for l in v['lanes']
              for i in l['overlaps']['precharge_overlap_end']['intervals']]
    if overlaps:
        voltages=[v*1000 for _,_,i in overlaps for v in (i['wl_min_v'],i['wl_max_v'])]
        lines.append(f"Nas {len(overlaps)} janelas registradas de tail/PRECH, a WL selecionada ficou "
                     f"em {interval(voltages,3)} mV. Os limites e os níveis de PRECH estão no JSON elétrico.")
    if (case/'precharge_windows.json').is_file():
        entire=load(case/'precharge_windows.json')['cycles']
        full_windows=[r['total_ps'] for cycle in entire.values() for r in cycle.values()]
        lines.append(f"Na janela completa de cada leitura, tail/PRECH variou de "
                     f"{interval(full_windows,2)} ps. As fases e amostras estão em `precharge_windows.json`.")
    if case.name=='FF':
        lines.extend(['','### Caminhos historicamente problemáticos em FF','',
                      '| Ciclo | Bit | Esperado | D/Q/DATA | Margem (ns) | Recuperação (ns) |',
                      '|---:|---:|---:|---:|---:|---:|'])
        for c,b in (('15',6),('15',7),('16',3),('17',3)):
            lane=result['reads'][c]['lanes'][b]
            e=lane['electrical']
            resets=list(e['recovery'].values())
            indices='/'.join(str(lane.get(f'{n}_bit',ABSENT)) for n in ('d','q','data'))
            lines.append(f"| {c} | {b} | {lane['expected']} | {indices} | {fmt(e['joint_d_sense_margin_ns'])} | "
                         f"{fmt(max(resets) if None not in resets else None)} |")
        lines.extend(['','No FF virtual, o contraste anterior mediu 39–57 ps de sobreposição tail/PRECH. '
                      f"No FF físico, a faixa após a captura foi de {interval(q.get('tail_prech_fall_ps') or [],2)} ps "
                      'pelo mesmo marcador de 1 µA.'])
        if q['verdict']=='PHYSICAL_UNIFORM_C250_PASS_FF':
            lines.append('As escritas, a retenção, as leituras e a recuperação cumpriram os critérios da fixture '
                         'com essas formas de onda.')
        if overlaps:
            capture_deltas=[a-result['reads'][c]['lanes'][b]['electrical']['capture_ns']
                            for c,b,entry in overlaps for a in entry['interval_ns']]
            lines.append(f"As amostras de sobreposição pós-captura cobriram {interval(capture_deltas)} ns "
                         "relativos à captura local. As formas de onda e os instantes nativos delimitam essa medida.")
    for issue in result.get('errors',[])+result.get('gaps',[]):
        lines.append(f'- {issue}')
    for failure in result.get('first_divergences',[]):
        lines.append(f"- Primeira divergência localizada no ciclo {failure['cycle']}, bit {failure['bit']}, "
                     f"{failure['stage']} em {fmt(failure['time_ns'],5)} ns.")


def consolidate(run, ref, project):
    directory=cases(run)
    q = {c:(load(p/'qualification.json') if (p/'qualification.json').exists() else {'verdict':'INCONCLUSIVE'})
         for c,p in directory.items()}
    refs={c:reference_margins(ref,project,c,p) for c,p in directory.items()}
    allpass=all(q[c]['verdict']==f'PHYSICAL_UNIFORM_C250_PASS_{c}' for c in CORNERS)
    outcome='PHYSICAL_UNIFORM_C250_PASS_TT_SS_FF' if allpass else (
        'C250_FUNCTIONAL_FAILURE' if any('_FAIL_' in x['verdict'] for x in q.values()) else 'INCONCLUSIVE')
    minima=[(x['limiting_lane']['joint_margin_ns'],c,x['limiting_lane']) for c,x in q.items()
            if x.get('limiting_lane')]
    worst=min(minima,key=lambda item:item[0]) if minima else None
    preparation=load(run/'preparation.json')
    summary=dict(verdict=outcome,qualification='NOT_CHARACTERIZED',identity=preparation['identity'],
                 corners=q,references=refs,limiting_corner=worst[1] if worst else None)
    save(run/'consolidated.json',summary)

    lines=['# Fase 3 — Fechamento funcional C250 pós-layout','',f'**`{outcome}`**','',
        'Macro 4×8 `macro_r05` de 540 × 380 µm com oito StrongARM uniformes, 32 bitcells e 16 buffers '
        'no worktree `feature/phase3-infra-leonardo`. '
        'O escopo é a fixture C250 de 250 ns em SKY130A, VDD de 1,8 V, 27 °C e carga de 10 fF por DATA. '
        'A qualificação elétrica geral permanece `NOT_CHARACTERIZED`.','',
        '## Identidade, generalização e preflight','']
    for label,digest in preparation['identity'].items():
        lines.append(f'- {label.upper()} `{digest}`')
    lines.extend(['','O binding preservou todos os 31.810 cartões X/R/C após renomeação bijetiva. '
                  'A auditoria confirmou os 88 transistores dos oito StrongARM, 40 gates de SCLK e 319 arquivos de modelos. '
                  'Os decks físicos diferem apenas no seletor da seção TT, SS ou FF. '
                  'A preparação barra comparações entre corners distintos. Os scripts da rodada SS foram preservados.',
                  '', 'A reanálise offline de SS reproduziu os 32 caminhos, os resultados funcionais, '
                  'as margens, a recuperação, SCLK e as medições de alimentação. Os CSVs foram idênticos byte a byte. '
                  'As diferenças nos JSONs se limitaram aos metadados de proveniência do corner e aos novos '
                  'registros das amostras e do caminho limitante. SS reutilizou exclusivamente as ondas arquivadas.',
                  '', 'O runner histórico executa TT seguido de FF com 120 minutos por tentativa, '
                  'janela de 20 minutos sem progresso e verificação de hashes antes e depois. '
                  'Os comandos e as dependências constam de [REPRODUCAO.md]'
                  '(../build/phase3/strongarm_uniform_physical_tt_ss_ff_20261202/REPRODUCAO.md).',
                  '', '## Resultados por corner','',
                  '| Corner | v6 física | Uniforme virtual | Uniforme física | Escritas | Q/QB | Caminhos | Tempo (min) |',
                  '|---|---|---|---|---:|---:|---:|---:|'])
    for c,case in directory.items():
        rec=load(case/'simulation.json') if (case/'simulation.json').is_file() else {}
        data=q[c]
        measurements=['—']*3
        if measured(data):
            measurements=[f"{data['writes']}/6",f"{data['retained_pairs']}/48",f"{data['lane_evidence_counts']['PASS']}/32"]
        lines.append(f"| {c} | {refs[c]['v6']['status']} | {refs[c]['virtual']['status']} | `{data['verdict']}` | "
                     f"{' | '.join(measurements)} | {fmt(rec.get('elapsed_s',0)/60,2) if rec else ABSENT} |")
    lines.extend(['','| Corner | v6 publicada (ns) | v6 em todos os caminhos (ns) | Uniforme virtual (ns) | Uniforme física (ns) |',
                  '|---|---:|---:|---:|---:|'])
    for c,data in q.items():
        v6=refs[c]['v6']
        lines.append(f"| {c} | {fmt(v6.get('published_ns'))} | {fmt(v6.get('all_lanes_ns'))} | "
                     f"{fmt(refs[c]['virtual'].get('published_ns'))} | {fmt((data.get('joint_margin_ns') or [None])[0])} |")
    lines.extend(['',
        'As margens usam o mínimo entre estabilidade de D e decisão de SA/SAB antes da captura local. '
        'A coluna v6 publicada é a referência histórica dos três StrongARM dos bits 3, 6 e 7. '
        'A coluna seguinte usa os 32 caminhos da mesma onda, incluindo os cinco senses nativos. '
        'Os dois mínimos da v6 coincidem nos três corners. '
        'As versões uniformes medem os 32 caminhos StrongARM. O preflight verificou estímulos, carga, '
        'VDD, temperatura e os modelos de cada controle.'])
    if worst:
        _margin,c,w=worst
        lines.extend(['',f"O menor resultado entre os corners físicos concluídos foi **{c}, ciclo {w['cycle']}, bit {w['bit']}, "
                      f"{w['limiter']}**, com **{fmt(w['joint_margin_ns'])} ns** de margem conjunta."])
    lines.extend(['','O CSV de cada corner concluído registra os 32 caminhos por ciclo e bit. '
                  '`timing_samples.json` preserva as amostras que delimitam a captura e a estabilidade. '
                  'Valores interpolados de skew abaixo do passo local são diagnósticos. '
                  'As ondas nativas dos ensaios concluídos estão nos diretórios da campanha e no checkpoint SS.',
                  '', 'O tronco é medido na coordenada histórica de 432,040 × 164,520 µm. '
                  'A renumeração de nós do PEX foi resolvida no mapa físico. A capacitância explícita de SCLK '
                  'é 179,437 fF na macro uniforme física, 216,24 fF na uniforme virtual e 151,207 fF na v6.'])
    for c,case in directory.items():
        lines.extend(['',f'## {c} — Evidência funcional e elétrica',''])
        if measured(q[c]):
            record=load(case/'simulation.json')
            mode='reanálise da tentativa arquivada' if c=='SS' else 'tentativa única desta campanha'
            lines.extend([f"{mode.capitalize()} com `{record['status']}`, "
                          f"código de saída {record['returncode']}, "
                          f"{format(q[c]['sample_count'], ',').replace(',', '.')} amostras e passo máximo observado "
                          f"de {fmt(q[c]['max_step_ps'])} ps. "
                          f"O SHA-256 de `waveform.dat` é `{record['waveform_sha256']}`.",
                          ''])
            if (case/'ngspice.log').is_file() and 'Transient op finished successfully' in (case/'ngspice.log').read_text():
                lines.extend(['O ngspice usou seu procedimento transiente interno para concluir o ponto de '
                              'operação após os avisos de stepping na partida. As opções da fixture '
                              'permaneceram fixas.', ''])
            details(lines,case,q[c],load(case/'analysis.json'))
        else:
            lines.append('Sem onda completa e observação funcional suficiente neste corner.')
            rec = load(case/'simulation.json') if (case/'simulation.json').is_file() else {}
            if rec.get('termination') == 'HOST_SHUTDOWN_CONFIRMED':
                lines.extend(['',
                    f"O log do ngspice registrou avanço até **{fmt(rec['last_progress_ns'])} ns**. "
                    f"Foram {fmt(rec['elapsed_s']/60,2)} min de relógio entre o início da tentativa e "
                    'a parada observada do contêiner. Esse tempo veio da auditoria após a reinicialização.',
                    '', 'O journal registrou o desligamento do host, o encerramento do Docker e a parada '
                    'forçada do contêiner. O estado do contêiner foi `137` com `OOMKilled=false`. '
                    'O código de saída próprio do ngspice ficou indisponível. O identificador de boot mudou.',
                    '', 'A fixture grava as ondas ao término de `tran`. A tentativa preservada contém '
                    'o deck, o log de progresso e a auditoria do desligamento. Escritas, retenção, '
                    'leitura, margens e sobreposição tail/PRECH em FF físico ficaram `NOT_OBSERVED`.',
                    '', 'O próximo ensaio necessário é uma tentativa de FF em diretório separado com '
                    'o deck e o PEX já conferidos, mediante autorização para repetir o transiente.'])
    lines.extend(['','## Alcance e próximo ensaio','',
                  'A evidência se limita à tensão, temperatura, sequência temporal e carga da fixture. '
                  'Os diagnósticos de barramento da C250 cobrem os trechos observados nas leituras '
                  'e nas escritas estáveis. TE_B, Hi-Z e handoff em todos os ciclos exigem a regressão integrada.'])
    if allpass:
        lines.extend(['', 'A próxima etapa recomendada é a regressão integrada pós-layout de 18 ciclos com o mesmo PEX congelado. '
                      'Ela inclui nove leituras, seis escritas, idle, transições, Hi-Z, handoff, recuperação e retenção.'])
    (ROOT/REPORT).write_text('\n'.join(lines)+'\n')
    print(outcome)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for field in ('campaign','source_phase3','workspace_phase3'):
        parser.add_argument(field,type=Path)
    args=parser.parse_args()
    consolidate(args.campaign.resolve(),args.source_phase3.resolve(),args.workspace_phase3.resolve())
