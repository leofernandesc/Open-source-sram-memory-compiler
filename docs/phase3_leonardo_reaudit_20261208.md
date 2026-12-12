# Reauditoria dos branches de Leonardo — Fase 3

**Data:** 08/12/2026, Manaus (UTC−4). **Baseline ativo:** `integration/phase3-danilo-ss`, `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`. Status global: `NOT_CHARACTERIZED`, `signoff_achieved=false`, P5 `PROVISIONAL`, P10 `INCOMPLETE`.

## 1. Proveniência e integridade

| Branch | SHA auditado | Tag de transferência |
|---|---|---|
| feature/phase3-infra-leonardo | `8d8613dd692ed708106bc3f83695dea3468d282c` | sram4x8-phase3-transfer-20261203 |
| feature/sram8x8-strongarm-leonardo | `0b578d1506951a0e6dc3bd198e73ec6477a2ad04` | sram8x8-coordinated-transfer-20261205 |

Área isolada: `build/phase3/leonardo_review_20261208/{infra,8x8,archives}`. Nove pacotes conferidos por tamanho, SHA-256 publicado e CRC. Recibo `archives/download_audit.json`, SHA-256 `ca84c6c6c37a7bdf6e837607eed766e1dd7d43d167e6df92778bc1e638299831`.

| Arquivo | Bytes | SHA-256 | Estado |
|---|---:|---|---|
| sram8x8_coordinated_01-fisico-gerador.zip | 8089025 | `45ea3b6fc32f100df8c648259d620236e06695596e1eea8a72853f7bdc748149` | PASS |
| sram8x8_coordinated_fechamento_auditoria.zip | 103123 | `67275358a23a7230aa6fa8069300213d19295a71dc7feaf7e9cc7291989c2f6a` | PASS |
| 01-fisico.zip | 29145924 | `df40e3886a2a9ae4578ad60c5d89a23052f428db8db5adad3f3603eb92377154` | PASS |
| sram8x8_clock_eco_coordinated_regression_continuous_01.zip | 240375534 | `53795c11e0dfe8eadd0c92ad8044bed76e7fcc1671da5c72be8567f6e7a59749` | PASS |
| liberty4x8_ss_c26_joint_1796519784010322946.zip | 53401231 | `cbb170a6b5180e5035e6f6aea2c3b267641185cb22ae01d2ba62f8697a77e233` | PASS |
| phase3_candidate_480_v7_nominal_acesso_io_potencia.zip | 219567530 | `59db329aa26207754e2a2fed1174e1375f276ff8045ac50bcff24f04f15931d6` | PASS |
| phase3_candidate_480_v7_nominal_consolidado.zip | 224697 | `2689c22d49b18ee65be62569878f6f50ce3a41dd25621d100a039afd4ea46692` | PASS |
| sram4x8_auditoria_fechamento_funcional_50mhz_r2.zip | 6340460 | `7bc395f43996daffd9f83b40225b1ad141631e432e9056a89f10500e663d93c1` | PASS |
| 02-compacta.zip | 228591818 | `a77855c60e80c98944ae292feba9c3eccf99af234695632875f0dfdff882a8d4` | PASS |

A infraestrutura teve 28 itens funcionais 50 MHz, 3 elétricos e 12 de base verificados por SHA256SUMS. Foram restaurados e verificados 176/243 membros dos pacotes 01-fisico e 02-compacta, respectivamente. A restauração consolidada retornou código 1, `AssertionError: Arquivo local divergente: infra/docs/transferencia_sram_4x8/CONTINUIDADE.md`. Preservar as duas versões e restaurar os demais pacotes 4×8 em diretórios independentes. A reanálise das ondas brutas 4×8 permanece pendente.

## 2. Reauditoria independente da 8×8 coordenada

Pacotes físico, regressão e auditoria: 95/69/28 membros verificados, incluindo restauração de aliases por SHA-256. A análise offline recalculou todos os ciclos e ownership com igualdade em relação ao veredito publicado. A extração recalculou tACCESS. Recibo `8x8/offline_reaudit.json`, SHA-256 `4df4754964f6476088b2b608d1e3bbe8b9992380e8b832a6a3560bbdb9407f73`, saída 0. Condições 50 MHz, 1,8 V, 27 °C, 10 fF, 690 ns/corner. Resultado `PASS_REGRESSION`: 102/102 ciclos, 384/384 verificações bitcell/polaridade/corner, 24/24 ownership.

