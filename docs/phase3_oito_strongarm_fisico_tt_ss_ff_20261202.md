# Fase 3 — Fechamento funcional C250 pós-layout

**`PHYSICAL_UNIFORM_C250_PASS_TT_SS_FF`**

Macro 4×8 `macro_r05` de 540 × 380 µm com oito StrongARM uniformes, 32 bitcells e 16 buffers no worktree `feature/phase3-infra-leonardo`. O escopo é a fixture C250 de 250 ns em SKY130A, VDD de 1,8 V, 27 °C e carga de 10 fF por DATA. A qualificação elétrica geral permanece `NOT_CHARACTERIZED`.

## Identidade, generalização e preflight

- GDS `05196357a3e19f8f5548a06e2d7e16b5081f6e7a776c839a6e6891af512eb91f`
- LEF `c4361617edb9ae967985d4c16883d6791bd00bc5fdb98f46e19a7adff3d38814`
- PEX `431dc268ed230373408c6b5ebfb950fec9657267b42d46e1bd90f58a6c01e36a`

O binding preservou todos os 31.810 cartões X/R/C após renomeação bijetiva. A auditoria confirmou os 88 transistores dos oito StrongARM, 40 gates de SCLK e 319 arquivos de modelos. Os decks físicos diferem apenas no seletor da seção TT, SS ou FF. A preparação barra comparações entre corners distintos. Os scripts da rodada SS foram preservados.

A reanálise offline de SS reproduziu os 32 caminhos, os resultados funcionais, as margens, a recuperação, SCLK e as medições de alimentação. Os CSVs foram idênticos byte a byte. As diferenças nos JSONs se limitaram aos metadados de proveniência do corner e aos novos registros das amostras e do caminho limitante. SS reutilizou exclusivamente as ondas arquivadas.

TT e SS vêm dos recibos congelados da campanha anterior. A tentativa de FF desta entrega usa o mesmo deck, binding e PEX, em diretório separado. O teto foi de 120 minutos e a janela de detecção de ausência de progresso foi de 20 minutos. Os comandos e as dependências constam de [REPRODUCAO.md](../build/phase3/strongarm_uniform_physical_ff_20261202_tentativa2/REPRODUCAO.md).

## Resultados por corner

| Corner | v6 física | Uniforme virtual | Uniforme física | Escritas | Q/QB | Caminhos | Tempo (min) |
|---|---|---|---|---:|---:|---:|---:|
| TT | PASS | PASS | `PHYSICAL_UNIFORM_C250_PASS_TT` | 6/6 | 48/48 | 32/32 | 55,13 |
| SS | PASS | PASS | `PHYSICAL_UNIFORM_C250_PASS_SS` | 6/6 | 48/48 | 32/32 | 58,35 |
| FF | PASS | PASS | `PHYSICAL_UNIFORM_C250_PASS_FF` | 6/6 | 48/48 | 32/32 | 35,84 |

| Corner | v6 publicada (ns) | v6 em todos os caminhos (ns) | Uniforme virtual (ns) | Uniforme física (ns) |
|---|---:|---:|---:|---:|
| TT | 4,609 | 4,609 | 4,469 | 4,531 |
| SS | 1,827 | 1,827 | 1,612 | 1,722 |
| FF | 6,116 | 6,116 | 6,001 | 6,067 |

As margens usam o mínimo entre estabilidade de D e decisão de SA/SAB antes da captura local. A coluna v6 publicada é a referência histórica dos três StrongARM dos bits 3, 6 e 7. A coluna seguinte usa os 32 caminhos da mesma onda, incluindo os cinco senses nativos. Os dois mínimos da v6 coincidem nos três corners. As versões uniformes medem os 32 caminhos StrongARM. O preflight verificou estímulos, carga, VDD, temperatura e os modelos de cada controle.

O menor resultado entre os corners físicos concluídos foi **SS, ciclo 16, bit 3, D**, com **1,722 ns** de margem conjunta.

O CSV de cada corner concluído registra os 32 caminhos por ciclo e bit. `timing_samples.json` preserva as amostras que delimitam a captura e a estabilidade. Valores interpolados de skew abaixo do passo local são diagnósticos. As ondas nativas dos ensaios concluídos estão nos diretórios da campanha e no checkpoint SS.

O tronco é medido na coordenada histórica de 432,040 × 164,520 µm. A renumeração de nós do PEX foi resolvida no mapa físico. A capacitância explícita de SCLK é 179,437 fF na macro uniforme física, 216,24 fF na uniforme virtual e 151,207 fF na v6.

