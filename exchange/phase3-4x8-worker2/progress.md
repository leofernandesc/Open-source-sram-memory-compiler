# Worker2 — ledger de resultados SRAM 4×8

Atualizado em 2026-12-09T01:09:27-04:00.
Manifesto SHA256: `4a9c942546b4713bcc22e51e7b389c67c2221bd750f3b5ba8281d1c90b9a93aa`.

Gerado dos recibos locais. O commit e push do caso tornam este ledger visível
à máquina principal. A coleta e reauditoria independente são registradas pela M1.
Pendente significa ausência de recibo; não determina se existe simulação ativa.

## A3 FF — pulso de clock (18/12/2026)

- FF-high6ns-low8ns: PASS no heartbeat M2 `2026-12-18T01:43:45-04:00`, checkout `716c272bf60f3b13a33dbdc10c9e3fbda500b9b9`; M1 coletou o mesmo SHA. Auditoria independente detalhada M1 pendente.
- Próximo: FF-high5.5ns-low8ns, preparado e pinado em 319 modelos. Supervisor executa somente após puxar o fast-forward e confirmar a cadeia anterior PASS.
- Escopo diagnóstico; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

| Família | Total | PASS | FAIL | INCONCLUSIVE | Pendente |
|---|---:|---:|---:|---:|---:|
| p5_write_addr_pilot_20261205 | 48 | 0 | 0 | 2 | 46 |
| p5_write_data_pilot_20261205 | 192 | 6 | 6 | 0 | 180 |
| p5_control_constraints_20261205 | 144 | 0 | 2 | 0 | 142 |
| Total | 384 | 6 | 8 | 2 | 368 |

## Recibos

