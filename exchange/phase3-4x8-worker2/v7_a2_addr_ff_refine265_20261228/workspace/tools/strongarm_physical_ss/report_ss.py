"""Render a report from audited SS evidence."""
import argparse
import csv
from pathlib import Path

from prepare_ss import load

WORK = Path(__file__).resolve().parents[2]
REPORT = WORK/'docs/phase3_oito_strongarm_fisico_ss_20261202.md'
MISSING = 'NOT_OBSERVED'


def fmt(value, precision=3):
    return MISSING if value is None else f'{value:.{precision}f}'.replace('.',',')


def rng(values, precision=3):
    present = [x for x in values if x is not None]
    return f'{fmt(min(present),precision)}–{fmt(max(present),precision)}' if present else MISSING


def hexword(word):
    return MISSING if word is None else f'`0x{word:02X}`'


def summary_table(physical, v6, virtual, in_case):
    # The virtual binding is hierarchical. Expand five StrongARM and two buffers per lane.
    from build_variant import cards
    top = cards((virtual/'binding.spice').read_text())
    top_devices = sum(key.startswith('x') and not key.startswith(('xuniform','xbuf_uniform')) and kw[4].startswith('sky130_fd_pr__')
               for key,kw in top.items())
    virtual_mos = top_devices + 5*(11+8)
    lines = []
    rows = [('MOS','1.785',f'{virtual_mos:,}'.replace(',','.'),'1.845'),
            ('Capacitância explícita de SCLK','151,207 fF','216,24 fF','179,437 fF'),
            ('Escritas','6/6','6/6',f"{physical['writes']}/6" if in_case else MISSING),
            ('Leituras por caminho','32/32','32/32',f"{physical['lane_evidence_counts']['PASS']}/32" if in_case else MISSING),
            ('Margem conjunta mínima','1,827 ns','1,612 ns',
             f"{fmt((physical['joint_margin_ns'] or [None])[0])} ns" if in_case else MISSING),
            ('Recuperação','PASS','PASS',physical.get('recovery',MISSING)),
            ('Slew 20–80% na subida do tronco (ps)',*[
                 rng(c['clocks']['trunk']['triple']['up_slew_ps'] for c in load(x/'analysis.json')['reads'].values())
                 for x in (v6,virtual)], physical.get('slew',MISSING))]
    return '\n'.join('| '+' | '.join(row)+' |' for row in rows)