| Corner | tACCESS (ns) | Tempo original (s) | SHA-256 da onda |
|---|---|---:|---|
| TT | 10,614705–10,856443 | 4170,02 | `19eedda1b19bfa9438606a4a33b6dbcf4e85bf72991c1dcfee48bba0127357de` |
| SS | 10,909673–11,233431 | 10315,91 | `e908f60351be85626983dbaf1cf344984238c0294fcbbe96d7f5b31d203359ad` |
| FF | 10,453739–10,648052 | 4332,64 | `c52e92d58b894e9749db5cc9f9b290cd303981ff548bb1ec96d0e7f4e54c9728` |

Todos os códigos de saída originais foram 0. Recibos físicos publicados: 579 × 519 µm, 2277 MOS, 18874 R, 15614 C, 17 pinos, DRC 0, LVS unique, 6556 pares capacitivos sem divergência. GDS `20206f0d2d808664504b7b964b65b1639e531d3241ef5700ca8924deecb327ea`; PEX `382f3a04c8f9b6991d74b80571f9e51566877fc59db9d65e4bd5c04607f00b0e`; binding `d637c8acfdc796cccd6ebfa792d6064121457678e82f6db37eaaa582e11c86c6`.

ECO coordenado: PCLK n102→n128 (16 inversores antes), and3_4 e oito pares de atraso somente na ativação de SCLK. Reutilizar a sequência causal READ_Q→PCLK→WL→diferença BL com sinal→SCLK→D antes da captura→SCLK↓→pré-carga. Margens mínimas reportadas: D em SS 408 ps, WL–SCLK em FF 230 ps e pré-carga em FF 114 ps. Candidato nominal para M3, sujeito à qualificação elétrica e à validação dos demais tamanhos. Referência no branch: `docs/sram8x8_fechamento_coordinated.md`.

## 3. Candidato compacto 4×8 e aplicação à baseline

| Identidade | Área física | MOS | PEX SHA-256 |
|---|---|---:|---|
| v6 ativo | 540 × 380 µm | 1785 | `a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f` |
| candidate_480_v7 | 480 × 270 µm | 1845 | `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9` |

V6 tem 16 portas. V7 tem 13329 R e 12314 C, GDS `feb1f466b128ccefe9cb36052ae5694029cea550499299645c20f453786e778f`, redução geométrica de 36,84%. Manter identidades, arquivos e resultados separados; a campanha oficial continua com v6.

Resultados declarados pelo branch, aguardando reanálise das ondas: C250 TT/SS/FF PASS; integrado 370 ns, 9/9 leituras, 6/6 escritas com readback e 72/72 lanes por corner. FF c8 bit6 inconclusivo bruto e PASS derivado por convergência/testemunha. SS c26 nominal 50 MHz falhou F0; DATA-only INVALID_EVIDENCE; ajuste conjunto de controle/DATA PASS em replay 566,5 ns. Antecedência de controle de 5 ns, DATA ≥3 ns antes e ≥1 ns depois constituem hipótese diagnóstica para v6, a validar com testemunhas positivas/negativas e readback, retenção e ownership.

O branch informa 1170 registros (963 nominais, 115 alternativos, 92 históricos nulos), 24 casos adicionais compactos, primeiro TT 25 ps/5 fF com 884,5 ns, 3351,98 s e 49 verificações PASS, 516 medidas e 32 ALREADY_VALID; 23 restantes segundo a publicação. Rampas programadas 25/50/100 ps correspondem a 15/30/60 ps efetivos. Separar slew de CLK/controle, estado estável sem transição, constraints internas/públicas, capacitância geométrica/efetiva e condições de energia.

Referências do branch: `docs/phase3_candidate_480_v7_caracterizacao.md`, `docs/phase3_compact_sweep_review1.md`, `tools/strongarm_nominal`, `compact_liberty`, `phase3/compact_sweep.py`. Adaptar observadores de cobertura, tri-state e energia à identidade v6 e testar regressão. Pendências A2 setup/hold, A3 Fmax/pulsos, A4 tri-state, A5 potência/C, S1/S2 SNM/MC integrado, A6 startup e Liberty.

## 4. Estado operacional observado às 15:47 (Manaus)

