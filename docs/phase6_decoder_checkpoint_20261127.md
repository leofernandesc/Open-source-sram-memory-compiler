# P6/D1 — candidato lógico de decoder hierárquico

**Data:** 27/11/2026. **Estado:** provas lógica e transistor-level isolada v3 concluídas; implementação física e caracterização da SRAM pendentes.

O candidato em `rtl/row_decoder_hier.v` divide o endereço capturado em dois bits baixos e um ou três bits altos. A seleção baixa reutiliza a vista lógica 2→4 da célula escolhida para 4×8. A seleção alta escolhe um de dois grupos na 8×8 ou um de oito grupos na 32×8. A saída de cada linha é a conjunção das duas seleções. `EVAL_EN=0` força todas as saídas inativas, inclusive durante pré-carga.

O teste `tests/row_decoder_hier_tb.v` percorreu os 32 endereços, incluindo todos os oito da 8×8, com avaliação desligada e ligada. Resultado: `PASS: exhaustive logical 8x8 and 32x8 row selection`, usando `iverilog -g2012` e `vvp` no container SRAM EDA. A prova cobre somente a vista lógica; o modelo comportamental da memória 8×8/32×8 já tinha PASS digital independente.

## Candidato elétrico isolado

`tools/phase6_decoder_electrical.py` gera variantes transistor-level com a célula 2→4 de 33 MOS copiada por hash, predecoder CMOS de endereço alto e portas finais CMOS. O banco baixo é avaliado com PCLK; a seleção alta também é mascarada por PCLK para desligar durante a pré-carga. O ensaio usa 1,8 V, 27 °C, carga exploratória de 10 fF por saída e 8 ns por endereço. O auditor `tools/phase6_decoder_check.py` confere os hashes de entrada, conclusão do ngspice 44.2, onda completa, todos os endereços, pré-carga com linhas baixas, seleção única na amostra de 7 ns e **ausência de duas linhas simultaneamente acima de 0,9 V em qualquer amostra nativa**. Também confere todos os pontos dos platôs de pré-carga (1,5–3,8 ns) e avaliação (5,5–7,8 ns). A onda cobre a desativação da última linha e permite medir as travessias de 50% de PCLK e DEC.

O netlist v3 soma 95 MOS na variante de 8 linhas e 311 MOS na de 32 linhas, incluindo os 33 da célula 2→4. Cada saída baixa alimenta duas portas na 8×8 e oito na 32×8; não há buffer adicional no candidato. Esses números são contagens de circuito, não área de layout.
O SHA-256 da célula 2→4 copiada é `f6dbaf76aadc7910bc23c5e73c6f2fdc686b7ddb7b6557ecbda1603f42770cd4`, igual ao registro `row_decoder.files.spice` do `release/phase1_keeper/manifest.json`. As novas portas foram geradas apenas no diretório experimental.

**Falha que motivou v3:** a primeira versão da seleção alta não era desligada por PCLK. Uma checagem de todas as amostras da onda v2 encontrou DEC3 e DEC7 acima de 0,9 V simultaneamente na 8×8 SS, começando em 32,220693 ns durante a troca do bit alto. Os PASS anteriores cobriam apenas os platôs e não excluíam essa falha. O novo gate do auditor reprova a v2; a v3 desliga todas as seleções altas na pré-carga e passou a checagem de sobreposição nos seis ensaios. As ondas v1/v2 permanecem como diagnóstico histórico, sem aceitação.

| Linhas | Corner | Endereços aprovados | Amostras nativas | Menor linha selecionada | Maior linha não selecionada |
|---|---|---:|---:|---:|---:|
| 8 | TT | 8/8 | 3.168 | 1,800 V | <0,000001 V |
| 8 | SS | 8/8 | 3.159 | 1,800 V | <0,000001 V |
| 8 | FF | 8/8 | 3.198 | 1,800 V | <0,000003 V |
| 32 | TT | 32/32 | 12.859 | 1,800 V | <0,000001 V |
| 32 | SS | 32/32 | 12.772 | 1,800 V | <0,000001 V |
| 32 | FF | 32/32 | 12.832 | 1,800 V | <0,000003 V |

Os atrasos isolados de PCLK a DEC, em travessia de 50%, são apenas pilotos do decoder sem RC extraído:

| Linhas | Corner | Subida mín.–máx. | Descida mín.–máx. |
|---|---|---:|---:|
| 8 | TT | 0,187–0,193 ns | 0,199–0,200 ns |
| 8 | SS | 0,257–0,265 ns | 0,282–0,287 ns |
| 8 | FF | 0,143–0,148 ns | 0,149–0,150 ns |
| 32 | TT | 0,247–0,254 ns | 0,252–0,256 ns |
| 32 | SS | 0,344–0,353 ns | 0,351–0,373 ns |
| 32 | FF | 0,187–0,192 ns | 0,187–0,189 ns |

