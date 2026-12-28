# Rodadas operacionais worker2

## 2026-12-06 — revisão ADDR1 e bracket CSb

- Estado direto M2 fornecido pelo usuário às 18h02: oito threads, RAM disponível 15 GiB de 19 GiB, swap disponível 5,9 GiB; somente dois monitores watch, sem ngspice ou lock EDA identificado. 6/384 casos selados, 378 pendentes; 7 diagnósticos publicados em rodadas anteriores.
- Novos casos isolados: ADDR1 rise setup +1000/-1000 ps com precharge complementar e CSb read fall setup +1250 ps. Preparação e validação com imagem EDA original e modelos reais concluídas na M1, sem executar ngspice. Preflights respectivamente `8f7ef5ec23c228301aca9ab33e0fbb000a1c609ceb3c86af6e821be8969fcd14`, `9eaf075cd7bec83f513fe33901dbd14c8cc65ffb30988285930de69fc40ff73b`, `db9bbc19ffb4aeedf5c05bda6dedabc629828718a75d94549e8704ca9a9a4626`.
- Próxima execução na M2: `python3 -u tools/phase3_worker2_pilot_revision_queue.py run` após pull e check. DIAGNOSTIC_ONLY, NOT_CHARACTERIZED, signoff_achieved=false. Gate oficial bloqueado até revisão de campanha e critérios atendidos.

- 2026-12-06 — Supervisor persistente M2 preparado para instalação na máquina física; diagnósticos existentes preservados. Gate original segue bloqueado pelos pilotos selados. Heartbeat e retomada por timer, com pull fast-forward e publicação de recibos.

## 2026-12-06 23h45 — diagnóstico dos controles de escrita

- Dois decks TT CSb fall setup ±1000 ps preparados e validados na imagem EDA selada; alteração exclusiva de V_WPAY0–7, precharge 0xC3, restauração da fonte original em 260–260,05 ns. 319 modelos conferidos em cada caso; manifesto original preservado.
- Nova fila integrada ao supervisor M2. A aprovação diagnóstica exige fixture, ownership e testemunho complementar válidos; sobreposição resulta em FAIL. A simulação e a reauditoria pela M1 seguem pendentes.

## 2026-12-07 — bracket CSb de escrita

- Três diagnósticos TT +1250/+1500/+2000 ps com precharge complementar, preflights validados na imagem selada e 319 modelos por caso. Somente CSb e oito fontes V_WPAY foram alterados. Fila adicional integrada ao supervisor; publicação após conclusão do diagnóstico negativo, confirmada no SHA 6231315a (FAIL_DIAGNOSTIC, fixture e ownership válidos, oito testemunhos de carga). Preservados os pilotos selados, recibos e gate oficial.

## 2026-12-07 — liberação DATA independente

- Base de evidências `fa2ecb3e344a5a854db222d1dd0f5a2db8fd70e7`; manifesto `4a9c942546b4713bcc22e51e7b389c67c2221bd750f3b5ba8281d1c90b9a93aa`. Âncoras DATA TT +1000 PASS (`df2366d9e75c648c2b39b8b4d7ea9b00265dbf0ef4d5a5f021f0ab96b4c092ca`) e −1000 FAIL (`5ad40d1a9730ee99c154d8e349b5041b8f1b5092ec5b8ca2daebf303adc5e474`) reauditoradas, ambas com fixture e ownership válidos.
- Revisão versionada libera 190 casos DATA pendentes, um por tick; ADDR/controle permanecem bloqueados. Primeiro caso elegível TT/DATA0_fall_hold_+1000ps. Testes offline de identidade, hashes, recibo ausente, inconclusivo, fixture e ownership inválidos; 36 runners selados conferidos. A execução física depende da atualização automática da M2 e será confirmada pelo heartbeat.

## 2026-12-07 — revisão ADDR com precharge complementar