- M1 CPU: PID 2391098, DIN v2 273,771/370 ns, CPU 103%, RSS aproximadamente 1,72 milhão KiB, locks EDA e supervisor ativos. PVT/load/slew 27/27 auditados, com FAIL/INCONCLUSIVE; sense current 3/3; mode AUDITED_DIAGNOSTIC; pass_control PREPARED.
- M2 CPU: heartbeat publicado 15:40:31 RUNNING_DATA_QUEUE, PID 1967908, SHA coletado `6d6b5135cbb95ceadb0fc6cc39342d6e8f073452`. Campanha 384 casos: 3 PASS, 4 FAIL, 2 INCONCLUSIVE, 375 PENDING; DATA elegíveis 187; revisão ADDR 1 PASS, 1 FAIL, 42 elegíveis. Evidência remota por heartbeat e publicação, sem acesso direto ao host.
- GPU M1: CSb SS CPU 851,59 s, GPU 4250,91 s, equivalência inconclusiva. Peso oficial zero. Preservar 319 modelos SKY130A; exigir equivalência elétrica e ganho total antes de distribuir carga.
 
## 5. Próximas atividades e critérios

1. M1: concluir DIN/pass_control sob lock único; comparar mode e preparar diagnóstico SS v6 versionado com antecedência conjunta controle/DATA, guardas e testemunhas; auditar resultados antes de promover constraints.
2. M2: preservar ownership dos 384 casos, continuar DATA e validar pilotos de revisão ADDR/controle conforme supervisão.
3. Restaurar pacotes 4×8 remanescentes em raízes separadas, reanalisar ondas e verificar recibos antes de adaptar observadores; nenhuma substituição da baseline ou integração automática.
4. Usar a 8×8 coordenada como candidato M3 e aplicar a metodologia causal a 16×8/32×8, revalidando atrasos, layout, DRC/LVS, PEX e interface por tamanho.
5. Completar matriz elétrica e Liberty, P5/P10 e critérios de signoff. M4 em 14/12 e entrega em 19/12/2026. Manter NOT_CHARACTERIZED e signoff_achieved=false até qualificação integral.

Este registro documenta a reauditoria e decisões de reaproveitamento. Implementação e novas simulações decorrentes da análise ainda não realizadas.


## Adoção da candidate_480_v7 — 2026-12-08T19:14:18-04:00

Autorização do usuário em 08/12: candidate_480_v7 de Leonardo é a referência prioritária da SRAM 4×8 (infra 8d8613dd692ed708106bc3f83695dea3468d282c, PEX ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9). Nominal reauditado TT/FF 49/49 gates e 292/292 medidas; SS 31/49 e 205/292, replay SS c26 conjunto 8/8. Fila A1 isolada 24 casos, manifesto 482be7850936b30d6be5386a5f9970b6ef763c7f2d557883a3ae95cf26e92911; piloto TT-25ps-5ff publicado externamente, recibo ainda pendente de recuperação. Recuperação SS-50ps-10ff separada com sequência de controle 5 ns e habilitação host 3,5 ns, manifesto 1cebc0a1d78934a007099138cef0906c18cb9c02ed0d4e9b46f6a3b9c16f13c3; preflight dos 319 modelos verificado no ambiente local. Supervisor M1 seleciona recuperação SS, depois matriz v7, preservando v6. Execução exige imagem original pinada; download em curso e GPU v6 ainda ocupa lock. M2 segue v6 até coleta e transferência explícita de propriedade; nenhuma duplicação de v7. A0/A1 reauditar, A2 setup/hold, A3 Fmax/pulsos, A4 tri-state, A5 potência/capacitância, S1/S2 SNM/MC, A6 startup e Liberty; M4 14/12 e entrega 19/12. GPU peso oficial zero; qualificação de desempenho e equivalência permanece pendente.

Os pontos nominais e a matriz compacta têm histórias de escrita e janelas de energia distintas. Reutilizar somente métricas comparáveis com testemunha válida. O ensaio SS nominal adicional é uma recuperação diagnóstica explícita apesar do metadado `reused_nominal` herdado do preparador. Recibos originais mantidos em `build/phase3/leonardo_review_20261208/4x8_release_isolated`. P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Reordenação distribuída A1 — 2026-12-08T23:34:00-04:00

