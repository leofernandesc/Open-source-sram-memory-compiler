# Fase 3 — SRAM 4×8 física com oito StrongARM

**Veredito `PHYSICAL_UNIFORM_READY_FOR_ELECTRICAL_VALIDATION`**

A macro experimental de oito StrongARM foi integrada no contorno da v6. O
GDS reimportado passou no DRC e no LVS. A extração RC foi feita sobre esse
GDS e o PEX passou no LVS com suas redes resistivas contraídas. A
qualificação elétrica permanece `NOT_CHARACTERIZED`.

## Origem e preflight

O ECO foi implementado no worktree `feature/phase3-infra-leonardo`, no HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33`. O checkpoint de referência é a macro física v6 de três StrongARM. Seu GDS tem SHA-256 `315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37`, seu LEF tem SHA-256 `39f09e853f89e7693523588c5c2d28fb217c8c9710fd18cd09b2bd813be0d5c7` e seu PEX tem SHA-256 `a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f`.

O preflight conferiu os manifestos da v6 e da célula isolada, os recibos DRC/LVS, a identidade entre os arquivos MAG do núcleo usado nos dois checkpoints e os recibos C250 virtuais. A célula `strongarm_tt_v0` mede 28,770 × 18,195 µm, contém 11 MOS e usa a ordem de pinos `BL BLB SCLK VDD VSS SA SAB`. A entrada BL aciona o ramo que descarrega SAB. A saída SA alimenta o buffer não inversor do caminho DOUT. SAB termina no buffer complementar da mesma implementação. Os bulks dos NMOS ligam-se a VSS e os dos PMOS a VDD.

O valor de L de todos os dispositivos é 0,15 µm. Os W são 0,65 µm para os dois NMOS de entrada, 0,98 µm para o tail e os dois NMOS regenerativos, 1,89 µm para os dois PMOS regenerativos e 0,84 µm para os quatro PMOS de reset. Os arquivos `preflight.json` e `scope.json` registram o vínculo das fontes e a comparação com a v6.

## Implementação física

Foram substituídos os senses dos bits 0, 1, 2, 4 e 5. Cada substituição acrescentou um núcleo StrongARM, dois buffers e dois taps. O esquema de referência difere da v6 por cinco instâncias removidas e quinze acrescentadas. A contagem de MOS antes de reduções do Netgen subiu de 1.785 para 1.845. Os três núcleos, buffers e taps dos bits 3, 6 e 7 permaneceram nas coordenadas da v6. A matriz de 32 bitcells, o decoder, os quatro drivers de WL, os oito periféricos de pré-carga e os oito write drivers mantiveram as instâncias e as posições.

O GDS integrado conserva todas as estruturas da v6 exceto `leaf_fabric`. O ECO reaproveita as trilhas superiores de SCLK, BL/BLB, VDD e VSS. Dentro do fabric, os novos ramos usam a mesma estratégia de conexão da v6 e saídas DOUT nos pontos de acesso existentes. A rota do bit 5 foi escalonada em 27,000 µm no eixo Y para resolver a interferência física entre os bits 4, 5 e 6. O encaixe final preserva o contorno de 540 × 380 µm e o acesso dos 16 pinos públicos.

Os primeiros layouts de fabric evidenciaram conflitos locais entre SCLK, alimentação, BLB4 e o acesso a DOUT5. O candidato final mudou as trilhas e coordenadas dessas derivações e ampliou a área do contato de DOUT5 em metal3. As quatro primeiras versões e os logs correspondentes ficaram arquivados como candidatos intermediários. O GDS reimportado da versão final passou no DRC com zero violações e no LVS com correspondência única.

As coordenadas abaixo correspondem ao canto inferior esquerdo do núcleo no GDS da macro. Todos os núcleos têm orientação R0.

| Bit | Origem do núcleo (µm) | Integração |
|---:|:---|:---|
| 0 | 135,000 × 73,750 | Nova |
| 1 | 165,000 × 73,750 | Nova |
| 2 | 195,000 × 73,750 | Nova |
| 3 | 225,000 × 73,750 | v6 preservada |
| 4 | 255,000 × 73,750 | Nova |
| 5 | 278,500 × 46,750 | Nova, escalonada |
| 6 | 307,600 × 73,750 | v6 preservada |
| 7 | 337,600 × 73,750 | v6 preservada |


## Verificação e vínculos

| Gate | Resultado | Evidência |
|---|---|---|
| Preflight | Aprovado | `fabric_r05/preflight.json`, `replay_source/preflight.json`, manifestos históricos |
| Hierarquia e rotas preservadas | 8 StrongARM, 32 bitcells, 16 buffers | `scope.json`, `fabric_r05/placements.json` |
| Fabric após roteamento | DRC zero e LVS único | `fabric_r05/magic.log`, `fabric_r05/lvs_verified.log` |
| Macro após reimportar o GDS | DRC zero e LVS único | `macro_r05/magic.log`, `macro_r05/lvs_verified.log` |
| LEF | 540 × 380 µm e 16 pinos originais cobertos pelo metal do GDS | `macro_r05/lef_delta.json`, `macro_r05/results.json` |
| PEX distribuído | 1.845 MOS, 16.900 R, 13.065 C, LVS DC único | `pex_verified/manifest.json`, `pex_verified/dc_lvs.log` |
| Conservação de capacitâncias | 5.494 pares comparados, zero divergências | `pex_conserved/capacitance_audit.csv`, `pex_conserved/manifest.json` |

Os hashes congelados são relativos a
`build/phase3/strongarm_uniform_physical_20261202/`.

| Artefato | Caminho | SHA-256 |
|---|---|---|
| GDS | `macro_r05/sram_4x8.gds` | `05196357a3e19f8f5548a06e2d7e16b5081f6e7a776c839a6e6891af512eb91f` |
| LEF | `macro_r05/sram_4x8.lef` | `c4361617edb9ae967985d4c16883d6791bd00bc5fdb98f46e19a7adff3d38814` |
| Netlist de referência | `macro_r05/macro_reference.spice` | `fa011c33c5842ba850a10476d949d752bdcabeec033014b8331144e254097318` |
| PEX | `pex_verified/extracted_rc.spice` | `431dc268ed230373408c6b5ebfb950fec9657267b42d46e1bd90f58a6c01e36a` |

O LEF reaproveitou as obstruções e os acessos da v6 após comprovar a
cobertura dos pinos e dos metais adicionais. Os hashes do GDS, LEF e
esquema constam do mesmo recibo que aponta para o PEX. A extração usou
Magic 8.3.703 e o PDK SKY130A. A comparação Netgen 1.5.293 verificou
as conexões e os parâmetros dos dispositivos. O total de 1.845 MOS é
medido antes das reduções por equivalência do Netgen.

A etapa de conservação manteve os resistores e recuperou 92 valores de
capacitância inferiores a um attofarad a partir dos registros originais
da extração. Esses valores somam 0,04869 fF. A normalização ordenou os
pinos do cabeçalho dos dois netlists exportados e conservou os cartões
do circuito. O pacote inclui o export bruto, os recibos dessa
normalização, o CSV de conservação e o LVS DC do PEX.

## Auditoria RC em relação à v6

| Medida | v6 física | Uniforme física |
|---|---:|---:|
| MOS | 1.785 | 1.845 |
| Resistores | 16.442 | 16.900 |
| Capacitores | 12.612 | 13.065 |
| SCLK explícita incidente (fF) | 151,207 | 179,437 |
| Acoplamento SCLK–PRECH (fF) | 7,543 | 7,651 |
| Capacitâncias nos nós de SCLK compartilhados por mais de um caminho (fF) | 138,321 | 165,935 |

A capacitância explícita de SCLK aumentou 28,230 fF, ou 18,67%. O
contabilizado no ECO virtual foi 216,24 fF. A nova geometria deu
179,437 fF após incluir o roteamento real e reextrair a macro inteira.
Esses totais contabilizam os capacitores do PEX que cruzam a fronteira
da rede resistiva e excluem as capacitâncias intrínsecas dos MOS.
A variação de SCLK–PRECH foi de 0,108 fF.

Para comparar o caminho resistivo nas duas revisões, foi usado o
mesmo terminal do acionador nativo `macro_core.sense_drive.X.t7`, na
coordenada extraída de 322,325 × 71,280 µm. R na tabela é a soma mínima
dos resistores desde esse terminal até o gate do tail. C do ramo soma
os capacitores incidentes nos nós dos caminhos mínimos aos gates
associados à coluna, excluindo os nós compartilhados com outras colunas.
Os valores são diagnósticos de topologia e carga. Os intervalos por
gate de reset, os trechos compartilhados e os nós fora dos caminhos
constam de `pex_verified/parasites.json`.

| Bit | R SCLK v6 → nova (Ω) | C SCLK do ramo v6 → nova (fF) | BL v6 → nova (fF) | BLB v6 → nova (fF) |
|---:|---:|---:|---:|---:|
| 0 | 860,048 → 862,515 | 1,423 → 1,673 | 55,782 → 52,280 | 56,377 → 55,281 |
| 1 | 860,048 → 862,379 | 1,423 → 1,632 | 56,186 → 52,759 | 56,134 → 55,282 |
| 2 | 860,048 → 862,379 | 1,423 → 1,632 | 57,518 → 54,088 | 58,208 → 57,172 |
| 3 | 864,903 → 864,903 | 1,786 → 1,632 | 55,700 → 55,703 | 59,137 → 59,149 |
| 4 | 862,571 → 864,903 | 1,423 → 1,632 | 61,850 → 58,366 | 62,997 → 61,659 |
| 5 | 862,571 → 865,192 | 1,423 → 1,658 | 64,250 → 60,550 | 65,508 → 63,025 |
| 6 | 864,903 → 864,903 | 1,786 → 1,632 | 62,888 → 62,888 | 65,784 → 65,784 |
| 7 | 865,033 → 865,033 | 2,135 → 1,951 | 65,059 → 65,059 | 64,856 → 64,856 |

A maior diferença absoluta entre BL e BLB na versão uniforme foi
3,45 fF no bit 3. O bit 5 escalonado tem o maior caminho mínimo até o
tail, com 865,192 Ω. Os oito caminhos ficaram entre 862,379 e
865,192 Ω. Esses valores não determinam diretamente a diferença de
atraso entre as colunas.

A alimentação foi avaliada com uma matriz de condutâncias da malha
extraída, referenciada aos pinos de VDD e VSS. Cada coluna da matriz
representa a aplicação de uma corrente unitária de cálculo em um
terminal local. A diagonal fornece a resistência efetiva ao pino. Os
termos fora da diagonal medem o compartilhamento da malha entre
terminais de senses distintos.

| Medida resistiva (Ω) | v6 física | Uniforme física |
|---|---:|---:|
| VDD ao PMOS local de referência | 167,80–391,03 | 388,28–392,74 |
| VSS ao terminal local de retorno | 20,99–23,96 | 20,19–24,33 |
| VDD transferência entre colunas | 15,29–17,67 | 15,16–17,67 |
| VSS transferência entre colunas | 11,98–14,46 | 12,28–14,70 |

A troca dos senses eleva o valor local de VDD nos cinco bits que
usavam sete MOS. A comparação envolve terminais de dispositivos
distintos na v6 e no núcleo novo. A matriz quantifica apenas a rede
resistiva extraída e serve para orientar a medição elétrica.

## Validação elétrica pendente

O C250 virtual anterior registrou margens mínimas de 4,469 ns em TT, 1,612 ns em SS e 6,001 ns em FF. Ainda precisam ser medidos no novo PEX o atraso e a inclinação de SCLK, a regeneração dos oito sentidos, a recuperação e os intervalos de simultaneidade de tail/reset. Na variante virtual FF, a sobreposição tail/PRECH de 39–57 ps ocorreu aproximadamente 3 ns após a captura, com WL desativada. A verificação física desta rodada tem alcance estrutural e nenhuma simulação transiente foi executada.

O próximo ensaio é o C250 pós-layout em SS, a partir do PEX congelado. SS apresentou a menor margem virtual. Depois vêm C250 em TT e FF e a regressão integrada de 18 ciclos. A rodada preservou o checkpoint histórico da v6 e manteve o worktree de Danilo montado somente para leitura.

## Reprodução

Os comandos para reconstruir a geometria, reexecutar DRC/LVS, selar o
PEX e verificar o ZIP estão em
[`REPRODUCAO.md`](../build/phase3/strongarm_uniform_physical_20261202/REPRODUCAO.md).
A preparação do Tcl, do mapa de posições e dos dois esquemas SPICE
foi reproduzida byte a byte. A auditoria de conservação reproduziu o
hash do PEX histórico v6 a partir de seu export bruto. Os scripts e
os recibos novos estão no pacote da rodada. O registro de Git compara
branch, HEAD e estado do worktree de Danilo antes e depois.