- Gate versionado `addr_fixture_revision_v1/addr_gate_revision_v1.json` (SHA256 `0e244186e8c05a71427250b7038f21c4427ab77d26cdc27daf951fd94093a3d3`). Quatro âncoras ADDR TT reauditoradas independentemente com os oito witnesses, ADDR0/ADDR1 +1000 ps PASS e −1000 ps FAIL. Os inputs de simulação coincidem byte a byte com a revisão; os recibos históricos mantêm a identidade diagnóstica. O manifesto candidato contém 120 casos de escrita, 48 ADDR e 72 controles, mas o gate autoriza somente os 44 ADDR restantes. O manifesto original e seus recibos continuam intactos.
- O supervisor alterna um caso DATA selado e um ADDR revisado por tick, sem concorrência EDA; em inconclusivo pausa a respectiva família. `python3 tools/phase3_worker2_addr_revision_queue.py status` mostra os contadores separados. A fila publica recibos provisórios em `addr_fixture_revision_v1/results/`, com SHA da revisão, gate, runner, tentativa, audit, onda, log e witness; a M1 reaudita a onda independentemente.
- Validação offline: regeneração do manifesto, hashes das quatro âncoras, cinco rejeições de entradas alteradas, duas rejeições de casos históricos já cobertos, preflight do próximo TT/ADDR0_fall_hold_+1000ps na imagem EDA, teste sintético de empacotamento e rejeição de chunk adulterado, pausa em inconclusivo, check do supervisor e coleta de metadados na M1. Teste elétrico da primeira tentativa revisada ainda pendente; controles continuam bloqueados.

## 12/12/2026 — refinamento A2 FF +125 ps

- M1 reauditorou PASS 0 ps e FAIL +250 ps. Nova alocação única +125 ps, 272 entradas seladas, preflight 319 modelos aprovado. Manter execução exclusiva M2 e publicar recibo para replay M1. Qualificação diagnóstica.

- 12/12/2026 23h53 Manaus: próxima bisseção FF DATA0 rise setup +187 ps, fronteira +125 PASS / +250 FAIL, recibos independentes M1; alocação 92ac3cd58e884e6442e21eb8f2a133aca208082c91000388f8823e4ed43bf4b7.

- 13/12/2026 Manaus: próxima bisseção FF DATA0 rise setup +156 ps, fronteira +125 PASS / +187 FAIL, recibos independentes M1; alocação 5fab550de88e08a340ddfc8b7b22b10203756eb598de040f5a9bc69d1e6dd625.

## 2026-12-13 — FF DATA1 rise setup

Independent pilot -4000/+125/+187 ps. DATA0 +156 PASS and +187 FAIL independently replayed; v4 reproduces both observations except observer identity. Admission requires 319 model checks per case; safe anchor must pass. Provisional only.

- 2026-12-13: DATA1 FF +156 ps allocated after independent replay of +125 PASS and +187 FAIL (61.999666 ps bracket). Diagnostic only; 272 bundle hashes and 319 models checked.

- 2026-12-13: independent DATA2 rise setup FF, safe anchor -4000 and exploratory +156/+187 ps; 292 bundle hashes and 319 models per case checked.

- 2026-12-13: independent DATA3 rise setup FF, -4000/+156/+187 ps; DATA2 endpoints independently reaudited. Admission validates 319 models per case; provisional.

## 2026-12-17T01:08:47-04:00 — A3 v7 FF, refinamento de pulsos e período

- M1 reauditorou os quatro casos anteriores de tLOW/período com PASS e conferiu a âncora 8/8 ns.
- M2 recebe três pares high/low em ns: 7,75/8, 10/7,25 e 7,875/7,875. A comparação dos dois casos com período 15,75 ns verifica o efeito do duty cycle.
- Handoff `7c445df413c621ff15d9bf0d47ad82c0e49f97d50c640bd2ba945018be7b03c7`. OMP1, 319 modelos por caso e um caso por tick. O supervisor exige PASS do lote anterior e interrompe a sequência em caso inconclusivo. A coleta M1 reproduz o observador. Evidência diagnóstica provisória.


## 2026-12-17T11:34:00-04:00 — A3 FF, refinamento de tHIGH/tLOW/período

- Depois da reauditoria M1 dos três pontos anteriores (7,75/8; 10/7,25; 7,875/7,875 ns, todos PASS), handoff novo com três casos: 7,5/8 ns (refina tHIGH), 10/7 ns (refina tLOW) e 7,5/7,5 ns (período balanceado de 15 ns).
- Preparação offline: 319 modelos em cada caso, fonte original, PEX, agenda e observador preservados; regressão sintética e gates da âncora verificados. Handoff `841fbef717dea4632d9f03a3b000e24b188c4c645d23726098ed6aa493e478c7`.
- Execução em OMP1, um caso por tick, somente depois do publish fast-forward e do check remoto. Resultados ainda pendentes, diagnóstico somente.