Reordenação A1 v7 autorizada: M1 termina SS-25ps-20ff ativo, depois piloto SS-50ps-10ff revisado (manifesto c061782c13bccee4caa41aa0e5ffd3875cb0362d83ca14fde236f8922292e493); oito SS revisados (manifesto 6cf009281de0cc9c3bd01f42647e1b9ab0735949e936c6b65147aa00ace473b0) somente elegíveis com 49/49 checks, 24/24 tDATA_ENABLE e cobertura 548 PASS/ALREADY_VALID. Três SS anteriores reauditorados com 492 PASS, 32 ALREADY_VALID, 24 NOT_CHARACTERIZED. M2 sete TT reservados, pacote verificado 330 arquivos, SHA b67c20b59960cab5cc5546a7f61fc36baa5211e9967848602854d001f0a021e9, branch handoff 87087399 (alocação 6c2397ee); migração ainda pendente da execução local M2 na fronteira v6. Coleta M2 624020ca em 23:26:19, 14/384 recibos (5 PASS, 7 FAIL, 2 INCONCLUSIVE) e ADDR1_fall_hold_+1000ps PASS revisado. Confirmação M1 publicada em ref independente 3d63ea1138a2f71aa4c9936cc2f474c53e17fe41; timer sram4x8-collect ativo. GPU permanece peso zero; OpenMP8 exige comparação v7, a imagem possui libgomp e deck fixa num_threads=1.

A ativação M2 exige shell no host DESKTOP-P4UHIV5. O script publicado no branch de handoff pausa somente o timer, aguarda o serviço terminar e publicar, confirma o SHA coletado pela M1, aplica a alocação, valida a imagem e 319 modelos, publica por fast-forward e reativa o timer. Execução real M2 ainda não observada.

```bash
cd /home/danilo_cunha/projetos/ueletronica/projeto-sram-worker2
git fetch --no-tags origin integration/phase3-4x8-worker2-v7-handoff-20261208
bash <(git show FETCH_HEAD:tools/phase3_worker2_activate_v7.sh)
```

P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Benchmark OpenMP v7 — 2026-12-08T23:37:56-04:00

OpenMP v7 preparado: piloto completo revisado SS-50ps-10ff é baseline OMP1; único replay OMP8 em bancada isolada altera somente set num_threads, afinidade e limite CPU. Manifesto 255ea0c40d0f0eacb4d4c5f8b0d204694f3790a01d90c6927ac6c128a8c20c12; monitor 728cb9e837abfe685b7f3ff8658dc23be5464802d15bf7c2c543ec4b22bb1035. Imagem ngspice44.2 KLU contém libgomp. Piloto precisa passar integralmente antes do benchmark. Decisão de aceleração: exigir waveform/currents idênticos, revisão funcional/métricas idêntica e speedup >=1,15; se aprovado gerar grade OMP8 isolada de oito SS e oito FF, senão manter OMP1. A preparação alternativa 16/16 passou preflight com 319 modelos por caso em workspace temporário; 6/6 testes de seleção/fallback passaram sem EDA. Comparação elétrica e tempo OMP8 ainda pendentes. GPU peso zero. M2 migração depende de iniciar script no host DESKTOP-P4UHIV5; a coleta e confirmação de SHA são automáticas na M1.

O ensaio completo adicional reutiliza o baseline OMP1 do piloto e só promove a grade se houver equivalência e ganho suficientes para amortizar a repetição nos 16 casos M1. Nenhuma simulação concorrente foi iniciada.

## Piloto SS revisado aprovado — 2026-12-09T00:52:46-04:00

Piloto SS revisado v7 aprovado: 3397.61 s, exit 0, 49/49 verificações, 516 PASS + 32 ALREADY_VALID, 24/24 tDATA_ENABLE recuperadas, gate grade=True, reauditoria SHA256 4a2769526a4ee06006846eb1db3cc8c545862926db366d02c5d23f1063c11794, recibo SHA256 d5fbc60ba20507315971e101fe82a8b274a6dcbc7cd38256f1231494457cdb1d, ZIP SHA256 7659c078f7dc73df20fd79bd4e968952d179e452b00cf7e4b2b3cf670277465c. Próximo benchmark OMP8 automático (ganho mínimo 1,15 e equivalência integral); fallback OMP1. M2 usuário confirmou download da imagem pinada e pausa do timer na fronteira v6; heartbeat 2026-12-09T00:48:17-04:00 RUNNING_DATA_QUEUE, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed, aguardando publicação e ativação TT. GPU peso zero.

P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Recuperação do benchmark OpenMP8 — 2026-12-09T00:54:40-04:00

