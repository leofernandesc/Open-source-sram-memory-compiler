# Fechamento nominal de baixo custo da SRAM 4×8

O [fechamento funcional a 50 MHz](FECHAMENTO_FUNCIONAL_50MHZ.md) registra SS c26 conjunto, FF c8 derivado e o envelope operacional. Os resultados históricos abaixo preservam seus escopos.

## Marco concluído

`candidate_480_v7`, 480 × 270 µm, PEX RC distribuído SHA-256
`ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`.
O marco cobre TT/SS/FF a 1,8 V, 27 °C provisórios, CLK de 20 ns, duty 50%, rampa de 50 ps e 10 fF/bit. O CSV tem 963 medidas nesse recorte, com **321 por corner**. São 789 observações aprovadas da fixture original, 63 do histórico SS condicionado, 24 tEN da sonda estendida e 87 da consolidação elétrica. O acervo também preserva 115 observações de históricos/pontos operacionais alternativos e **92 nulos históricos**. Os 87 nulos da fixture original SS continuam nulos.

Em cada corner, a cobertura reúne 8 acessos (4 endereços × 2 polaridades), 64 atrasos CLK↓→DATA50, 64 slews, 48 tEN, 48 tDIS, 8 ciclos de energia de leitura, 4 de escrita, 12 idles, 1 estática e 28 bordas de capacitância efetiva. Energia e potência média de operação têm linhas brutas e incrementais, com ciclo idle pareado e início/fim da janela. A condição da fonte continua visível em cada linha.

A janela estática comum de 255–265 ns mantém os critérios e a margem de 1 ns antes do host. TT/SS/FF medem 80,3265 / 74,6075 / 348,2374 nW no estado desabilitado observado. As capacitâncias são cargas efetivas de borda no estado sondado, com 26 bordas TT reaproveitadas da v3. Preservam-se a v4 `PARTIAL`, a v3 TT `INCONCLUSIVE` e as respectivas sondas e readbacks. A evidência derivada é separada.

## Escrita SS, sondas e ownership

A fixture original SS c26 tentou escrever `00` no endereço 2 e reteve `F0`. Os bits 4–7 chegaram ao flanco interno do latch com D50→CLK50 de 47,36–54,75 ps. O ensaio de margem não determina setup/hold público. Os pontos +1/+2 ns têm outros estímulos e continuam em um domínio separado.

O complemento SS concluiu 546,5 ns em 2.469,99 s com **63/63 PASS**. Manteve as bordas públicas nominais e condicionou o DIN com uma escrita anterior de mesmo valor. Na nova numeração, c12 (origem c26) teve DIN válido **3,79120 ns** antes de WE20, e c17 (origem c29) **3,79129 ns**, como mínimos entre oito bits. O mínimo global entre as oito escritas foi **1,99595 ns** em c14. São margens DIN válido→evento interno WE20, sob a história testada. A validade foi conferida com endereço, WL e modo, ausência de sobreposição, DIN, retenção e readback.

O observador `din_q_legacy_plus_1ns` exige que o latch já esteja válido em CLK↑+1 ns, sem usar o instante efetivo de WE. No complemento, registrou 32 PASS e **32 FAIL** nos ciclos c2/c3/c4/c14, todos os oito bits. O critério aplicado de DIN antes de WE20 passou **64/64**. Os FAIL legados permanecem na evidência diagnóstica e limitam qualquer afirmação de disponibilidade em +1 ns.

Os arcos de tEN/tDIS exercitam CSb, OEb e WEb com o registrador de saída retido e uma sonda oposta de **1 kΩ**, piso de corrente de **50 µA** e testemunha nativa sustentada. Os 24 tEN SS para DATA baixo empregam janela estendida, 2,920–2,991 ns. São tempos sob sonda e estado, com borda e controle registrados. A regressão integrada FF mantém **17/18 em ownership, c8 INCONCLUSIVO**. A liberação e o trecho pré-tomada foram demonstrados no recorte, mas a carga durante a tomada e a sensibilidade à malha mantêm a ressalva. Isto restringe o handoff e arcos irrestritos de tri-state.

## Revisão da especificação e do contrato