| Caso | Estado | SHA256 do recibo |
|---|---|---|
| `build/phase3/p5_write_addr_pilot_20261205/TT/ADDR0_rise_setup_+1000ps` | INCONCLUSIVE | `adbad59f1ff14a462cfc0109e3913b319e50a399c3b6cb967307e942ee711253` |
| `build/phase3/p5_write_addr_pilot_20261205/TT/ADDR0_rise_setup_-1000ps` | INCONCLUSIVE | `8b74e615c14872bd92bc28c15ff2ace8e1da1b67f5e71d990bac3bb4694af087` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_fall_hold_+1000ps` | PASS | `1117973dcadfdfa6bd4b492a79a9e2f921443c6adf05416c94f32f921e8954f3` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_fall_hold_-1000ps` | FAIL | `f5a540246b34a3f9beed170ca27867070dbe23267f227adfa6e64e6af0719914` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_fall_setup_+1000ps` | PASS | `ef48644c9e1ed7b48f98ce4624cf15e84ac2d0976e367f1606bb7e62c55daafc` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_fall_setup_-1000ps` | FAIL | `212e2662f3e43531045134588f17c21fb539a5bfe115b456ad1a26821adf0040` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_rise_hold_+1000ps` | PASS | `3665f64e2c201abaaa516a23b62d3079fbfbabe5080ed8d09462623eac3d717a` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_rise_hold_-1000ps` | FAIL | `03d7ec1c1c3d6fa14a2340b1052e45fc5481e3c39419f1623f508806553d6c76` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_rise_setup_+1000ps` | PASS | `df2366d9e75c648c2b39b8b4d7ea9b00265dbf0ef4d5a5f021f0ab96b4c092ca` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA0_rise_setup_-1000ps` | FAIL | `5ad40d1a9730ee99c154d8e349b5041b8f1b5092ec5b8ca2daebf303adc5e474` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA1_fall_hold_+1000ps` | PASS | `3373239d93622839b61f07ba7dffb9640836c2b62000e0f51204761dcb1a705f` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA1_fall_hold_-1000ps` | FAIL | `c1a678531136e0558cf35070c6d31da1fcc1d84fbc112d50b2e5eb19eecbf6f4` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA1_fall_setup_+1000ps` | PASS | `e8d00d9cd97c1e08a52ce8d992d1dc4f3be5e76146e51d5628db233356cf5195` |
| `build/phase3/p5_write_data_pilot_20261205/TT/DATA1_fall_setup_-1000ps` | FAIL | `ac7c1e7c0bf940d4587d58e6745d2928b23d31adf91be748c1ba9c88aad96889` |
| `build/phase3/p5_control_constraints_20261205/TT/read/CSb_fall_setup_+1000ps` | FAIL | `d7b15054559c3471212d354284ea79d05e5b110515848caecdec45aced1590da` |
| `build/phase3/p5_control_constraints_20261205/TT/read/CSb_fall_setup_-1000ps` | FAIL | `910cce1c545012bfaa699d511c2c32b33de37524ffc6e7c18d21f7779bc261dd` |

Qualificação elétrica: NOT_CHARACTERIZED; signoff_achieved=false.

## 2026-12-17T01:08:47-04:00 — A3 v7 FF, refinamento de pulsos e período

- M1 reauditorou os quatro casos anteriores de tLOW/período com PASS e conferiu a âncora 8/8 ns.
- M2 recebe três pares high/low em ns: 7,75/8, 10/7,25 e 7,875/7,875. A comparação dos dois casos com período 15,75 ns verifica o efeito do duty cycle.
- Handoff `7c445df413c621ff15d9bf0d47ad82c0e49f97d50c640bd2ba945018be7b03c7`. OMP1, 319 modelos por caso e um caso por tick. O supervisor exige PASS do lote anterior e interrompe a sequência em caso inconclusivo. A coleta M1 reproduz o observador. Evidência diagnóstica provisória.


## 2026-12-17T11:34:00-04:00 — nova alocação A3 FF

- Após os três pontos da alocação anterior passarem na reauditoria M1, foi preparada uma rodada diagnóstica com `FF-high7.5ns-low8ns`, `FF-high10ns-low7ns` e `FF-high7.5ns-low7.5ns`.
- O handoff está validado offline: PEX `ecafcaf4…`, 319 modelos por caso, OMP1, âncora e observador A3 conferidos; hash do handoff `841fbef717dea4632d9f03a3b000e24b188c4c645d23726098ed6aa493e478c7`.
- Supervisor e fila versionada integrados no branch em revisão. A simulação só começa após publicação fast-forward e confirmação do supervisor M2; nenhum caso desta rodada tem recibo ainda. A sequência para se houver INCONCLUSIVE/erro.
- Fmax continua sem qualificação; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED e `signoff_achieved=false`.


## 2026-12-17T13:09:32-04:00 — A3 FF fronteira refinada, lote concluído

- Os três casos publicados pelo commit `505388126efb9bfdc95a80fa572ff24e267e426d` terminaram PASS e foram reauditorados pela M1: 7,5/8 ns, 10/7 ns e 7,5/7,5 ns. Cada observação teve os sete gates verdadeiros.
- Observações / recibos independentes M1: 7,5/8 `e7622795…` / `20c90a55…`; 10/7 `a95078b3…` / `a80f5706…`; 7,5/7,5 `5a0599d6…` / `498bdd70…`. Evidências publicadas nos commits `7f8d3b84`, `22de65df` e `ab2d2065`.
- M2 confirmou `V7_A3_FF_WIDTH_COMPLETE`, EDA livre, heartbeat 13:06:41. Evidência A3 diagnóstica: não fecha brackets em TT/SS, não qualifica Fmax e não constitui signoff. Próximo: completar TT/SS e determinar brackets por corner sob critérios G0 aprovados.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, `signoff_achieved=false`.

## 2026-12-17 — A3 FF próximo midpoint

- Lote isolado `FF-high8.46875ns-low8ns` preparado para M2 com OMP1; 319 modelos verificados no digest EDA pinado. Manifesto preparado `1aad4c6b…`; handoff `c324b209…`. Supervisor encadeado depois do lote anterior reauditorado PASS.
- Heartbeat pré-publicação 21:22:38: M2 `V7_A3_FF_WIDTH_COMPLETE`, EDA livre, checkout e coleta no SHA `938566a0`. A execução aguarda pull fast-forward no host. Evidência diagnóstica somente; sem Fmax/signoff.


## 2026-12-17T22:07-04:00 — A3 FF 8,46875 ns PASS; próximo ponto admitido

- FF-high8.46875ns-low8ns terminou PASS em M2 e foi reauditorado pela M1. Heartbeat M2 `2026-12-17T22:03:28-04:00`, SHA remoto/coletado `97c023fdda5a3a944473e964db507dbc2c45a38e`, `V7_A3_FF_WIDTH_COMPLETE`, EDA livre.
- O supervisor M2 agora encadeia um único FF-high7ns-low8ns após PASS integral da etapa anterior. Preparação com PEX/imagem pinados, 319 modelos, OMP1; handoff SHA256 `2249ab436ce18e926d12e01ed9106bd1d1ea75ffbaf850472cf9af6f94e620b5`. Ainda sem evidência de execução. Diagnóstico apenas; não representa Fmax ou signoff.


## 2026-12-18T00:15-04:00 — FF 7/8 ns reauditorado; próximo ponto 6,5/8 ns

- FF-high7ns-low8ns: PASS publicado no SHA M2 `a36023cab2f1346946c61679b5c0936efe853ced`, heartbeat `2026-12-18T00:06:45-04:00`, sete gates verdadeiros. A coleta/reauditoria M1 concluiu no mesmo SHA às 00:11:04; recibo independente SHA256 `3050c325…`, observação `94304236…`.
- Próximo diagnóstico isolado FF-high6.5ns-low8ns; OMP1, 319 modelos, supervisor condicionado ao PASS da etapa anterior. Handoff SHA256 `5a10080f85a0afcf39cda06423e290ae5630db579030f20e7463f7342a97b429`; ainda aguarda publicação e execução.
- EDA livre em ambos os hosts nos últimos snapshots. Manter classificação DIAGNOSTIC_ONLY, P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


- 2026-12-18T01:05:33-04:00: A3 FF `6.5/8 ns` PASS na simulação e na reauditoria independente M1. Commit de evidência M2 `821ab825bcb694b119a7a5024cd90d2a8517fe4f`; simulação SHA256 `202667e0870e0874d2aa7d3b1f530cbd86885b3fe2d43422ffbfedbd704da7f1`; recibo independente M1 `ebab6ab8d1e1fcd5ae6c1fca659f5e1cf3fc04ae2f37d9b74a437039575e2b4a`; observação independente `637a37000fc9ac19bb925acf5a3c46f9988a3b8c1a92fba16c303af36642db1a`. Sete gates verdadeiros, exit 0, 319 modelos.
- 2026-12-18T01:05:33-04:00: preparada alocação única `FF-high6ns-low8ns` (OMP1) após M2 heartbeat fresco idle e coleta M1 no SHA 821ab825. 319 modelos validados; handoff `089603f1062ad97f6a884b00f51878885cf6c730e6bf62b0ebf2538d26ea1ced`, preflight `2b75e3ed593c8bb4cb371e1f49137df0d2f294861aa977e7145deaf717bbd577`. Publicação no branch do worker2 ainda pendente neste checkpoint.
- A3 continua diagnóstico de tHIGH; pontos isolados não estabelecem Fmax, margem mínima qualificada ou signoff.

## 2026-12-18T02:34-04:00 — FF 5,5/8 PASS; handoff 5/8 preparado

- Heartbeat M2 às 02:34:47-04:00: `V7_A3_FF_WIDTH_COMPLETE`, EDA livre, checkout `c2d5e5c80e3e21858f6b0edaa14bffd9b926d137`; o SHA remoto coincide com a coleta M1 (`m2-collected.json`, auditoria 02:27:26). `FF-high5.5ns-low8ns` consta PASS.
- Próximo caso `FF-high5ns-low8ns`, OMP1, tLOW=8 ns, 319 modelos. Manifesto preparado SHA256 `6612f4b6e2e35c8cf0646a142a2701241d03a63e41b56d7a9938f51277474a4a`; preflight SHA256 `a29823fe59d222815c7181dcc889696c4a8fb3cedc194da1be27e8ddd3217c59`; handoff SHA256 `24aec6ae036dee50f473017eafad16928a3e431f88068f779477e1b180be474a`.
- Supervisor encadeado depois de 5,5/8, execução condicionada à publicação fast-forward e heartbeat de adoção. Diagnóstico A3; Fmax não qualificada. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, `signoff_achieved=false`.

## 2026-12-18T03:31-04:00 — FF 5/8 reauditorado; handoff 4,5/8

- M2 heartbeat fresco 03:31:04-04:00: `V7_A3_FF_WIDTH_COMPLETE`, EDA livre, SHA `5ce5f6d54e4e53a23ae207eec7699dfa4270b121`; lote `FF-high5ns-low8ns` PASS. M1 reauditoria PASS: recibo `570a7bee6027754852def0d1f4d67b9ad54f1ba694ba34784b8f850120b340c5`, observação `7c3659db01132a5ff4369d85dc417f509f4bdf60f1a646abf67f3fb1283e6112`.
- Preparado próximo ponto `FF-high4.5ns-low8ns`, OMP1, 319 modelos. Manifesto `640efae02521e667eb19b29e55ca69c57b46ae8a95db29a9edf552c5d5f68696`; preflight `e2e2c26b3d26f978c8a544dad66661be3b4c37072b6b79cf4857062be40225fa`; handoff `4c867e0b9ccba77f7b7df462019318c8fc5dae69d3cac314b9f7813a11d9b4d7`.
- Supervisor encadeado após 5/8 PASS. Publicação fast-forward ainda pendente; aguardar heartbeat de adoção. Diagnóstico apenas; Fmax não qualificada.

## 2026-12-18T04:27-04:00 — FF 4,5/8 reauditorado; próximo 4/8 preparado

- Heartbeat M2 `2026-12-18T04:27:25-04:00`: host `DESKTOP-P4UHIV5`, estado `V7_A3_FF_WIDTH_COMPLETE`, EDA livre, checkout `0b3458503f9c08c3632088a945d30adea0aee4f2`; `FF-high4.5ns-low8ns` PASS.
- M1 coletou o mesmo SHA e concluiu auditoria independente PASS; recibo `7d12dceae2b240b3facdbb3a352a7e43ecef385027f32715fbe88d7113de761b`, observação `e13757d8c0eaa393b9f25524e4586490ab0c158aaa09683279e2027aa76d0a11`.
- Próximo ponto diagnóstico isolado `FF-high4ns-low8ns`, OMP1, tLOW fixo 8 ns. Manifesto preparado `6327c88e3c5abca7b82d8caf1e9f50fe0b7ac5273b41c282f038ee67152e09a1`; preflight offline 319 modelos `35b05b7d43235fbd1aa5ffc8eb4c348571cd7fb1fb68d5e297c66fac3c79edce`; handoff `ca34e0757c9c25c92de738ad0d50669a718f314c093d2a282b2957b2cc784da9`.
- Supervisor M2 encadeado para executar 4/8 após PASS de 4,5/8. Worktree de preparação baseado no SHA `0b345850`; pacote aguardando publicação e heartbeat de adoção. Continua `DIAGNOSTIC_ONLY`; não qualifica Fmax ou signoff.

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