def diagnostics(lines, run, result, q):
    from analyze_variant import first_mid
    e = load(run/'electrical_comparison.json')['cycles']
    power = load(run/'power.json')
    lines.extend(['## Distribuição de SCLK','',
        'O ponto histórico de comparação está em 432,040 × 164,520 µm. A extração o renomeou de '
        '`macro_core.sense_drive.X.n0` para `macro_core.sense_drive.X.n1`. O terminal independente '
        'do driver é `macro_core.sense_drive.X.t7` em 322,325 × 71,280 µm. As diferenças abaixo '
        'foram medidas no waveform. Os valores negativos indicam que a borda física chegou antes da referência.',
        '',
        '| Ciclo | Tronco 50% (ns) | Slew 20–80% ↑ / ↓ (ps) | Tap80 → tronco (ps) | Driver → tronco (ps) | Δ v6 (ps) | Δ virtual (ps) | Skew dos tails (ps) |',
        '|---|---:|---:|---:|---:|---:|---:|---:|'])
    for cycle,r in e.items():
        trunk = r['trunk']
        lines.append(f"| {cycle} | {fmt(first_mid(trunk))} | {fmt(trunk['up_slew_ps'],1)} / {fmt(trunk['down_slew_ps'],1)} | "
            f"{fmt(r['trunk_after_tap80_ps'],1)} | {fmt(r['trunk_after_driver_ps'],1)} | "
            f"{fmt(r['refs']['v6_physical_ss']['trunk_delta_physical_minus_reference_ps'],1)} | "
            f"{fmt(r['refs']['uniform_virtual_ss']['trunk_delta_physical_minus_reference_ps'],1)} | "
            f"{fmt(r['skew_tail_50_ps'],2)} |")
    virtual_delta = [r['refs']['uniform_virtual_ss']['trunk_delta_physical_minus_reference_ps'] for r in e.values()]
    if all(value is not None for value in virtual_delta):
        if max(virtual_delta)<0:
            lines.extend(['',f'O layout físico antecipou a subida no tronco em {rng([-v for v in virtual_delta],1)} ps frente ao virtual.'])
        elif min(virtual_delta)>0:
            lines.extend(['',f'O layout físico atrasou a subida no tronco em {rng(virtual_delta,1)} ps frente ao virtual.'])
        else:
            lines.extend(['',f'A diferença da subida no tronco variou entre {rng(virtual_delta,1)} ps frente ao virtual.'])
    lines.extend(['','Os instantes de ativação de cada tail e o slew por ramo estão em `electrical_comparison.json`. '
                  'A redução da capacitância explícita, isoladamente, não determina o atraso.','',
        '## Margens, escalonamento e assimetria','','As margens conjuntas usam o mínimo entre a decisão estável '
        'de SA/SAB e a estabilidade de D antes da captura.','',
        '| Bit | Menor margem conjunta (ns) | Menor margem de D (ns) | Menor margem do sense (ns) | Última recuperação (ns) |',
        '|---:|---:|---:|---:|---:|'])
    stock = lambda token: fmt(float(token)) if token else MISSING
    with (run/'per_bit.csv').open() as stream:
        for row in csv.reader(stream):
            if row[0] != 'bit':
                lines.append('| '+row[0]+' | '+' | '.join(stock(t) for t in row[1:])+' |')
    lines.extend(['',
        'O bit 5 foi escalonado em 27 µm e seu caminho mínimo de SCLK mede 865,192 Ω no PEX. '
        'O bit 3 tem a maior diferença de capacitância explícita entre BL e BLB, cerca de 3,45 fF. '
        'A tabela mostra as duas polaridades observadas. O diferencial foi amostrado na primeira subida de |I(tail)| acima de 1 µA.',
        '',
        '| Ciclo | Bit | Valor | Tail 50% (ns) | BLB−BL (mV) | SA/SAB estáveis (ns) | Margem (ns) | Recuperação final (ns) | VDD−VSS mínimo (V) |',
        '|---:|---:|---:|---:|---:|---:|---:|---:|---:|'])
    for c,r in e.items():
        for bit in (3,5):
            m = r['lanes'][bit]
            diff = m['blb_minus_bl_at_tail_1ua_v']
            lo = power['cycles'][c].get('clock_active',{}).get('lanes',{}).get(str(bit),{})
            last = list(m['recovery_ns'].values())
            lines.append(f"| {c} | {bit} | {m['expected']} | {fmt(m['activation_ns'])} | "
                f"{fmt(diff*1000 if diff is not None else None,2)} | {fmt(m['sense_stable_ns'])} | "
                f"{fmt(m['joint_margin_ns'])} | {fmt(max(last) if None not in last else None)} | "
                f"{fmt(lo.get('differential_min',{}).get('value_v'),4)} |")
    poles = [r['lanes'][3] for r in e.values()]
    for logic in (0,1):
        group = [m for m in poles if m['expected']==logic]
        lines.extend(['',f'No bit 3, a polaridade {logic} teve margem conjunta de '
                      f"{rng(m['joint_margin_ns'] for m in group)} ns nas leituras observadas."])
    rest_margins = [m['joint_margin_ns'] for r in e.values() for m in r['lanes'] if m['bit']!=5]
    lines.extend(['',f'As sete colunas além da 5 tiveram margens conjuntas de {rng(rest_margins)} ns. '
                  'A posição do bit 5 e a assimetria de C são referências físicas. A fixture usa endereços e históricos '
                  'diferentes entre ciclos, o que limita a atribuição causal de diferenças de margem.','',
        '## Alimentação local, reset e pré-carga','',
        'As medições de VDD e VSS são dos terminais extraídos do PMOS de reset de SA e do NMOS de tail, '
        'respectivamente. A janela ativa vai da subida de 20% no tronco à última descida de 20% nos tails. '
        'As durações usam um marcador diagnóstico de 10 mV de queda ou elevação em relação aos pinos públicos. '
        'O JSON também registra as janelas até a captura e a recuperação e o instante de cada extremo.',
        '',
        '| Ciclo | Menor VDD local (V) | Maior VSS local (mV) | Menor VDD−VSS (V) | Mais colunas simultâneas >10 mV | Maior excursão contínua VDD / VSS (ps) |',
        '|---:|---:|---:|---:|---:|---:|'])
    for c,entry in power['cycles'].items():
        if 'clock_active' not in entry:
            lines.append(f'| {c} | {MISSING} | {MISSING} | {MISSING} | {MISSING} | {MISSING} |')
            continue
        active = entry['clock_active']
        bits = active['lanes'].values()
        lines.append(f"| {c} | {fmt(min(x['vdd_min']['value_v'] for x in bits),4)} | "
            f"{fmt(max(x['vss_max']['value_v'] for x in bits)*1000,2)} | {fmt(active['min_delta']['value_v'],4)} | "
            f"{active['max_simultaneous_columns']} | {fmt(max(x['vdd_drop']['longest_ps'] for x in bits),1)} / "
            f"{fmt(max(x['vss_lift']['longest_ps'] for x in bits),1)} |")
    active_values = [(rail['differential_min']['value_v'], c, int(bit), rail['differential_min']['time_ns'])
                     for c,entry in power['cycles'].items()
                     for bit,rail in entry.get('clock_active',{}).get('lanes',{}).items()]
    if active_values:
        value,c,bit,when = min(active_values)
        cap = result['reads'][c]['lanes'][bit]['electrical'].get('capture_ns')
        delta = '' if cap is None else (f", {fmt(abs(when-cap))} ns "
                                         + ('depois' if when>cap else 'antes') + ' da captura')
        lines.extend(['',f"O menor VDD−VSS na janela de clock ocorreu no bit {bit} do ciclo {c}, "
                      f"em {fmt(when)} ns{delta}."])
    lines.extend(['','| Medida elétrica | v6 física SS | Uniforme virtual SS | Uniforme física SS |',
        '|---|---:|---:|---:|'])
    for label,key,scale,precision in (
        ('Menor VDD local (V)','vdd_min',1,4),('Maior VSS local (mV)','vss_max',1000,2),
        ('Menor VDD−VSS local (V)','differential_min',1,4)
    ):
        values = []
        for record in [*power.get('references',{}).values(),power]:
            observations = [item[key]['value_v']*scale for cycle in record.get('cycles',{}).values()
                            for item in cycle.get('clock_active',{}).get('lanes',{}).values()]
            func = max if key=='vss_max' else min
            values.append(fmt(func(observations,default=None),precision))
        lines.append('| '+label+' | '+' | '.join(values)+' |')
    lines.extend(['','A v6 mede terminais nativos nos cinco senses originais. No virtual, os cinco senses '
                  'inseridos usam portas locais do modelo híbrido. A leitura nominal de cada ponto é '
                  'comparável como referência diagnóstica dentro da respectiva topologia.'])
    vals = lambda k:q.get(k) or []
    lines.extend(['',
        f"Pico do tail nos 32 caminhos de {rng(vals('tail_peak_ua'),2)} µA. "
        f"Sobreposição tail/reset na avaliação de {rng(vals('tail_reset_rise_ps'),2)} ps. "
        f"Sobreposição tail/PRECH após captura de {rng(vals('tail_prech_fall_ps'),2)} ps. "
        'A comparação utiliza 1 µA. Os intervalos amostrados de WL e PRECH estão em `electrical_comparison.json`.'])
    overlaps = [interval for r in e.values() for m in r['lanes']
                for interval in m['overlaps']['precharge_overlap_end']['intervals']]
    if overlaps:
        lines.extend(['',f"Durante tail/PRECH, WL selecionada ficou entre "
                       f"{fmt(min(x['wl_min_v'] for x in overlaps)*1000,2)} e "
                       f"{fmt(max(x['wl_max_v'] for x in overlaps)*1000,2)} mV."])
    qi = q.get('latest_recovery_ns')
    lines.extend(['',f"A última recuperação observada de SA/SAB, nós intermediários e BL/BLB ocorreu em {fmt(qi)} ns. "
                  'Os valores mínimos de alimentação e as excursões são observações diretas dos terminais. '
                  'As resistências efetivas do PEX não foram multiplicadas pelo pico de corrente para inferir a queda.',
                  ''])