| Referência | Disponível | Lacuna ou campanha adiada |
|---|---|---|
| Especificação §§4–6 e 14–17. Interface, init, leitura/escrita, pré-carga | Bancada PEX de 4 endereços, duas polaridades de leitura, retenção e captura em bordas opostas. Startup com escrita e priming. Testemunhas históricas integradas. | A escrita c26 com o histórico original segue falha. Qualificação geral de handoff, dos modos e de partida arbitrária fica fora do ponto. |
| Contrato. tACCESS, tCLK_TO_DATA, slew, tEN/tDIS | Dados de palavra, bit, direção e estado. Sonda e janela estendida identificadas. | Mapear arcos condicionais e critério de impedância antes de Liberty. tACCESS (CLK↑→palavra válida) e CLK↓→DATA50 são referências diferentes. |
| Contrato. tREAD_INTERNAL, tWL_TO_SCLK, tOUT_SETUP, tOUT_HOLD | Referências de sondas, capturas e margens internas nos observadores e evidências integradas. | A base não oferece tabelas uniformes das quatro métricas por corner/bit. Margens observadas não são limites de setup/hold. |
| Contrato e §20. Potência/energia com PEX | Estática por estado, idle com clock, leitura e escrita brutas/incrementais. Sem corrente do host no VDD da macro. | Outros estados estáticos, VDD, temperatura e grades de slew/carga ficam adiados. 27 °C continua provisório. |
| §§7 e 20. SNM | Borboleta DC da folha canônica isolada. Em TT mismatch a 1,8 V/27 °C, hold 200 válidos (mín. 655,439 mV, 0 inválidos, 20 não executados), read 200 válidos (mín. 381,598 mV, 6 inválidos, 14 não executados). O lote tem seeds, tentativas e VTC. Há dois pontos TT da folha (690,561/414,349 mV, temperatura ausente no CSV), e SF mismatch em domínios separados de 1,62 V, hold −40 °C e read 125 °C, N=200 cada. | SNM estatístico da macro com PEX, efeito de carga/topologia e extrapolação para outras profundidades seguem abertos. Os resultados da folha não estimam yield da macro. |
| §§6, 18–21. Limites e entrega | Inventário e recibos físicos já selados da 4×8. Base elétrica com PEX e hashes para revisão dos arcos. | Setup/hold de ADDR, controles e DATA; Fmax/min pulse width; qualificação B, Liberty/OpenSTA final e caracterização requerida de 8×8 e 32×8. Campanhas de grade, Monte Carlo da macro e qualificações das profundidades maiores ficam adiadas. |

Mantêm-se as regras do contrato: PASS de observação é local ao ensaio, e a passagem para Liberty precisa verificar o gate global/funcional e o mapeamento de arco. `P_STATIC` por estado e `C_PIN_EFFECTIVE` por borda não devem virar modelos universais. CSV/JSON usam SI, com extensões identificadas para slew (s) e capacitância (F). As lacunas ficam vazias no CSV e nulas em JSON. As linhas têm chaves de corner, estado, direção, endereço, pino ou bit e condição, além de recibo, onda e cronograma quando disponíveis.

## Uso futuro da base e transferência

[A base versionada](../../characterization/phase3/sram4x8_nominal/base/database.json) é a fonte parametrizável. A restauração do ZIP compacto mantém o caminho `build/liberty4x8_nominal_closed/database.json`. `measurements.csv`, `coverage.csv`, `snm.json` e `SHA256SUMS` são projeções auditáveis. Em consulta, selecione explicitamente `original`, `conditioned_history_nominal_edges`, `extended_probe`, `static_255_265`, `pin_charge_v3_disabled` ou `pin_charge_v4_disabled`. Pontos alternativos usam `advanced_operating_point:…`. Cada suplemento liga a lacuna original sem sobrescrevê-la. A base exige revisão antes de qualquer geração de Liberty.

```bash
python3 -B tools/compact_liberty/query_nominal.py build/liberty4x8_nominal_closed/database.json \
  --condition conditioned_history_nominal_edges --corner ss --metric tACCESS --period-ns 20 --load-ff 10
python3 -B tools/compact_liberty/consolidate_nominal.py --replay-ss --out /tmp/sram4x8-replay
```

O replay usa Python 3.11+ e NumPy. A opção `--replay-ss` recalcula o observador e as integrais diretamente das ondas, em diretório temporário. O ZIP de auditoria traz as dependências Python do replay, inclusive `phase3.contract`. Guarde os ZIPs brutos e sidecars nos diretórios indicados por `--inputs` e `--archives`. [Lotes](LOTES.md).

Para 8×8, 16×8 e 32×8, fixe o binding e os probes por profundidade. Faça piloto curto antes das campanhas completas, use corrente das fontes existentes e monitore aborto mesmo com retorno 0. Dimensione estática e CLK com a cauda de ondas da própria macro. Separe origem de dados, captura de DIN, conteúdo inicial, estado de idle pareado e readback em cada transferência. Agrupe operações com a mesma história em transiente contínuo e priorize lacunas por corner. Reuse os critérios, o supervisor e o formato de recibo. Os tempos e limites de convergência observados da 4×8 precisam ser medidos nas novas profundidades.