## 2026-12-17T13:09:32-04:00 — A3 FF fronteira refinada, lote concluído

- Os três casos publicados pelo commit `505388126efb9bfdc95a80fa572ff24e267e426d` terminaram PASS e foram reauditorados pela M1: 7,5/8 ns, 10/7 ns e 7,5/7,5 ns. Cada observação teve os sete gates verdadeiros.
- Observações / recibos independentes M1: 7,5/8 `e7622795…` / `20c90a55…`; 10/7 `a95078b3…` / `a80f5706…`; 7,5/7,5 `5a0599d6…` / `498bdd70…`. Evidências publicadas nos commits `7f8d3b84`, `22de65df` e `ab2d2065`.
- M2 confirmou `V7_A3_FF_WIDTH_COMPLETE`, EDA livre, heartbeat 13:06:41. Evidência A3 diagnóstica: não fecha brackets em TT/SS, não qualifica Fmax e não constitui signoff. Próximo: completar TT/SS e determinar brackets por corner sob critérios G0 aprovados.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, `signoff_achieved=false`.

## 2026-12-17T21:22-04:00 — A3 FF midpoint high 8,46875 ns

- Após 3/3 PASS anteriores com reauditoria M1, preparado um único ponto FF 8,46875/8 ns (tLOW fixo), OMP1. Imagem e PEX pinados; 319 modelos verificados por `compact_sweep.model_check`; preparação e regressão offline aprovadas.
- Handoff SHA256 `c324b209212fba30a3833f5279b9316422fd3f09b7a6c83fdc86a845e96052e6`. O supervisor despacha após o lote anterior e publica um caso por tick. Heartbeat M2 21:22:38 indica EDA livre antes desta publicação. Resultado ainda pendente de execução e coleta M1; somente diagnóstico.


## 2026-12-17T22:07-04:00 — FF A3 high 8,46875/8 ns e alocação 7/8 ns

- Receipt do caso 8,46875/8 ns: PASS; observador independente M1: sete gates verdadeiros. Commit de evidência M2 `97c023fdda5a3a944473e964db507dbc2c45a38e`; coleta M1 concluída para o mesmo SHA.
- Próximo ponto único: FF-high7ns-low8ns, mantendo tLOW e alterando tHIGH, preparado e validado offline (319 modelos). Supervisor M2 OMP1; execução condicionada ao heartbeat após atualização do checkout. Handoff `2249ab436ce18e926d12e01ed9106bd1d1ea75ffbaf850472cf9af6f94e620b5`.
- Classificação DIAGNOSTIC_ONLY; demais corners e brackets permanecem abertos. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## 2026-12-18T00:15-04:00 — FF 7/8 ns reauditorado; próximo ponto 6,5/8 ns

- FF-high7ns-low8ns: PASS publicado no SHA M2 `a36023cab2f1346946c61679b5c0936efe853ced`, heartbeat `2026-12-18T00:06:45-04:00`, sete gates verdadeiros. A coleta/reauditoria M1 concluiu no mesmo SHA às 00:11:04; recibo independente SHA256 `3050c325…`, observação `94304236…`.
- Próximo diagnóstico isolado FF-high6.5ns-low8ns; OMP1, 319 modelos, supervisor condicionado ao PASS da etapa anterior. Handoff SHA256 `5a10080f85a0afcf39cda06423e290ae5630db579030f20e7463f7342a97b429`; ainda aguarda publicação e execução.
- EDA livre em ambos os hosts nos últimos snapshots. Manter classificação DIAGNOSTIC_ONLY, P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## 2026-12-18T01:05:33-04:00 — A3 FF 6,5/8 PASS; nova rodada 6/8 ns