## TT — Evidência funcional e elétrica

Tentativa única desta campanha com `COMPLETED`, código de saída 0, 15.336 amostras e passo máximo observado de 25,000 ps. O SHA-256 de `waveform.dat` é `000d36e3fe9015f421b9d5a64d6519483fcceefc58e8df3dd8dfeba1052142ea`.

O ngspice usou seu procedimento transiente interno para concluir o ponto de operação após os avisos de stepping na partida. As opções da fixture permaneceram fixas.


| Ciclo | Esperado | D | Q | DATA +11 / +11,5 ns |
|---:|---:|---:|---:|---:|
| 14 | `0xAA` | `0xAA` | `0xAA` | `0xAA` / `0xAA` |
| 15 | `0x0F` | `0x0F` | `0x0F` | `0x0F` / `0x0F` |
| 16 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |
| 17 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |

Barramento C250 com 4/4 leituras de host aberto e 6/6 escritas sem oposição sustentada na janela estável.

| Ciclo | Δ tap80 → tronco (ps) | Δ driver → tronco (ps) | Slew ↑ / ↓ (ps) | Δ v6 (ps) | Δ virtual (ps) | Skew tails (ps) |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 586,6 | 32,3 | 765,2 / 265,7 | 35,7 | -72,9 | 0,524 |
| 15 | 584,1 | 33,0 | 772,3 / 265,1 | 42,7 | -71,1 | 0,550 |
| 16 | 581,0 | 32,5 | 767,7 / 265,9 | 39,3 | -74,2 | 0,544 |
| 17 | 581,2 | 32,6 | 767,2 / 265,9 | 38,6 | -74,7 | 0,543 |

Δ v6 e Δ virtual comparam a subida de 50% no tronco na mesma posição física.

| Bit | Menor margem de D (ns) | Menor margem de SA/SAB (ns) | Menor margem conjunta (ns) |
|---:|---:|---:|---:|
| 0 | 4,607 | 5,067 | 4,607 |
| 1 | 4,582 | 5,058 | 4,582 |
| 2 | 4,607 | 5,043 | 4,607 |
| 3 | 4,531 | 5,033 | 4,531 |
| 4 | 4,626 | 5,053 | 4,626 |
| 5 | 4,593 | 5,026 | 4,593 |
| 6 | 4,619 | 5,012 | 4,619 |
| 7 | 4,572 | 5,016 | 4,572 |

A menor margem foi de **4,531 ns**, no ciclo 16, bit 3, limitada por **D**.

| Ciclo | VDD min (V) | VSS max (mV) | VDD−VSS min (V) | Instante (ns) |
|---:|---:|---:|---:|---:|
| 14 | 1,7487 | 20,14 | 1,7469 | 184,353 |
| 15 | 1,7484 | 18,04 | 1,7466 | 204,350 |
| 16 | 1,7493 | 19,67 | 1,7476 | 224,351 |
| 17 | 1,7493 | 19,69 | 1,7476 | 244,350 |

O menor diferencial de alimentação foi 1,7466 V no ciclo 15, bit 7, 4,283 ns após sua captura.

Polaridade esperada de BLB−BL no primeiro cruzamento do tail em 32/32 caminhos observados pelo marcador de 1 µA.
Picos de tail de 101,51–120,03 µA. Sobreposição tail/reset de 168,21–368,15 ps e tail/PRECH de 0,00–0,00 ps após captura, com o mesmo marcador de 1 µA. A última recuperação medida foi em 244,792 ns.
A alimentação usa o terminal de VDD do PMOS de reset de SA e o VSS local do tail. O JSON de potência registra amplitudes, duração diagnóstica acima de 10 mV e simultaneidade.
Na janela completa de cada leitura, tail/PRECH variou de 0,00–0,00 ps. As fases e amostras estão em `precharge_windows.json`.

## SS — Evidência funcional e elétrica

Reanálise da tentativa arquivada com `COMPLETED`, código de saída 0, 13.891 amostras e passo máximo observado de 25,000 ps. O SHA-256 de `waveform.dat` é `c945e5e72739681aa043cdbf299bd1bbb5f3231f5439b842b0005e37036a7b2b`.

O ngspice usou seu procedimento transiente interno para concluir o ponto de operação após os avisos de stepping na partida. As opções da fixture permaneceram fixas.


| Ciclo | Esperado | D | Q | DATA +11 / +11,5 ns |
|---:|---:|---:|---:|---:|
| 14 | `0xAA` | `0xAA` | `0xAA` | `0xAA` / `0xAA` |
| 15 | `0x0F` | `0x0F` | `0x0F` | `0x0F` / `0x0F` |
| 16 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |
| 17 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |

