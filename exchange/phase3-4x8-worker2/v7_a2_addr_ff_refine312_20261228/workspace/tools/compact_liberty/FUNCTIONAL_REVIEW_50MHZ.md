# SRAM 4×8 candidate_480_v7 — revisão funcional a 50 MHz

> Relatório histórico. A confirmação conjunta de SS c26 passou. Veja o [fechamento funcional](../../docs/transferencia_sram_4x8/FECHAMENTO_FUNCIONAL_50MHZ.md).

Escopo do ensaio: PEX distribuído congelado `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`,
1,8 V, 27 °C, período de 20 ns, duty de 50%, rampa de 50 ps e carga de 10 fF/bit.
Os recibos históricos e a publicação existente permanecem íntegros.

## FF c8 — PASS derivado no handoff exercitado

Os quatro perfis, a onda FF integrada original e quatro handoffs históricos
aprovados (TT e SS c8/c10) passam pelo critério revisado. Nos quatro perfis o
readback c9 de `0x55`, a retenção Q/QB e a captura local passaram. O release
sob sonda teve pelo menos 1,031 ns de antecedência à chave forte. O intervalo
de isolamento contou pelo menos 21 amostras nativas e cerca de 99,5 ps. Durante
o acionamento forte, o menor TE_B de qualquer bit foi **1,624 V**. DATA e
correntes já estavam nos estados válidos e quiescentes ao menos **1,412 ns**
antes de CLK↑50 e assim permaneceram até o desligamento do host.

| Perfil | Ownership bruto | Readback | Avaliação derivada |
|---|---|---|---|
| Original abreviado | INCONCLUSIVO | PASS | PASS |
| 8 fs | PASS | PASS | PASS |
| 4 fs | PASS | PASS | PASS |
| 4 fs deslocado | INCONCLUSIVO | PASS | PASS |

No bit 6, o pico de **0,244 mV** acima da fonte desapareceu nas malhas refinadas.
Sua corrente host reversa bate com a queda na chave de 1 Ω. O caso deslocado
alterou a classificação de polaridade de uma amostra no bit 0. Esses sinais
instantâneos misturam deslocamento de carga e condução terminal. As cargas
integradas arquivadas dos bits 3, 5 e 6 variam **até 0,22% entre as três
malhas refinadas**. A malha original tem resolução inferior e serve para
comparar o efeito numérico e a função.

Critério versionado em `review_ownership.py`:

- Exigir condução anterior, release sob sonda e intervalo nativo isolado com
  pelo menos três amostras e 50 ps. Conferir rails, gate e correntes no
  intervalo. Exigir host fraco desligado durante a tomada.
- Separar gate desligado (TE_B ≥ 80% de VDD), habilitado (≤ 20%) e região
  intermediária. Com gate desligado, aceitar resposta de carga de excursão
  completa se DATA entrar na banda correta e os terminais ficarem abaixo de
  50 µA até o fim da janela, com recuperação antes de CLK↑50. Confirmar
  captura, integridade da escrita, retenção e readback.
- Medir a oposição somente quando houver possibilidade de duas fontes
  dirigirem o pad. Usar duração contínua, carga integrada e a estimativa
  conservadora VDD·Q, separando-a de energia dissipada no silício. Com ambos
  os drivers habilitados, oposição sustentada ≥ 50 ps e carga ≥ 2,5 fC
  caracterizam falha funcional no teste (4,5 fJ de referência a 1,8 V).
  Esses valores derivam do piso histórico de 50 µA e de uma rampa de 50 ps.
  Sobreposição ambígua fica inconclusiva. Uma reversão com gate claramente
  desligado tem carga de possível contenção zero neste critério.
- Cruzamentos usam os intervalos nativos. A resolução máxima usada é o
  passo global da bancada de 25 ps, sem impor uma malha em fs como requisito
  digital. Os testes sintéticos exercitam oposição real que recupera depois,
  gate indeterminado, recuperação tardia, sonda ligada e reversões com gate
  desligado.

O PASS é limitado ao handoff FF c8 exercitado. Conserva `INCONCLUSIVO` no
recibo histórico, inclusive 17/18 no perfil anterior. A avaliação derivada
fecha a ressalva funcional desse caso sem reexecutar FF e não qualifica
turnaround irrestrito, energia absoluta de contenção ou Liberty tri-state.
A análise detalhada com hashes está em `build/liberty4x8_functional_review/ownership_ff.json`.

## SS c26 — preparação histórica do ensaio DATA-only

A onda DATA-only foi concluída e reanalisada como `FUNCTIONAL_FAILED`. A
[revisão causal](SS_C26_CAUSAL.md) documenta a correção do analisador e a
única confirmação conjunta preparada.

O c26 original selecionou corretamente endereço 2, modo e WL. O host forte
foi acionado em 528,5 ns, o payload mudou em 527,1 ns, o controle em 527 ns e
CLK↑ público cruzou 50% em aproximadamente 530,025 ns. Os bits 4–7, com
D50→CLK50 interno de 47,36–54,75 ps, não atualizaram Q antes de WE20 e
retiveram 1. Os bits 0–3, com 140,50–149,83 ps e DIN válido antes de WE20,
gravaram 0. Retenção e readback concordam em `F0`. O padrão localiza a
falha na captura temporal de DATA. O contrato digital não fornece um
setup público numérico para determinar conformidade formal do estímulo.

Os ensaios históricos deslocaram **controles, payload e habilitação do
host** em conjunto. +1 e +2 ns tiveram DIN, retenção e readback aprovados.
Os bits críticos tiveram aproximadamente 1,032–1,040 ns e 2,042–2,050 ns
de D50→CLK50. O complemento publicado condicionou o dado anterior e fica
como evidência própria. A combinação original com DATA realmente
transitando requer confirmação contrafactual com controles nominais.

O deck preparado é **um transiente SS de 566,5 ns**, com a sequência original
c0–25 e c26 escrevendo `FF→00` no endereço 2. A linha parte de FF e o
observador verifica o estado das quatro palavras e Q antigo antes da tomada.
Somente os PWL do payload (525,6 ns) e do fechamento do host (527,0 ns) são
adiantados 1,5 ns. A DATA externa ainda está isolada quando a fonte de
payload muda. CLK, endereço, controles, soltura do host e os parâmetros
numéricos ficam iguais. O c27 verifica readback de `00`. O ponto original
sem antecipação já é a referência negativa e os +1/+2 ns arquivados são
testemunhas de sensibilidade. Isso permite usar apenas **um ponto novo**.

Meta operacional a confirmar: **DATA na banda correta 2,5 ns antes e 1 ns
depois de CLK↑50 público**. São janelas testemunhadas nesse ensaio, não
limites de setup/hold. O analisador ainda exige D antes do clock local,
DIN válido antes de WE20, ausência de sobreposição, WL/mode/address corretos,
retenção Q/QB e readback com o host solto. Se passar, esse resultado sustenta
uma antecedência conservadora para o caminho e a condição exercitados.
A estimativa é **40–50 min**, com limite existente de 75 min. Nenhum limiar
de SPICE foi relaxado.

## Observador legado — apenas diagnóstico

O contrato define captura na subida de CLK e escrita durante a fase alta.
Não define a validade interna de Q em CLK↑+1 ns. Esse observador historicamente
registrou 32 FAIL no complemento condicionado, enquanto DIN antes de WE20
passou 64/64 e o estado foi retido e lido. A aprovação causal exige Q/DIN válido
antes da utilização real em WE20, captura coerente com o dado e retenção/
readback, além de ausência de contenção. O observador legado continua
gravado como diagnóstico em cada tentativa.