- O caso FF 6,5/8 ns terminou com ngspice `COMPLETED`, return code 0, 223 ns e 1631,071 s; 319 modelos verificados. Observador M2 PASS, sete gates.
- A reauditoria independente M1 no commit `821ab825bcb694b119a7a5024cd90d2a8517fe4f` também PASS. Recibo independente `ebab6ab8d1e1fcd5ae6c1fca659f5e1cf3fc04ae2f37d9b74a437039575e2b4a`; observação `637a37000fc9ac19bb925acf5a3c46f9988a3b8c1a92fba16c303af36642db1a`.
- Próxima alocação diagnóstica: `FF-high6ns-low8ns`, OMP1. O handoff local foi validado com PEX/imagem fixos, 319 modelos, preflight e fila registrada no supervisor. Publicar fast-forward; aguardar confirmação do supervisor M2 antes da execução.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## 2026-12-18T01:45-04:00 — A3 FF 6/8 PASS; próximo ponto 5,5/8 ns

- FF-high6ns-low8ns: heartbeat M2 `2026-12-18T01:43:45-04:00`, PASS, 319 modelos, checkout `716c272bf60f3b13a33dbdc10c9e3fbda500b9b9`; M1 collector confirmou o SHA remoto. A auditoria elétrica independente do novo ponto ainda será feita no fechamento da rodada M1.
- FF-high5.5ns-low8ns: um ponto novo, tLOW mantido em 8 ns, OMP1. Preparação offline SHA256 `09f3c27f3affd1b80832ba1e78ff45f14806e306dde0d7cf0ca5081854b73292`; preflight fixado em 319 modelos, receipt `84c1b3695b3f1fdc8912c2313551357c55b374548114b8a4a815be6a2e88139e`; handoff `69a7d336355082248101d80034cc198396569efe36643fb0331a87b358bedb9f`.
- Supervisor M2 integrado para executar após PASS da cadeia anterior. Publicação fast-forward e heartbeat de adoção ainda pendentes; classificação DIAGNOSTIC_ONLY, sem Fmax qualificada.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## 2026-12-18T02:34-04:00 — próxima largura A3 FF

- Observado heartbeat fresco M2 às 02:34:47-04:00: o lote FF 5,5/8 ns está PASS, host `DESKTOP-P4UHIV5`, EDA livre. SHA M2 `c2d5e5c80e3e21858f6b0edaa14bffd9b926d137` está alinhado à coleta M1.
- Preparado handoff single-case `FF-high5ns-low8ns`, tLOW fixo, OMP1; 319 modelos e imagem/PEX pinados. Manifesto `6612f4b6…`, preflight `a29823fe…`, handoff `24aec6ae…`. Fila integrada após PASS da cadeia 5,5ns; aguardando publicação e confirmação do timer no host.
- DIAGNOSTIC_ONLY; sem conclusão de Fmax ou signoff.

## 2026-12-18T03:31-04:00 — A3 FF 5/8 PASS; próximo 4,5/8

- Caso FF 5/8 PASS em M2, 319 modelos, coleta M1 SHA alinhada e reauditoria independente PASS; recibo M1 `570a7bee…`, observação `7c3659db…`. Heartbeat 03:31:04: M2 ociosa no SHA `5ce5f6d5`.
- Novo handoff individual FF 4,5/8, tLOW 8 ns, OMP1; manifesto `640efae0…`, preflight `e2e2c26b…`, handoff `4c867e0b…`. Uma etapa por tick após PASS anterior. Aguardando publicação/adoção no host. DIAGNOSTIC_ONLY, sem Fmax ou signoff.

## 2026-12-18T04:27-04:00 — FF 4,5/8 PASS; handoff 4/8 preparado

- M2 heartbeat `04:27:25-04:00`, `DESKTOP-P4UHIV5`, EDA livre, SHA `0b3458503f9c08c3632088a945d30adea0aee4f2`; `FF-high4.5ns-low8ns` PASS. M1 coletou esse SHA e reauditorou PASS: recibo `7d12dceae2b240b3facdbb3a352a7e43ecef385027f32715fbe88d7113de761b`, observação `e13757d8c0eaa393b9f25524e4586490ab0c158aaa09683279e2027aa76d0a11`.
- Preparado `FF-high4ns-low8ns` (OMP1, 319 modelos, PEX/imagem pinados). Manifesto `6327c88e3c5abca7b82d8caf1e9f50fe0b7ac5273b41c282f038ee67152e09a1`; preflight `35b05b7d43235fbd1aa5ffc8eb4c348571cd7fb1fb68d5e297c66fac3c79edce`; handoff `ca34e0757c9c25c92de738ad0d50669a718f314c093d2a282b2957b2cc784da9`.
- Supervisor condicionado ao PASS do ponto 4,5/8; handoff ainda aguarda publicação/adoção pelo timer M2. Diagnóstico A3; Fmax não qualificada.

