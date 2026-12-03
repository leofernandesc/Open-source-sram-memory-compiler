# Compactação física de nível 1 da SRAM 4×8

O menor candidato que fechou foi **480 × 270 µm**, com **129.600 µm²** e redução de **36,8%** frente à `macro_r05`. O fallback de **500 × 290 µm** mede **145.000 µm²**, redução de **29,3%**. Os dois contornos tiveram zero violações no Magic com `drc(full)`, correspondência única no Netgen e **1.845 MOS**. A comparação dos modelos e dos valores de W/L extraídos confirmou o mesmo inventário de dispositivos do baseline.

| Geometria | Área (µm²) | DRC | LVS | Vistas |
|---|---:|---:|---|---|
| `macro_r05` | 205.200 | 0 | Único | [Recibo histórico](../build/phase3/strongarm_uniform_physical_20261202/macro_r05/results.json) |
| 500 × 290 µm | 145.000 | 0 | Único | [Recibo](../build/phase3/strongarm_area_l1_20261203/candidate_500_precharge/results.json) · [GDS](../build/phase3/strongarm_area_l1_20261203/candidate_500_precharge/sram_4x8.gds) · [LEF](../build/phase3/strongarm_area_l1_20261203/candidate_500_precharge/sram_4x8.lef) |
| **480 × 270 µm** | **129.600** | **0** | **Único** | [Recibo](../build/phase3/strongarm_area_l1_20261203/candidate_480_v7/results.json) · [GDS](../build/phase3/strongarm_area_l1_20261203/candidate_480_v7/sram_4x8.gds) · [LEF](../build/phase3/strongarm_area_l1_20261203/candidate_480_v7/sram_4x8.lef) |

![Comparação das posições medidas na macro_r05 e no contorno de 480 × 270 µm](../build/phase3/strongarm_area_l1_20261203/images_480/floorplan.png)

## Implementação

- A instância do fabric tem um deslocamento de **(+80, +80) µm** no GDS integrado, além da transformação aplicada à geometria da célula. Com essa correção, a borda superior da matriz na `macro_r05` fica em **Y=271 µm**. No candidato de 480 × 270 µm a matriz se desloca **3 µm ao sul** como bloco, preservando as 32 bitcells 6T, os pitches de **17,25 × 14 µm** e o contorno de **138 × 56 µm**. A pré-carga sobe **3,5 µm** nos dois candidatos. Em 480 × 270 µm, os drivers WL 1, 2 e 3 descem **5,5 µm**, **12 µm** e **19 µm**, com reconstrução dos acessos a ROW e WL e ajuste da convergência de BL/BLB. [Posições medidas](../build/phase3/strongarm_area_l1_20261203/images_480/placement.json)
- A fileira única a pitch de 30 µm foi testada. Uma tentativa fechou DRC no fabric e encontrou conflitos de espaçamento e conectividade no GDS integrado, com interferência nas rotas de PRECH e no acesso da faixa leste. Os candidatos selecionados usam o escalonamento localizado da `macro_r05`, com o sense 5 **27 µm abaixo** da fileira principal. Foram preservados os oito núcleos StrongARM, os 16 buffers e os 16 taps locais. O deslocamento dos drivers de escrita foi ensaiado e apresentou conflitos com acessos DIN no GDS integrado. Suas posições e as dos 164 componentes digitais ativos foram mantidas. O trabalho digital concentrou-se nas rotas ROW para o fabric, preservando os 80 estágios da cadeia de fase e o acionador de SCLK nas posições originais. [DRC integrado da tentativa em fileira única](../build/phase3/strongarm_area_l1_20261203/candidate_500_aligned_v2/magic.log) · [Invariantes físicas](../build/phase3/strongarm_area_l1_20261203/scope.json)
- As barras superiores de VDD/VSS foram reconstruídas em alturas menores e religadas à malha. As barras e vias da periferia foram terminadas no novo perímetro com fileiras completas de trilhos. Em 480 × 270 µm, o limite leste conserva a coluna VDD a **X=471,5 µm** que alimenta o complemento de DATA[7]. A distribuição de fill e taps foi ajustada ao perímetro, com **6.084 instâncias** restantes frente a **12.674** na `macro_r05`. O LEF mantém as 14 geometrias dos sinais públicos em met2, nomes e direções dos 16 pinos, com os acessos VDD/VSS em met5 atualizados. O OpenROAD leu os dois LEFs. [Malha e cortes](../build/phase3/strongarm_area_l1_20261203/candidate_480_v7/merge.json) · [Leitura do LEF](../build/phase3/strongarm_area_l1_20261203/candidate_480_v7/lef_openroad.log)

## Extração e comparação

O PEX distribuído do GDS de 480 × 270 µm tem **1.845 MOS, 13.329 resistores e 12.314 capacitores**. O LVS DC após a contração resistiva teve correspondência única. A exportação RC foi comparada à exportação somente C em **5.489 pares**. O recibo registra zero divergências após a restituição auditada de 92 contribuições subattofarad (**0,0487 fF** no total). Os lançamentos de extração dos candidatos de 500 × 290 µm foram encerrados após a seleção do menor contorno. O PEX entregue é o do candidato selecionado. [Manifesto](../build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/manifest.json) · [LVS DC](../build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/dc_lvs.log) · [Netlist RC](../build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/extracted_rc.spice)

| Métrica | `macro_r05` | 480 × 270 µm |
|---|---:|---:|
| Capacitância incidente de SCLK | 179,43661 fF | 179,43320 fF |
| Pior diferença absoluta BL/BLB, coluna 3 | 3,44634 fF | 3,28321 fF |
| Diferença absoluta BL/BLB, coluna 7 | 0,20268 fF | 0,84352 fF |
| VDD, resistência efetiva aos oito senses | 388,28–392,74 Ω | 382,28–386,74 Ω |
| VSS, resistência efetiva aos oito senses | 20,19–24,33 Ω | 16,94–21,24 Ω |

A diferença absoluta de capacitância diminuiu nas colunas 0 a 6. SCLK considera a soma explícita das capacitâncias para outros nets. As resistências efetivas foram calculadas da mesma coordenada de acesso público de cada rail até o terminal local de cada sense, com a rede R extraída. Os valores por coluna e os menores caminhos resistivos também estão no recibo de comparação. As sondas de dois nós de armazenamento foram ajustadas à translação de 3 µm da matriz e confirmadas pela conectividade do PEX. [Comparação por coluna](../build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/comparison.json)

Os resultados se restringem a DRC, LVS, PEX e medidas da rede extraída. **Qualificação elétrica `NOT_CHARACTERIZED`**, sem transientes SPICE, redimensionamento de dispositivos ou alterações de temporização nesta rodada. A baseline `macro_r05` manteve os SHA-256 e o checkout de Danilo foi usado em modo somente leitura.

[Layout completo de 480 × 270 µm](../build/phase3/strongarm_area_l1_20261203/images_480/macro.png) · [Detalhe dos StrongARM](../build/phase3/strongarm_area_l1_20261203/images_480/strongarm.png) · [Layout do fallback](../build/phase3/strongarm_area_l1_20261203/images_500_precharge/macro.png) · [Recibos das tentativas](../build/phase3/strongarm_area_l1_20261203/attempts.json) · [Reprodução](../build/phase3/strongarm_area_l1_20261203/REPRODUCAO.md)