Barramento C250 com 4/4 leituras de host aberto e 6/6 escritas sem oposição sustentada na janela estável.

| Ciclo | Δ tap80 → tronco (ps) | Δ driver → tronco (ps) | Slew ↑ / ↓ (ps) | Δ v6 (ps) | Δ virtual (ps) | Skew tails (ps) |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 847,9 | 31,3 | 1009,4 / 345,1 | 40,4 | -102,2 | 0,506 |
| 15 | 848,0 | 31,7 | 1017,5 / 344,5 | 52,0 | -98,4 | 0,518 |
| 16 | 842,3 | 31,4 | 1010,3 / 345,2 | 44,2 | -104,6 | 0,510 |
| 17 | 842,3 | 31,5 | 1009,8 / 345,3 | 44,1 | -104,5 | 0,513 |

Δ v6 e Δ virtual comparam a subida de 50% no tronco na mesma posição física.

| Bit | Menor margem de D (ns) | Menor margem de SA/SAB (ns) | Menor margem conjunta (ns) |
|---:|---:|---:|---:|
| 0 | 1,849 | 2,593 | 1,849 |
| 1 | 1,800 | 2,594 | 1,800 |
| 2 | 1,849 | 2,568 | 1,849 |
| 3 | 1,722 | 2,565 | 1,722 |
| 4 | 1,889 | 2,554 | 1,889 |
| 5 | 1,763 | 2,482 | 1,763 |
| 6 | 1,839 | 2,436 | 1,839 |
| 7 | 1,744 | 2,476 | 1,744 |

A menor margem foi de **1,722 ns**, no ciclo 16, bit 3, limitada por **D**.

| Ciclo | VDD min (V) | VSS max (mV) | VDD−VSS min (V) | Instante (ns) |
|---:|---:|---:|---:|---:|
| 14 | 1,7658 | 14,09 | 1,7645 | 186,463 |
| 15 | 1,7656 | 11,79 | 1,7643 | 206,462 |
| 16 | 1,7662 | 13,58 | 1,7650 | 226,464 |
| 17 | 1,7662 | 13,47 | 1,7650 | 246,463 |

O menor diferencial de alimentação foi 1,7643 V no ciclo 15, bit 5, 6,389 ns após sua captura.

Polaridade esperada de BLB−BL no primeiro cruzamento do tail em 32/32 caminhos observados pelo marcador de 1 µA.
Picos de tail de 64,12–85,37 µA. Sobreposição tail/reset de 48,07–216,18 ps e tail/PRECH de 0,00–0,00 ps após captura, com o mesmo marcador de 1 µA. A última recuperação medida foi em 247,144 ns.
A alimentação usa o terminal de VDD do PMOS de reset de SA e o VSS local do tail. O JSON de potência registra amplitudes, duração diagnóstica acima de 10 mV e simultaneidade.
Na janela completa de cada leitura, tail/PRECH variou de 0,00–0,00 ps. As fases e amostras estão em `precharge_windows.json`.

## FF — Evidência funcional e elétrica

Tentativa única desta campanha com `COMPLETED`, código de saída 0, 15.543 amostras e passo máximo observado de 25,000 ps. O SHA-256 de `waveform.dat` é `0903797979fa3d351fc9923baadc862e003bca3e1837e474374e519ec7444908`.

O ngspice usou seu procedimento transiente interno para concluir o ponto de operação após os avisos de stepping na partida. As opções da fixture permaneceram fixas.


| Ciclo | Esperado | D | Q | DATA +11 / +11,5 ns |
|---:|---:|---:|---:|---:|
| 14 | `0xAA` | `0xAA` | `0xAA` | `0xAA` / `0xAA` |
| 15 | `0x0F` | `0x0F` | `0x0F` | `0x0F` / `0x0F` |
| 16 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |
| 17 | `0xF0` | `0xF0` | `0xF0` | `0xF0` / `0xF0` |

Barramento C250 com 4/4 leituras de host aberto e 6/6 escritas sem oposição sustentada na janela estável.

| Ciclo | Δ tap80 → tronco (ps) | Δ driver → tronco (ps) | Slew ↑ / ↓ (ps) | Δ v6 (ps) | Δ virtual (ps) | Skew tails (ps) |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 447,7 | 33,8 | 624,3 / 224,8 | 31,2 | -56,1 | 0,571 |
| 15 | 444,8 | 34,2 | 628,6 / 224,3 | 35,0 | -55,7 | 0,607 |
| 16 | 442,9 | 33,8 | 629,3 / 225,2 | 33,3 | -58,3 | 0,598 |
| 17 | 443,0 | 33,6 | 628,8 / 224,8 | 33,4 | -57,9 | 0,606 |