## 20/12/2026 — A3 tLOW FF 10/6,5 ns

M2 OMP1, base fcf9c6e6, 319 modelos verificados. Âncora 10/7 PASS. Manter tHIGH 3,5/8 INCONCLUSIVE isolado conforme recibo ef90266b. Novo diagnóstico independente, sem Fmax qualificada. Aguardar adoção, recibo e reauditoria M1. Handoff SHA256 019a3d321b625e3b4b80d42c19f8e04a377c7e171ea87bf892b8bbae13bfca74.

## 21/12/2026 — A2 FF DATA0, polaridades opostas

Base 55975701. Lote v7 A2 FF DATA0 OMP1 no pacote `v7_a2_ff_opposite_20261221`.
Quatro âncoras e refinamento adaptativo até largura medida de 50 ps. Os 82 decks
incluem alternativas, com um caso por tick. Acompanhar `v7_a2_ff_opposite` e
conferir recibos em `v7_a2_ff_opposite_results_20261221`. Preservar interrupções
e inconclusões para revisão. Coleta independente M1 obrigatória. Diagnóstico
sem signoff. O estado de execução depende do heartbeat após publicação.

## Benchmark v7 FF de 24/12/2026

Após a coleta independente de FF DATA7 e admissão pela M1, o supervisor testa
OMP4, OMP2, OMP6 e OMP8, um caso por tick, sob os locks da M2. Referência
FF-DATA7-setup-fall--1000ps OMP1 (1854,834 s). Conferir omp_reports no heartbeat
e os originais em build/phase3/v7_m2_a2_ff_opposite_bits_20261222/omp_benchmark_20261224.
Preservar tentativas interrompidas. Exigir ondas e correntes idênticas, mesmos
gates, cruzamentos e resultado, além de ganho ≥1,15×. Revisar a melhor opção
antes de alterar outra fila. Até lá manter OMP1. Diagnóstico sem signoff.

### Revisão do runner OMP — 24/12/2026

A primeira tentativa OMP4 na M2 no checkout `9825e104` parou antes da
simulação: o monitor era invocado com `/case` como diretório de execução e o
lock de `run_once.simulate` caía em `/`, sem permissão para o usuário do
contêiner. O diretório preparado será preservado em
`omp_benchmark_20261224/interrupted/4-pre-simulation-<UTC>/`, com manifesto de
hashes ao lado, e OMP4 recomeça com os arquivos de execução em `/case/run`,
mantendo `/work` somente leitura. Qualquer tentativa nova com artefatos de
simulação continua bloqueada para revisão. O heartbeat publica
`omp_reports` e `omp_interrupted`; a referência OMP1 permanece inalterada.
`DIAGNOSTIC_ONLY`, sem signoff.

## 25/12/2026 — A3 FF tLOW

A3 FF 10/6,125 ns em OMP1, após PASS reauditorado de 10/6,25 ns. Benchmark equivalente em 2/4/6/8 threads, abaixo do ganho de 1,15×. Aguardar recibo e coleta independente.

## 25/12/2026 — A3 FF 10/6,075 ns

Após PASS FF 10/6,125 ns em 1380778c e reauditoria independente PASS, alocado FF 10/6,075 ns OMP1. Preflight de 319 modelos aprovado. Handoff 8bced2ab6fc16404a62d4856fc5cdb69a9c668c582f6c5e1fb3d04d3d1796fae. Aguardar execução e coleta. DIAGNOSTIC_ONLY, sem signoff.

- 28/12/2026 — A2 v7 FF ADDR0 leitura setup fall. Âncoras −1000/+500 ps, 1,8 V e 27 °C, OMP1. 319 modelos por caso verificados em preflight. Aguardar execução e reauditoria M1.