def render(run,v6,virtual,report):
    a = load(run/'analysis.json')
    q = load(run/'qualification.json')
    preflight = load(run/'preflight.json')
    sim = load(run/'simulation.json')
    physical = dict(q)
    have = 'reads' in a
    if have:
        current = load(run/'electrical_comparison.json')['cycles']
        physical.update(slew=rng(c['trunk']['up_slew_ps'] for c in current.values()),
            recovery='PASS' if all(None not in m['recovery_ns'].values()
                                   for c in current.values() for m in c['lanes']) else 'Ver análise')
    lines = [
        '# Fase 3 — C250 pós-layout da SRAM 4×8 uniforme em SS','',
        f"**`{q['verdict']}`**",'',
        'Experimento da macro `macro_r05` no worktree `feature/phase3-infra-leonardo`, '
        'HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33`. '
        'O PEX distribuído auditado por LVS DC é o circuito sob teste. '
        'SS, 27 °C, VDD de 1,8 V, 10 fF por DATA, passo máximo de 25 ps e a sequência histórica de 250 ns.',
        '', '## Preflight e execução','',
    ]
    for key,hash_ in preflight['pinned'].items():
        lines.append(f"- {key.upper()} `{hash_}`")
    lines.extend(['',
        'Os hashes dos recibos DRC, LVS e conservação de capacitâncias foram verificados. '
        'O binding conserva todos os 31.810 cartões X/R/C do PEX por renomeação bijetiva dos nós. '
        'Foram auditados os 88 MOS dos oito StrongARM, os 40 gates de SCLK, os 32 pares de armazenamento, '
        'as polaridades de BL/BLB e SA/SAB, a alimentação local e os terminais D/Q. '
        f"O preflight conferiu {preflight['model_files']} arquivos SKY130A. A fixture "
        'equivale à v6 e ao SS virtual em estímulos, cargas e critérios. Seu único delta é a exportação e seleção de sondas.',
        '',
        f"Tempo do runner de {fmt(sim.get('elapsed_s')/60 if sim.get('elapsed_s') is not None else None,2)} min. "
        f"Último tempo exportado de {fmt(sim.get('simulation_ns'))} ns, código de saída `{sim.get('returncode')}` "
        f"e término `{sim.get('termination')}`. Tentativa única com teto de 120 min e "
        'monitoramento do runner histórico. Os detalhes ficam em `simulation.json` e `progress.jsonl`.',
        '', '## Funcionalidade e comparação','',
        '| Métrica | v6 física SS | Uniforme virtual SS | Uniforme física SS |',
        '|---|---:|---:|---:|',summary_table(physical,v6,virtual,have),''])
    if 'Transient op finished successfully' in (run/'ngspice.log').read_text():
        lines.extend(['O ngspice concluiu o ponto de operação pelo procedimento transiente interno '
                      'após avisos nas tentativas de stepping. O deck preservou o método e as opções históricos.',
                      ''])
    if have:
        lines.extend([f"Retenção de **{q['retained_pairs']}/48** pares Q/QB nas janelas após WL. "
              f"Foram registrados {q['sample_count']} instantes com máximo de {fmt(q['max_step_ps'])} ps entre amostras. "
              'Os observadores históricos conferem D no clock local de captura, Q a +11 ns e DATA a +11,5 ns. '
              'Os diagnósticos de contenção e de propriedade do barramento da C250 ficam em `analysis.json`.',
              '', '| Ciclo | Esperado | D | Q | DATA em +11 e +11,5 ns |',
              '|---|---:|---:|---:|---:|'])
        for cycle,data in q['reads'].items():
            words = ' / '.join(hexword(x) for x in data['observed'])
            lines.append(f"| {cycle} | {hexword(data['expected'])} | {hexword(data['d'])} | {hexword(data['q'])} | {words} |")
        lines.extend(['','A trilha por bit está em `lanes.csv` e os intervalos internos brutos em `analysis.json`.',''])
        if q.get('joint_margin_ns'):
            observed = [(lane['electrical']['joint_d_sense_margin_ns'],c,lane['bit'])
                         for c,read in a['reads'].items() for lane in read['lanes']
                         if lane['electrical']['joint_d_sense_margin_ns'] is not None]
            minimum,cycle,bit = min(observed)
            lines.extend([f"A menor margem conjunta foi de **{fmt(minimum)} ns** no bit {bit} "
                          f"do ciclo {cycle}.", ''])
        good_bus = {role:sum(r['verdict']=='PASS' for r in a['bus'][role].values())
                    for role in ('reads','writes')}
        lines.extend([f"O diagnóstico do barramento passou em {good_bus['reads']}/4 leituras "
                      f"e {good_bus['writes']}/6 escritas. No alcance da C250, o host permaneceu aberto "
                      "nas leituras normais e as escritas não apresentaram corrente oposta sustentada "
                      "na janela estável. A cobertura completa de TE_B, Hi-Z e handoff pertence à regressão integrada.", ''])
        polarity=q.get('early_bitline_polarities',{})
        lines.extend([f"No primeiro cruzamento de 1 µA do tail, a polaridade esperada de BLB−BL apareceu "
                      f"em {polarity.get('expected',MISSING)}/{polarity.get('recorded',MISSING)} caminhos registrados.",
                      ''])
        diagnostics(lines,run,a,q)
        old=load(v6/'qualification.json')
        hybrid=load(virtual/'qualification.json')
        lines.extend(['| Correntes e sobreposição | v6 física nos três StrongARM | Uniforme virtual | Uniforme física |',
                      '|---|---:|---:|---:|'])
        for label,k1,k2 in (('Pico de tail (µA)','tail_peak_ua','tail_peak_ua'),
                            ('Tail/reset na subida (ps)','overlap_rise_ps','tail_reset_rise_ps'),
                            ('Tail/PRECH na descida (ps)','overlap_precharge_fall_ps','tail_prech_fall_ps')):
            lines.append(f"| {label} | {rng(old.get(k1) or [],2)} | "
                         f"{rng(hybrid.get(k2) or [],2)} | {rng(q.get(k2) or [],2)} |")
        lines.append('')
        if a.get('errors') or a.get('gaps'):
            lines.extend(['## Divergências e lacunas',''])
            for message in a.get('errors',[])+a.get('gaps',[]):
                lines.append('- '+message)
            for item in a.get('first_divergences',[]):
                lines.append(f"- Ciclo {item['cycle']}, bit {item['bit']}, {item['stage']} em {fmt(item['time_ns'],5)} ns.")
            lines.append('')
    else:
        lines.extend(['O transiente ou a exportação ficou incompleto. Os logs e a telemetria documentam a tentativa.',''])
    lines.extend(['## Reprodução e alcance','',
        'A montagem reproduziu byte a byte o deck, o binding e o mapa. '
        'Os testes offline reproduziram também os resultados arquivados do SS virtual. '
        'A análise suplementar desta rodada corrigiu a leitura das chaves dos ciclos no registro em memória '
        'e foi repetida sobre a mesma onda. A simulação e os critérios do observador permaneceram os mesmos.',
        '',
        'Os comandos e os checkpoints requeridos estão em '
        '[REPRODUCAO_SS.md](../build/phase3/strongarm_uniform_physical_ss_20261202/REPRODUCAO_SS.md). '
        'A execução permaneceu local. TT, FF, a regressão de 18 ciclos e a caracterização elétrica ampla '
        'seguem pendentes.'])
    if q['verdict'] == 'PHYSICAL_UNIFORM_C250_PASS_SS':
        lines.append('A etapa seguinte recomendada é C250 pós-layout em TT e FF, com o mesmo PEX congelado.')
    if q['verdict'] == 'PHYSICAL_UNIFORM_C250_FAIL_SS':
        divergences = a.get('first_divergences',[])
        if divergences:
            first = divergences[0]
            lines.append(f"O menor contraste proposto é comparar as ondas da etapa {first['stage']} "
                         f"do bit {first['bit']} no ciclo {first['cycle']} com a referência SS, "
                         f"em torno de {fmt(first['time_ns'],5)} ns, preservando estímulos e PEX.")
        else:
            lines.append('O contraste seguinte deve isolar a primeira etapa divergente nas janelas registradas com o PEX atual.')
    report.write_text('\n'.join(lines)+'\n')


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    for name in ('run','v6','virtual'):
        parser.add_argument(name,type=Path)
    args=parser.parse_args()
    render(args.run,args.v6,args.virtual,REPORT)
