# Fase 3 — C250 pós-layout da SRAM 4×8 uniforme em SS

**`PHYSICAL_UNIFORM_C250_PASS_SS`**

Experimento da macro `macro_r05` no worktree `feature/phase3-infra-leonardo`, HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33`. O PEX distribuído auditado por LVS DC é o circuito sob teste. SS, 27 °C, VDD de 1,8 V, 10 fF por DATA, passo máximo de 25 ps e a sequência histórica de 250 ns.

## Preflight e execução

- GDS `05196357a3e19f8f5548a06e2d7e16b5081f6e7a776c839a6e6891af512eb91f`
- LEF `c4361617edb9ae967985d4c16883d6791bd00bc5fdb98f46e19a7adff3d38814`
- PEX `431dc268ed230373408c6b5ebfb950fec9657267b42d46e1bd90f58a6c01e36a`

Os hashes dos recibos DRC, LVS e conservação de capacitâncias foram verificados. O binding conserva todos os 31.810 cartões X/R/C do PEX por renomeação bijetiva dos nós. Foram auditados os 88 MOS dos oito StrongARM, os 40 gates de SCLK, os 32 pares de armazenamento, as polaridades de BL/BLB e SA/SAB, a alimentação local e os terminais D/Q. O preflight conferiu 319 arquivos SKY130A. A fixture equivale à v6 e ao SS virtual em estímulos, cargas e critérios. Seu único delta é a exportação e seleção de sondas.

Tempo do runner de 58,35 min. Último tempo exportado de 250,000 ns, código de saída `0` e término `PROCESS_EXIT`. Tentativa única com teto de 120 min e monitoramento do runner histórico. Os detalhes ficam em `simulation.json` e `progress.jsonl`.

## Funcionalidade e comparação

| Métrica | v6 física SS | Uniforme virtual SS | Uniforme física SS |
|---|---:|---:|---:|
| MOS | 1.785 | 1.845 | 1.845 |
| Capacitância explícita de SCLK | 151,207 fF | 216,24 fF | 179,437 fF |
| Escritas | 6/6 | 6/6 | 6/6 |
| Leituras por caminho | 32/32 | 32/32 | 32/32 |
| Margem conjunta mínima | 1,827 ns | 1,612 ns | 1,722 ns |
| Recuperação | PASS | PASS | PASS |
| Slew 20–80% na subida do tronco (ps) | 890,369–911,328 | 1100,949–1104,162 | 1009,360–1017,462 |

O ngspice concluiu o ponto de operação pelo procedimento transiente interno após avisos nas tentativas de stepping. O deck preservou o método e as opções históricos.

Retenção de **48/48** pares Q/QB nas janelas após WL. Foram registrados 13891 instantes com máximo de 25,000 ps entre amostras. Os observadores históricos conferem D no clock local de captura, Q a +11 ns e DATA a +11,5 ns. Os diagnósticos de contenção e de propriedade do barramento da C250 ficam em `analysis.json`.

| Ciclo | Esperado | D | Q | DATA em +11 e +11,5 ns |
|---|---:|---:|---:|---:|
| 14 | `0xAA` | `0xAA` | `0xAA` | `0xAA` / `0xAA` |
| 15 | `0x0F` | `0x0F` | `0x0F` | `0x0F` / `0x0F` |
| 16 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |
| 17 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |

A trilha por bit está em `lanes.csv` e os intervalos internos brutos em `analysis.json`.

A menor margem conjunta foi de **1,722 ns** no bit 3 do ciclo 16.

O diagnóstico do barramento passou em 4/4 leituras e 6/6 escritas. No alcance da C250, o host permaneceu aberto nas leituras normais e as escritas não apresentaram corrente oposta sustentada na janela estável. A cobertura completa de TE_B, Hi-Z e handoff pertence à regressão integrada.

No primeiro cruzamento de 1 µA do tail, a polaridade esperada de BLB−BL apareceu em 32/32 caminhos registrados.

## Distribuição de SCLK

O ponto histórico de comparação está em 432,040 × 164,520 µm. A extração o renomeou de `macro_core.sense_drive.X.n0` para `macro_core.sense_drive.X.n1`. O terminal independente do driver é `macro_core.sense_drive.X.t7` em 322,325 × 71,280 µm. As diferenças abaixo foram medidas no waveform. Os valores negativos indicam que a borda física chegou antes da referência.

| Ciclo | Tronco 50% (ns) | Slew 20–80% ↑ / ↓ (ps) | Tap80 → tronco (ps) | Driver → tronco (ps) | Δ v6 (ps) | Δ virtual (ps) | Skew dos tails (ps) |
|---|---:|---:|---:|---:|---:|---:|---:|
| 14 | 176,694 | 1009,4 / 345,1 | 847,9 | 31,3 | 40,4 | -102,2 | 0,51 |
| 15 | 196,694 | 1017,5 / 344,5 | 848,0 | 31,7 | 52,0 | -98,4 | 0,52 |
| 16 | 216,688 | 1010,3 / 345,2 | 842,3 | 31,4 | 44,2 | -104,6 | 0,51 |
| 17 | 236,688 | 1009,8 / 345,3 | 842,3 | 31,5 | 44,1 | -104,5 | 0,51 |

O layout físico antecipou a subida no tronco em 98,4–104,6 ps frente ao virtual.

Os instantes de ativação de cada tail e o slew por ramo estão em `electrical_comparison.json`. A redução da capacitância explícita, isoladamente, não determina o atraso.

## Margens, escalonamento e assimetria

As margens conjuntas usam o mínimo entre a decisão estável de SA/SAB e a estabilidade de D antes da captura.

| Bit | Menor margem conjunta (ns) | Menor margem de D (ns) | Menor margem do sense (ns) | Última recuperação (ns) |
|---:|---:|---:|---:|---:|
| 0 | 1,849 | 1,849 | 2,593 | 247,100 |
| 1 | 1,800 | 1,800 | 2,594 | 247,069 |
| 2 | 1,849 | 1,849 | 2,568 | 247,119 |
| 3 | 1,722 | 1,722 | 2,565 | 247,083 |
| 4 | 1,889 | 1,889 | 2,554 | 247,119 |
| 5 | 1,763 | 1,763 | 2,482 | 247,144 |
| 6 | 1,839 | 1,839 | 2,436 | 247,119 |
| 7 | 1,744 | 1,744 | 2,476 | 247,144 |

O bit 5 foi escalonado em 27 µm e seu caminho mínimo de SCLK mede 865,192 Ω no PEX. O bit 3 tem a maior diferença de capacitância explícita entre BL e BLB, cerca de 3,45 fF. A tabela mostra as duas polaridades observadas. O diferencial foi amostrado na primeira subida de |I(tail)| acima de 1 µA.

| Ciclo | Bit | Valor | Tail 50% (ns) | BLB−BL (mV) | SA/SAB estáveis (ns) | Margem (ns) | Recuperação final (ns) | VDD−VSS mínimo (V) |
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| 14 | 3 | 1 | 176,694 | -884,57 | 177,501 | 2,567 | 187,127 | 1,7801 |
| 14 | 5 | 1 | 176,694 | -850,62 | 177,501 | 2,572 | 187,127 | 1,7794 |
| 15 | 3 | 1 | 196,694 | -724,55 | 197,477 | 2,591 | 207,120 | 1,7834 |
| 15 | 5 | 0 | 196,694 | 475,48 | 197,591 | 1,763 | 207,101 | 1,7643 |
| 16 | 3 | 0 | 216,688 | 528,10 | 217,498 | 1,722 | 227,089 | 1,7650 |
| 16 | 5 | 1 | 216,688 | -641,02 | 217,523 | 2,550 | 227,132 | 1,7804 |
| 17 | 3 | 0 | 236,689 | 542,47 | 237,503 | 1,791 | 247,083 | 1,7650 |
| 17 | 5 | 1 | 236,689 | -658,02 | 237,528 | 2,546 | 247,144 | 1,7806 |

No bit 3, a polaridade 0 teve margem conjunta de 1,722–1,791 ns nas leituras observadas.

No bit 3, a polaridade 1 teve margem conjunta de 2,567–2,591 ns nas leituras observadas.

As sete colunas além da 5 tiveram margens conjuntas de 1,722–2,618 ns. A posição do bit 5 e a assimetria de C são referências físicas. A fixture usa endereços e históricos diferentes entre ciclos, o que limita a atribuição causal de diferenças de margem.

## Alimentação local, reset e pré-carga

As medições de VDD e VSS são dos terminais extraídos do PMOS de reset de SA e do NMOS de tail, respectivamente. A janela ativa vai da subida de 20% no tronco à última descida de 20% nos tails. As durações usam um marcador diagnóstico de 10 mV de queda ou elevação em relação aos pinos públicos. O JSON também registra as janelas até a captura e a recuperação e o instante de cada extremo.

| Ciclo | Menor VDD local (V) | Maior VSS local (mV) | Menor VDD−VSS (V) | Mais colunas simultâneas >10 mV | Maior excursão contínua VDD / VSS (ps) |
|---:|---:|---:|---:|---:|---:|
| 14 | 1,7658 | 14,09 | 1,7645 | 8 | 186,7 / 190,2 |
| 15 | 1,7656 | 11,79 | 1,7643 | 8 | 187,5 / 198,3 |
| 16 | 1,7662 | 13,58 | 1,7650 | 8 | 184,6 / 186,8 |
| 17 | 1,7662 | 13,47 | 1,7650 | 8 | 184,6 / 184,2 |

O menor VDD−VSS na janela de clock ocorreu no bit 5 do ciclo 15, em 206,462 ns, 6,389 ns depois da captura.

| Medida elétrica | v6 física SS | Uniforme virtual SS | Uniforme física SS |
|---|---:|---:|---:|
| Menor VDD local (V) | 1,7660 | 1,7701 | 1,7656 |
| Maior VSS local (mV) | 15,50 | 9,39 | 14,09 |
| Menor VDD−VSS local (V) | 1,7634 | 1,7696 | 1,7643 |

A v6 mede terminais nativos nos cinco senses originais. No virtual, os cinco senses inseridos usam portas locais do modelo híbrido. A leitura nominal de cada ponto é comparável como referência diagnóstica dentro da respectiva topologia.

Pico do tail nos 32 caminhos de 64,12–85,37 µA. Sobreposição tail/reset na avaliação de 48,07–216,18 ps. Sobreposição tail/PRECH após captura de 0,00–0,00 ps. A comparação utiliza 1 µA. Os intervalos amostrados de WL e PRECH estão em `electrical_comparison.json`.

A última recuperação observada de SA/SAB, nós intermediários e BL/BLB ocorreu em 247,144 ns. Os valores mínimos de alimentação e as excursões são observações diretas dos terminais. As resistências efetivas do PEX não foram multiplicadas pelo pico de corrente para inferir a queda.

| Correntes e sobreposição | v6 física nos três StrongARM | Uniforme virtual | Uniforme física |
|---|---:|---:|---:|
| Pico de tail (µA) | 70,36–82,52 | 53,56–79,20 | 64,12–85,37 |
| Tail/reset na subida (ps) | 109,10–185,71 | 65,01–212,25 | 48,07–216,18 |
| Tail/PRECH na descida (ps) | 0,00–0,00 | 0,00–0,00 | 0,00–0,00 |

## Reprodução e alcance

A montagem reproduziu byte a byte o deck, o binding e o mapa. Os testes offline reproduziram também os resultados arquivados do SS virtual. A análise suplementar desta rodada corrigiu a leitura das chaves dos ciclos no registro em memória e foi repetida sobre a mesma onda. A simulação e os critérios do observador permaneceram os mesmos.

Os comandos e os checkpoints requeridos estão em [REPRODUCAO_SS.md](../build/phase3/strongarm_uniform_physical_ss_20261202/REPRODUCAO_SS.md). A execução permaneceu local. TT, FF, a regressão de 18 ciclos e a caracterização elétrica ampla seguem pendentes.
A etapa seguinte recomendada é C250 pós-layout em TT e FF, com o mesmo PEX congelado.