Tentativa inicial exit 1, IndexError no caminho do monitor /phase3_omp.py. Fallback OMP1 executa SS-25ps-5ff; preservar a execução. Retry montado em /opt/phase3_omp.py, CLI do container exit 0, manifesto 5847841925b977b8cc994f87637037bcfab9664cfbb629ff05ace8c2490439e0, monitor a88eafaba02e43d03c18eeceb2726ec51f85c2368c155bb7d8d5fd613aa16a64. Próximo tick após OMP1 selecionará benchmark corrigido. Grade qualificada excluirá casos OMP1 já selados e verificados. Equivalência elétrica e ganho pendentes. GPU peso oficial zero. P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Atualização 2026-12-09T01:05:11-04:00 — campanha v7 exclusiva

Encerramento v6 autorizado pelo usuário: novos jobs CPU/GPU v6 desativados no supervisor M1, preservando runners, 27 auditorias locais e evidências M2 ({'PASS': 6, 'FAIL': 7, 'INCONCLUSIVE': 2, 'PENDING': 369}, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed). Campanha exclusiva v7 PEX ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9; M1 SS revisado ativo, sem interromper PID 3159962; M2 aguarda fronteira/ack automático (heartbeat 2026-12-09T00:58:28-04:00 RUNNING_DATA_QUEUE, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed); sete TT reservados no handoff, nenhuma duplicidade. GPU v6 retirada, comparador v7 pendente, peso 0. Supervisor verificado por py_compile e 3/3 checks offline de seleção e bloqueio de fallback.

## Atualização 2026-12-09T01:08:18-04:00 — diagnóstico GPU v7

Política v7 exclusiva reiterada pelo usuário: cancelar todos os casos v6 ainda pendentes após drenar o único caso M2 ativo, sem apagar evidências nem alterar os recibos históricos. M2 heartbeat 2026-12-09T01:03:33-04:00 RUNNING_DATA_QUEUE, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed; última contagem v6 auditada {'PASS': 6, 'FAIL': 7, 'INCONCLUSIVE': 2, 'PENDING': 369}, cancelamento final após fronteira e confirmação da migração. Comparador diagnóstico v7 SS-50ps-10ff preparado: dois decks idênticos derivados do piloto selado, somente horizonte reduzido a 2 ns; KLU e cuDSS no mesmo binário e imagem, 319 modelos conferidos no container, dependências verificadas, preflight 37f72632d7d2d2a5f5bd2143974dde4209a36d2fd5e9617964be3d6378d03b2f, ambiente f03aec579d170a632d8c1bcd32ee7cdad84458ca84c86090638fb0b7f7b8d64b. Peso oficial GPU 0; comparação ainda não executada. Integração automática ao supervisor não executada: chamada bloqueada pela plataforma; CPU v7 permanece ativa e coleta M2 automática.


## Checkpoint — 2026-12-09T01:18:18-04:00 — migração M2 e diagnóstico GPU v7

M2 migração v7 confirmada: último recibo v6 TT/DATA1_fall_setup_-1000ps FAIL SHA256 ac7c1e7c0bf940d4587d58e6745d2928b23d31adf91be748c1ba9c88aad96889, commit db84e39083120bd8df10c16dae20ec08a6aaff46, reauditoria e ack 01:13:04; 6 PASS, 8 FAIL, 2 INCONCLUSIVE preservados, 368/384 cancelados para agendamento. Handoff 6a15ca0768da3c2ffd638df7191d78f697877bcb, alocação SHA256 b67c20b59960cab5cc5546a7f61fc36baa5211e9967848602854d001f0a021e9, heartbeat 01:13:43 RUNNING_V7_TT, PID 19893, sete TT alocados; coleta confirmou árvores históricas no novo SHA às 01:17:18. M1 SS-25ps-5ff revisado OMP1 PID 3159962 às 01:17:41, 24m16s, CPU 99,5%, RSS 1721752 KiB, lock EDA e scheduler mantidos. GPU v7: integração do comparador startup ao supervisor concluída nesta rodada, py_compile e 3/3 testes de elegibilidade/despacho sem EDA/duplicidade PASS. Preflight SHA256 37f72632d7d2d2a5f5bd2143974dde4209a36d2fd5e9617964be3d6378d03b2f, ambiente f03aec579d170a632d8c1bcd32ee7cdad84458ca84c86090638fb0b7f7b8d64b, 319 modelos. Após decisão OMP8, um par diagnóstico 2 ns pode ser selecionado sob lock exclusivo; não houve execução GPU nesta rodada, peso zero. Próximos: selar SS atual, benchmark OMP8, continuar grade SS/FF e coletar TT M2; diagnóstico GPU após benchmark, sem promoção. Sem commit/push das alterações M1.

P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.