Δ v6 e Δ virtual comparam a subida de 50% no tronco na mesma posição física.

| Bit | Menor margem de D (ns) | Menor margem de SA/SAB (ns) | Menor margem conjunta (ns) |
|---:|---:|---:|---:|
| 0 | 6,088 | 6,404 | 6,088 |
| 1 | 6,089 | 6,404 | 6,089 |
| 2 | 6,088 | 6,404 | 6,088 |
| 3 | 6,067 | 6,390 | 6,067 |
| 4 | 6,125 | 6,403 | 6,125 |
| 5 | 6,112 | 6,394 | 6,112 |
| 6 | 6,102 | 6,388 | 6,102 |
| 7 | 6,092 | 6,384 | 6,092 |

A menor margem foi de **6,067 ns**, no ciclo 16, bit 3, limitada por **D**.

| Ciclo | VDD min (V) | VSS max (mV) | VDD−VSS min (V) | Instante (ns) |
|---:|---:|---:|---:|---:|
| 14 | 1,7211 | 26,39 | 1,7172 | 183,193 |
| 15 | 1,7202 | 25,82 | 1,7166 | 203,191 |
| 16 | 1,7218 | 25,81 | 1,7183 | 223,194 |
| 17 | 1,7219 | 25,84 | 1,7185 | 243,192 |

O menor diferencial de alimentação foi 1,7166 V no ciclo 15, bit 7, 3,132 ns após sua captura.

Polaridade esperada de BLB−BL no primeiro cruzamento do tail em 32/32 caminhos observados pelo marcador de 1 µA.
Picos de tail de 140,11–155,76 µA. Sobreposição tail/reset de 505,45–538,78 ps e tail/PRECH de 10,78–16,48 ps após captura, com o mesmo marcador de 1 µA. A última recuperação medida foi em 243,482 ns.
A alimentação usa o terminal de VDD do PMOS de reset de SA e o VSS local do tail. O JSON de potência registra amplitudes, duração diagnóstica acima de 10 mV e simultaneidade.
Nas 32 janelas registradas de tail/PRECH, a WL selecionada ficou em -0,367–-0,308 mV. Os limites e os níveis de PRECH estão no JSON elétrico.
Na janela completa de cada leitura, tail/PRECH variou de 10,78–16,48 ps. As fases e amostras estão em `precharge_windows.json`.

### Caminhos historicamente problemáticos em FF

| Ciclo | Bit | Esperado | D/Q/DATA | Margem (ns) | Recuperação (ns) |
|---:|---:|---:|---:|---:|---:|
| 15 | 6 | 0 | 0/0/0 | 6,112 | 203,477 |
| 15 | 7 | 0 | 0/0/0 | 6,092 | 203,477 |
| 16 | 3 | 0 | 0/0/0 | 6,067 | 223,480 |
| 17 | 3 | 0 | 0/0/0 | 6,073 | 243,457 |

No FF virtual, o contraste anterior mediu 39–57 ps de sobreposição tail/PRECH. No FF físico, a faixa após a captura foi de 10,78–16,48 ps pelo mesmo marcador de 1 µA.
As escritas, a retenção, as leituras e a recuperação cumpriram os critérios da fixture com essas formas de onda.
As amostras de sobreposição pós-captura cobriram 3,039–3,062 ns relativos à captura local. As formas de onda e os instantes nativos delimitam essa medida.

## Alcance e próximo ensaio

A evidência se limita à tensão, temperatura, sequência temporal e carga da fixture. Os diagnósticos de barramento da C250 cobrem os trechos observados nas leituras e nas escritas estáveis. TE_B, Hi-Z e handoff em todos os ciclos exigem a regressão integrada.

A próxima etapa recomendada é a regressão integrada pós-layout de 18 ciclos com o mesmo PEX congelado. Ela inclui nove leituras, seis escritas, idle, transições, Hi-Z, handoff, recuperação e retenção.

## Preservação da tentativa anterior

A primeira tentativa FF registrou avanço até 222,562 ns antes do desligamento do host. Sua evidência e o relatório parcial foram preservados. A tentativa autorizada em seguida começou em 0 ns com as mesmas entradas. As análises da nova saída foram refeitas e comparadas byte a byte.