Cada execução v3 tem `manifest.json`, `ngspice.log`, `waveform.dat` e `audit.json` em `build/phase6_decoder_20261127_v3/{8x8,32x8}/{TT,SS,FF}/`. Os artefatos são locais e reproduzíveis; o diretório está ignorado pelo Git. O auditor rejeitou três controles negativos: linha selecionada suprimida, netlist alterado após o manifesto e a sobreposição real da v2. `py_compile` e `git diff --check` passaram.

Esta prova demonstra apenas a função do circuito proposto no perfil e janelas declarados. Não cobre atraso máximo, slew, glitches fora dos platôs, cargas reais de wordline, dispositivo capturador de endereço, corners de temperatura/tensão, parasitas, DRC/LVS, macro inteira ou comportamento de acesso da SRAM. O uso do predecoder CMOS junto da célula dinâmica ainda requer revisão arquitetural.

## Decisão física ainda necessária

- Projetar os predecoders altos e as portas de combinação em transistor/layout, com isolamento da avaliação durante pré-carga e sem glitches nas wordlines.
- Na 32×8, cada saída do 2→4 passa a alimentar oito portas de combinação; medir carga, slew e atraso no pior corner antes de escolher buffers e tamanhos.
- Reconciliar o novo decoder com endereço capturado, PCLK, controle de acesso, drivers de wordline e matriz de 8 ou 32 linhas. A fonte física v6 atual tem somente quatro linhas.
- Produzir variantes isoladas para 8×8 e 32×8; exigir DRC=0, LVS único, PEX própria, função/ownership TT/SS/FF, caracterização de timing/potência/SNM e Liberty por dimensão.

O plano e a especificação pedem confirmação dos orientadores para a estratégia dos decoders maiores. Até essa decisão e as provas físicas, P6/D1 continua **aberto**; `electrical_qualification=NOT_CHARACTERIZED` e `signoff_achieved=false`.

## Montagem estrutural da matriz

`tools/phase6_harness.py` montou um harness de portas de fase para cada dimensão, reutilizando as cinco folhas selecionadas e seus hashes congelados, a célula 2→4 com keeper e o decoder v3. Os arquivos `core.spice`, `graph.json`, `topology.json` e `manifest.json` estão em `build/phase6_harness_20261127/{8x8,32x8}/`.

| Dimensão | Bitcells | Qualificadores e drivers de linha | Pré-carga, escrita e sense | Resultado |
|---|---:|---:|---:|---|
| 8×8 | 64 | 8 de cada | 8 de cada | `STRUCTURAL_PASS` |
| 32×8 | 256 | 32 de cada | 8 de cada | `STRUCTURAL_PASS` |

O auditor conferiu todos os pares linha/coluna, ligação DEC→qualificador→driver→WL, pares BL/BLB e hashes dos arquivos emitidos. Duas mutações de controle, trocando a bitline da última célula de cada dimensão, foram rejeitadas. `py_compile` e `git diff --check` passaram.

Esse harness conserva a fronteira antiga de sinais de fase e a folha de sense selecionada na Fase 1/2. Ainda não inclui o controle público, a ECO v6 de StrongARM, a topologia física de 8/32 linhas, GDS/LEF, DRC/LVS, PEX ou validação funcional integrada. O `STRUCTURAL_PASS` não promove a qualificação elétrica.

Um fixture de escrita/leitura por todas as linhas foi preparado para TT nas duas dimensões em `build/phase6_functional_20261127/{8x8,32x8}/TT/`. Ele cobre 8/32 escritas, duas leituras de cada linha e dois ciclos idle, com fontes ideais de fase e FFs HD de observação. O harness **8×8 TT concluiu `PASS_PHASE_FIXTURE`, 128/128 bits de leitura**, waveform SHA-256 `730e3daeb6276ac9f9ddd9fd54daf8c4215ffaf197e8a6b0ce834d1e72e5ca22` e log SHA-256 `ce40e041511f79237b85cd0e95bcc753a241487f80f811be9cee2c54ee937b3c`. O 32×8 TT **parou em 214 ns de 1970 ns**, sem onda nem auditoria, e não havia ngspice ativo na verificação posterior; seu resultado é `INCONCLUSIVE`. O auditor exigiria 512/512 bits corretos. Mesmo um PASS nesse fixture não substituiria função/ownership da macro pública em PEX.
Dois controles negativos do auditor funcional foram rejeitados: uma amostra de leitura alterada produziu `FAIL_PHASE_FIXTURE` com um bit incorreto; uma modificação no netlist após o manifesto gerou erro de hash. A onda original e o manifesto permaneceram intactos.
