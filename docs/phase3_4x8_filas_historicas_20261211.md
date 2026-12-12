# Filas históricas 4×8 preservadas em 11/12/2026

Este conteúdo foi movido integralmente das seções 1–7 do plano distribuído. É histórico, majoritariamente v6, e não autoriza retomar filas encerradas. Consulte o [plano vigente](phase3_4x8_plano_distribuido.md).

## 1. Identidade e responsabilidades

| | Máquina 1 — principal | Máquina 2 — worker2 |
|---|---|---|
| Host | DESKTOP-FQDJ09B | DESKTOP-P4UHIV5 (identidade informada no terminal do usuário) |
| Checkout | `~/projetos/ueletronica/projeto-sram` | `~/projetos/ueletronica/projeto-sram-worker2` |
| Branch | `integration/phase3-danilo-ss` | `integration/phase3-4x8-worker2` |
| Container EDA | `sram-xschem` | `sram-xschem-worker2`, montagem /work própria |
| Responsabilidade | ADDR leitura, recuperação nominal SS, PVT/carga/slew, revisão elétrica, integração e fechamento | ADDR escrita, DATA escrita, constraints CSb/OEb/WEb, pilotos e refinamentos autorizados |
| Intercâmbio | preservar worktree histórico `../sram4x8-worker2-git-0coI27` (divergente) e coleta `../sram4x8-worker2-collect-36762b87`; próxima coleta em worktree detached no SHA remoto vigente (atual `8c95d8e8`) | commits de evidência na branch worker2 |
| Estado Git observado | HEAD `16ebe15587c7203bae37c6047e724b6b64dc13d5`; M1-01/02/03 provisoriamente concluídas; 3/15 PVT auditados, quarto ativo (25094); startup CUDA/CPU PASS diagnóstico, GPU mais lenta | Remoto `8c95d8e81eb350a8e389140878e5c3a0018a13d0`; dez diagnósticos reauditorados; 6/384 oficiais, 378 pendentes; fila de revisão concluída, estado vivo não observado |

A máquina 1 coordena o plano e integra resultados. A máquina 2 é proprietária dos 384 casos selados; nunca executar o mesmo caso na principal enquanto estiver atribuído a ela. Só transferir um lote mediante checkpoint que declare a nova propriedade e confirme parada/estado do job anterior. Uma simulação EDA pesada por host, com o lock existente; os hosts independentes podem executar simultaneamente. Auditorias offline podem coexistir se os recursos permitirem.

**Identidade congelada 4×8 v6:**
- GDS SHA256 `315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37`.
- PEX SHA256 `a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f`.
- Binding SHA256 `3b6f7205476b79d02754ba081a7d2eb2ef9d372670daf26067d3d0cb5745e76d`.
- 1785 MOS, 16 portas, DRC 0 e LVS único. PEX e vistas candidatas auditadas. Preservar baseline e fases 1/2.
- Piloto nominal TT/SS/FF, 1,8 V, 27 °C, CLK 20 ns/50%, slew 50 ps, 10 fF/bit; 50 MHz exercitado. Domínio de qualificação B, limites numéricos e Fmax ainda não aprovados/comprovados.
- Manifesto worker2 SHA256 `4a9c942546b4713bcc22e51e7b389c67c2221bd750f3b5ba8281d1c90b9a93aa`, 2328 inputs, 780 blobs únicos, 384 casos, ngspice 44.2 e 319 modelos verificados por corner. Alterar a identidade física ou inputs pinados exige uma nova campanha versionada e nova divisão; nunca sobrescrever resultados.

## 2. Retomada de toda sessão

1. Identificar hostname, cwd, branch/HEAD, status, refs remotas e worktree. Ler este plano e os documentos obrigatórios listados na seção 9. Na máquina 2 usar a versão canônica via Git quando publicada; se estiver offline, usar o snapshot local e declarar a data/limitação.
2. Conferir RAM, swap, disco, processos Docker e host, PID/runner, diretório do caso, locks, status/recibos/ondas. Usar `ps`, `lslocks`, `docker ps`, logs e artefatos; um status RUNNING histórico não prova job ativo. Não iniciar job duplicado nem parar serviços alheios.
3. Consultar os recibos da worker2 e o último relatório da fila principal. Confirmar código de saída, identidade e hashes. Distinguir PREPARED, RUNNING observado, PASS, FAIL elétrico, INCONCLUSIVE, revisão necessária, publicado e importado/reauditado.
4. Se houver job ativo, manter e acompanhar; aproveitar tempo para auditoria offline, preparação ou integração autorizada. Se estiver parado, identificar o primeiro item elegível da seção 4 ou 5, recuperar apenas tentativas incompletas com causa esclarecida e destino novo, e executar a próxima etapa usando os runners do repositório e locks.
5. Ao fechar cada rodada (resultado, erro, nova fila, mudança de propriedade ou fim de sessão), atualizar este plano conforme seção 8 e os cinco históricos pertinentes. Prosseguir até o critério de encerramento ou um bloqueio concreto; registrar o bloqueio e a ação necessária. Nunca atribuir PASS a ausência de dados.

Uma nova sessão aberta no repositório carrega `AGENTS.md`, que aponta para este plano. Isso orienta a retomada quando a sessão é iniciada; não cria um processo que abre sessões ou executa Codex automaticamente.

## 3. O que já foi feito (evidência reaproveitável)

Reauditoria de Leonardo: [relatório de 08/12/2026](phase3_leonardo_reaudit_20261208.md). A 8×8 coordenada passou na reanálise offline nominal e constitui candidato M3. O compacto 4×8 v7 permanece segregado da v6; recuperar os pacotes restantes e validar as hipóteses de controle/DATA na identidade oficial antes de promover resultados. A GPU segue com peso zero até equivalência e ganho de desempenho.

| Frente | Resultado | Limite de aceite |
|---|---|---|
| P0–P4 / revisão física e função nominal | baseline v6 preservada, DRC0/LVS único/PEX, GDS/LEF/Verilog candidatos; integrado 18/18 ciclos e 72/72 lanes de leitura por corner, seis escritas | P4 tecnicamente encerrado; reprodução P1 e aceite P3 da equipe pendentes |
| ADDR leitura legado | 42 observações históricas; seis arcos refinados e reauditorados | 6/6 BRACKETED_PROVISIONAL, resolução ≤250 ps |
| ADDR matriz v2/v3 | 36/36 exits 0; reauditoria 18 PASS (+3000 ps), 18 FAIL (-1000 ps), 18 arcos TT/SS/FF | 18/18 brackets provisórios de 250 ps concluídos pela v4 |
| ADDR refinamento rodada inicial | 18 PASS a +1000 ps; 56 auditorias OpenMP v4 (2 validações +1000 ps e 54 pontos de bisseção) | 18/18 brackets provisórios com largura 250 ps |
| Controles vivos | tDIS/tEN parciais, métricas exportadas em 1315 observações, 979 valores e 336 ausências | três tEN SS nominais preparados, diagnóstico com clock baixo estendido não substitui nominal |
| Potência nominal | P_IDLE TT/SS/FF 139,866/141,944/138,792 µW; P_STATIC 0,214/0,234/0,451 µW; energia read/write disponível | domínio e método a aprovar, cobertura de grade pendente |
| SNM extraído | Hold TT/SS/FF 690,561/708,021/670,959 mV; Read 414,349/432,427/389,089 mV; 240 mismatch válidas por modo | recorte bitcell central clamped e escopo de variação a aprovar |
| Qualificação B | auditores público/interno/ownership, adaptadores semânticos e inventário nominal (128 medidas por corner) | fontes/limites incompletos; INCONCLUSIVE preservado |
| Liberty | piloto 4×8 v2 lido por OpenSTA TT/SS/FF | experimental; tabelas finais, arcos e validação independente pendentes |
| P10 | inventário de 22 requisitos e 140 fontes verificadas; cinco arquivos físicos recuperados por hash | pacote final, reprodução e aceite pendentes |
| Worker2 | ambiente e manifesto verificados; fila diagnóstica publicada em `c35b735f`; diagnóstico ADDR v2 preparado e validado na M2 | 6/384 publicados, importados e reauditorados; 1 PASS DATA, 1 FAIL DATA, 2 ADDR INCONCLUSIVE por ownership e 2 CSb FAIL; 378 sem recibo; 5/5 diagnósticos PASS publicados e coletados com reauditoria independente; estado vivo M2 desconhecido |

Referências rastreáveis: `build/phase3/phase3_4x8_delivery_inventory_20261205_0131.json` (SHA `2006b6e4b9bd98c148adcbcbfd83310e2a3f7d458ecf8bff0e85d20d00914da7`); `build/phase3/p5_b_nominal_source_inventory_20261205_1034.json` (SHA `14bceb78f59e9bdec21b28fbe4c6a68f0cc161d4676e1dd79c81af334bdd24db`); `build/phase3/p5_coverage_snapshot_20261205_1309.json`; relatórios em `build/phase3/p5_addr_matrix_reaudit_20261205/`. Vários arquivos build são ignorados pelo Git: presença local não garante presença no outro host; transportar evidências explicitamente, com manifesto/hashes, sem adicionar locks ou toda a pasta build indiscriminadamente.

## 4. Fila máquina 1 — sequência e dependências

| ID | Atividade | Feito / pendente no checkpoint | Próxima ação e condição de saída |
|---|---|---|---|
| M1-01 | Bisseção ADDR leitura | 18/18 BRACKETED_PROVISIONAL; 56 auditorias v4, equivalência TT/SS/FF validada | concluído no escopo provisório de 250 ps; preservar evidência e integrar P5 |
| M1-02 | Refinamento legado ADDR0 | 6/6 BRACKETED_PROVISIONAL, sessão 53565 exit 0 | concluído no escopo provisório; preservar relatório e evidência |
| M1-03 | tEN nominal SS | CSb/OEb/WEb SS 16/16 tDIS/tEN e ownership por controle, auditadas | concluído no escopo nominal; integrar P5 |
| M1-04 | PVT | 15/15 executados e auditados; há FAIL/INCONCLUSIVE | investigar falhas de captura de escrita e ciclos internos inconclusivos; completar grade do domínio aprovado |
| M1-05 | Carga e slew | 12/12 executados e auditados, com PASS e INCONCLUSIVO | revisar inconclusivos e definir cobertura complementar do domínio aprovado |
| M1-06 | Revisão interna e ownership | nominal interno TT 15/18, SS 18/18, FF 9/18; ownership TT 17/18, SS 18/18, FF 16/18 | 3 eventos/14 lanes reconciliados com P4; diagnóstico de 216 lanes concluído; 3 preflights de corrente sense preparados; auditor de corrente validado nas ondas históricas; replay FF/TT/SS na fila automática; revisão B pendente |
| M1-07 | Integrar worker2 | 6/384 oficiais reauditorados; gate DATA e ADDR revisado publicado; M2 declara 7/384, um recibo local ainda não publicado | recuperar Git M2, coletar recibo e continuar filas elegíveis; preservar manifesto original |
| M1-08 | SNM/energia/timing e gate B | dados nominais e adaptadores parciais | aprovar escopo/domínio com equipe, completar fontes de tACCESS, propagação interna, arcos, quiet power, setup/hold e grade |
| M1-09 | Liberty e STA | piloto experimental | gerar Liberty final a partir das métricas aprovadas, reproduzir, ler em STA e confrontar SPICE em grade e interpolação independente |
| M1-10 | P10 e fechamento | inventário parcial | pacote final, reprodução por outro integrante, aceite das quatro entregas P5, revisão dos 22 requisitos e signoff formal da 4×8 |

**Registro histórico (2026-12-06T15:54:14-04:00):** M1-01 e M1-02 encerradas provisoriamente. Sessão 53565 exit 0; relatório `build/phase3/p5_addr_matrix_reaudit_20261205/legacy_refinement_1796580130816665642.json` SHA256 `cfe8d5eb9bd0ccb7580966ce484ebe70d8a63d30bb321c8b1b357630890659ac`, 42 observações legadas, 6/6 arcos BRACKETED_PROVISIONAL, resolução ≤250 ps. TT/0/rise/setup: [-437.5, -250] ps; TT/0/fall/hold: [250, 437.5] ps; SS/0/rise/setup: [-625, -437.5] ps; SS/0/fall/hold: [437.5, 625] ps; FF/0/rise/setup: [-437.5, -250] ps; FF/0/fall/hold: [250, 437.5] ps. Inspeção às 15h53 sem ngspice nem locks EDA/campanha correspondentes em lslocks; RAM disponível 7,9 GiB, swap 1,2/4 GiB. Próximo M1-03 (três tEN SS nominais, preflights preparados), seguido de M1-04 e M1-05. Revalidar CLI, hashes, processos e locks antes de iniciar.

**Registro histórico M1-01/M1-02 às 11h17:** M1-01 exit 0, relatório formal `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_v4_1796552097186378013.json` SHA256 `2687caef53b959a655a7a1ca9c54b49dc6688c6d9ad5b9479d39aba2619f3f86`, 18/18 brackets de 250 ps. TT/FF setup [−500,−250], hold [+250,+500]; SS ADDR1 rise setup [−750,−500], outros setup [−500,−250], holds [+500,+750] ps. M1-02 iniciada na sessão 53565, primeiro TT setup −625 ps, runner 2943382 e ngspice 2944379, locks das duas campanhas e EDA mantidos. O runner legado foi corrigido para consultar o planner v4. Relatório inicial `legacy_refinement_1796570180730102815.json` SHA256 `054bd25a3c20c53d8ee85b8bfc99810131528519c985106c7bc6e7bb8e503b8a`, seis arcos AWAITING_OBSERVATIONS.

**Registro histórico às 00h50 de 06/12:** fila M1-01 v4 ativa, runner 1577249 e ngspice PID 2072510, caso SS/ADDR1_fall_setup_-500ps/openmp8_v4, 15m44s, CPU 351%, RSS 1645192 KiB, 8 threads, lock EDA mantido na inspeção anterior. RAM disponível 6,8 GiB, swap usada 1,1/4 GiB. Auditoria offline concluída às 00h48:10, exit 0, 29/29 audits com exits e hashes verificados, sem erros (15 PASS, 14 FAIL): 18 em 0 ps (9 PASS, 9 FAIL), 9 em ±500 ps (4 PASS, 5 FAIL), 2 em +1000 ps SS/FF PASS. Inventário às 00h50 ainda com 29 audits. Os 9 brackets de 500 ps e 9 de 1000 ps são inferências provisórias; o relatório formal vigente `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_v4_1796524665845760189.json`, SHA256 `79d4badce884246b99ac878d52e71012a62af29698a35be76a61b1c0af364601`, registra 18 REFINEMENT_REQUIRED na rodada de 0 ps. Aguardar a próxima reauditoria formal e preservar a execução existente. Às 00h52:00, SS ADDR1 fall setup −500 ps concluído com exit 0, FAIL elétrico e hashes preflight/onda/log conferidos; audit SHA256 `7f0eeeaabd7ef316ec836cc8f0acab856a8a45a8d79e6c283e6845d1cd856eae`. Total 30/30 resultados auditados (15 PASS, 15 FAIL), 10 pontos ±500 ps (4 PASS, 6 FAIL), 10 brackets de 500 ps e 8 de 1000 ps inferidos, nenhum ≤250 ps. Novo ngspice PID 2094746 em SS/ADDR1_rise_hold_+500ps/openmp8_v4, observado com 1 thread na inicialização, CPU 97,4%, RSS 1362408 KiB; a contagem de threads no transiente ainda deve ser reconfirmada. Fila v4 mantida. Se a fila parar, inspecionar recibos, tentativas e locks e retomar com:

```bash
./tools/sram-eda python3 -u tools/phase3_p5_addr_refinement_queue_v4.py \
  build/phase3/p5_addr_matrix_20261203_v2 \
  build/phase3/p5_addr_refinement_20261205 \
  build/phase3/p5_addr_matrix_reaudit_20261205 --resolution-ps 250 --timeout-s 14400
```

Executar apenas com fila e lock livres e após auditoria do estado anterior. Para M1-02 a M1-05 consultar os runners `phase3_p5_addr_legacy_refinement.py`, `phase3_p5_control_nominal_recovery.py`, `phase3_p5_control_pilot.py`, `phase3_p5_pvt_sweep.py`, `phase3_p5_load_sweep.py`, `phase3_p5_clock_slew_sweep.py` e auditores correspondentes; confirmar CLI, manifestos e destinos antes de lançar. As 27 simulações PVT/carga/slew foram executadas e auditadas; as três recuperações SS de CSb/OEb/WEb foram auditadas. Consultar checkpoints mais recentes para os veredictos. Trabalhos offline M1-06–08 podem avançar enquanto o EDA estiver ocupado, respeitando recursos.

### 4.1. Aceleração OpenMP e retomada M1-01

A M1 possui Ryzen 7 5800H (8 núcleos físicos/16 lógicos) e RTX 3060 Laptop de 6 GiB detectada no host. O container EDA oficial mantém ngspice 44.2/KLU/libgomp e OpenMP na CPU. CUDA foi configurado e testado em ambiente isolado (seção 4.2). A fila M1-01 já terminou; as instruções históricas de retomada só se aplicam a divergências comprovadas.

- Benchmark isolado `tools/phase3_p5_addr_openmp_benchmark.py`, SHA256 `cc1ba0f92227187ca3a787999f99df8932dedefbc6814495b3c5947c25a06e2e`, em `build/phase3/p5_addr_openmp_benchmark_20261205`. TT ADDR0 fall setup +1000 ps, 8 threads, exit 0, PASS diagnóstico, horizonte 161,45 ns, 9.775 amostras e onda byte a byte idêntica à histórica. Tempo 832,050 s contra 980,339 s históricos (15,13% de redução; comparação histórica, sem ensaio contemporâneo).
- A fila v4 validou SS/FF representativos a +1000 ps com ondas idênticas byte a byte às originais e PASS, 821,091 s e 728,025 s. A fila OpenMP de oito threads encerrou com exit 0 e 18/18 brackets de 250 ps. Preservar os resultados originais e os novos destinos `openmp8_v4`.
- Acompanhar `build/phase3/p5_addr_refinement_20261205/.campaign.lock` e `build/phase3/.eco_simulator.lock`, PID, logs, recursos, exit e hashes. Concluir os 18 brackets com resolução ≤250 ps ou registrar fronteira inconclusiva. Usar v3 serial somente se equivalência ou ganho da v4 deixarem de ser sustentados pelas evidências, com reconciliação das tentativas e locks antes de retomar.
- O comando histórico de verificação offline do benchmark é `./tools/sram-eda python3 tools/phase3_p5_addr_openmp_benchmark.py check`. As variantes 1/2/4 threads permanecem disponíveis se uma comparação adicional for necessária; a variante 8 já foi concluída e seu destino deve ser preservado. Não repetir o benchmark de oito threads no mesmo destino.

### 4.2. Aceleração GPU — continuidade experimental

- Ambiente isolado `build/phase3/gpu_experiment_20261206`, builder `sram-cuspice-experiment:cuda12.5`, CUDA 12.5.1, RTX 3060 Laptop 6 GiB SM86, WSL `/dev/dxg`. CUSPICE+5/ngspice 27 compilado e instalado; cuSPARSE modernizado para FP64 CSR SpMV. Teste direto GPU exit 0, vetor `[52, 48.5]`, erro zero. Transiente RC exit 0, 2069 amostras GPU e 2020 CPU; erro máximo saída 0,000429868 V, RMS 1,9694e-5 V após interpolação. Recibo `build/phase3/gpu_experiment_20261206/cuda12_diagnostic_receipt.json` SHA256 `eaa7887f4c7785ea0621edceffa8d7e9a633a31a0f5383920b76f95f5f3bf597`.
- Bloqueio: inversor com PDK SKY130A TT original passa no ngspice 44.2 CPU, CUSPICE retorna exit 1 e 142 erros de parser mesmo com `-n`. BSIM4.5 é encaminhado à versão 5 sem CUDA (`has_cuda=0`); o backend existente acelera a versão 7. Exportações `listing` truncaram linhas (477 avisos). Preservar PDK e modelo originais; não forçar versão BSIM ou usar deck truncado. Startup SRAM GPU de 2 ns validado com ngspice 44.2/cuDSS ALG_1; qualificação funcional e ganho de desempenho ainda pendentes.
- Backend moderno em funcionamento nos smokes: ngspice 44.2 + cuDSS FP64, 319 modelos congelados verificados, RC e inversores TT/SS aprovados (recibo `ngspice44-gpu/smoke-receipt.json`). Modo shadow/GPU ainda executa KLU em paralelo para comparação; GPU aplica a solução cuDSS, avaliação MOS continua CPU. Startup macro 4×8 de 2 ns com ALG_1 auditado (844 solves, 46 vetores, grade idêntica; CPU 186,88 s, GPU shadow 375,52 s). Refatoração reduziu o tempo do startup com comparação KLU para 252,02 s (sessão 56655, PASS). O modo residual encerrou na 20ª resolução (sessão 3997, exit 94). O checkpoint de 19h23 detalha o diagnóstico pendente. Caso funcional CSb SS 166,95 ns preparado. Próximos: função/timing/ownership e benchmark sem KLU redundante após validação. Manter CPU oficial e uma EDA pesada por host. Sem promoção até equivalência e ganho comprovados.

## 5. Fila máquina 2 — sequência e dependências

| ID | Atividade | Casos preparados | Publicados | Ação |
|---|---|---:|---:|---|
| M2-00 | Preflight Docker, imagem, 319 modelos/corner e inputs | 384 | 6 recibos comprovam execução | validar estado vivo e recursos quando acessível |
| M2-01 | Pilotos TT ±1000 ps (um par por família) | 6, incluídos abaixo | 1 PASS, 3 FAIL, 2 INCONCLUSIVE | 10 diagnósticos reauditorados; ADDR1 +1000 PASS, −1000 FAIL, CSb +1250 PASS; revisão versionada pendente e gate original bloqueado |
| M2-02 | ADDR escrita | 48 (24 arcos) | 2 INCONCLUSIVE | readbacks das 4 linhas, exclusividade WL, captura, ownership |
| M2-03 | DATA escrita | 192 (96 arcos) | 1 PASS, 1 FAIL | todas as 8 lanes, rise/fall, setup/hold e readback das 4 linhas |
| M2-04 | CSb/OEb/WEb constraints | 144 (72 arcos) | 2 FAIL | leitura/escrita, controles capturados/vivos, drive/release e retenção; revisar fixture de escrita após pilotos ADDR (72 decks compartilham handoff) |
| M2-05 | Refinamentos de brackets | a dimensionar após os pares | 0 | somente com âncoras válidas; manifestos novos e escopo coordenado pela M1 |
| M2-06 | Reprodução independente | a definir | 0 | reproduzir amostras representativas do pacote final quando M1 liberar |

Total selado = 384, dos quais 6 são pilotos; os 384 representam âncoras, não caracterização final. Os dois erros históricos de Docker top foram corrigidos em `675bcbd9` (PID no cabeçalho) e `69678e80` (serviços inativos/restarting); não repetir tentativa parcial ou parar AutoBike. A publicação do último fix foi confirmada no remoto; o primeiro piloto corrigido foi publicado em 6fdf0256 e coletado; processos atuais da máquina 2 não foram observados.

### 5.1. Fila diagnóstica M2 e publicação automática

Código publicado na branch worker2 em `c35b735f4482468e344ed55056d0b649c722064f` (`feat(sram): automate worker2 diagnostic queue`), após `0efc1475` (precharge). Instalação e execução comprovadas pelos cinco commits automáticos ac4558a0, f0b16502, 45f8e928, dc5a1666, 36762b87. Última evidência direta do host M2 fornecida pelo usuário às 01h02:26: ngspice PID 241912, uma thread, CPU 99,9%, RSS 1641584 KiB. Sem acesso vivo posterior; os recibos provam conclusão da fila diagnóstica, não processos atuais.

| Ordem | Job diagnóstico | Estado comprovado | Próxima ação |
|---|---|---|---|
| 1 | `addr-existing` | PASS_DIAGNOSTIC, 2636,626 s (mtime aproximado) | coletado, witness 8/8; preparar par negativo versionado |
| 2 | `csb-setup2000` | PASS_DIAGNOSTIC, 2643,887 s | coletado; avaliar âncora positiva +2000 ps em campanha revisada |
| 3 | `addr-omp1` | PASS_DIAGNOSTIC, 2632,663 s | referência uma thread |
| 4 | `addr-omp4` | PASS_DIAGNOSTIC, 2539,142 s | onda/status/witness idênticos; 1,037×, redução de 3,55% |
| 5 | `addr-omp8` | PASS_DIAGNOSTIC, 2658,687 s | onda/status/witness idênticos; 0,990×, ligeiramente mais lento |

Runners `tools/phase3_worker2_queue.py` (SHA256 `053260c0ff0a8b35fe4f6ebffe7d7b0f9d8bdea5a5ca88db69f0bb00544c029d`) e `tools/phase3_worker2_diagnostic.py` (SHA256 `13170df7e0973adb67fe6cf1b750b0f6ed7a14f0ae5353001a329ca40900bfa2`). Testes locais de preparação, validação e empacotamento/coleta, rejeição de adulterações, preservação do domínio selado, escopo de commit e retry de push concluídos; closure PDK simulada nos testes offline. A execução real e os cinco recibos foram comprovados. Benchmark de quatro threads apresenta ganho modesto em uma única medição; oito threads não melhoraram o tempo. Manter referência serial até decisão de versão de campanha.

Cada job concluído é reauditorado, empacotado com recibo, hashes e chunks ≤32 MiB, registrado no ledger `exchange/phase3-4x8-worker2/diagnostics`, commitado em escopo explícito e enviado automaticamente ao remoto. Falha de publicação pode ser retomada sem repetir a simulação ou duplicar commit. Manter uma EDA pesada por host e não editar, fazer pull ou commit concorrente com a fila.

Na máquina 2, após confirmar que o job manual terminou e nenhum EDA/fila está ativo, atualizar e iniciar:

```bash
cd ~/projetos/ueletronica/projeto-sram-worker2
git pull --ff-only origin integration/phase3-4x8-worker2
python3 tools/phase3_worker2.py check
python3 tools/phase3_worker2_queue.py run
```

Em outro terminal na M2, para acompanhamento da fila instalada:

```bash
cd ~/projetos/ueletronica/projeto-sram-worker2
watch -n 5 python3 tools/phase3_worker2_queue.py status
```

### 5.2. Recuperação dos pilotos — resultados publicados

Runners publicados em `db61fe26`; execução M2 comprovada pelo terminal enviado e pela ref remota `dede983d6d1b6e2d1a224f48fb7399a97b43cefc`. Os dois jobs terminaram e publicaram automaticamente. A fila de recuperação retornou ao prompt; confirmar processos e locks antes de nova execução.

| Job | Commit | Resultado | Duração monotônica (s) | SHA256 recibo |
|---|---|---|---:|---|
| addr-negative-precharge | `3751179b` | FAIL_DIAGNOSTIC | 2633,781 | `502e86944e0d93c00a95d8136f8c915ae560b34e5c99becde2e72d36865b06c8` |
| csb-setup1500 | `dede983d` | PASS_DIAGNOSTIC | 2656,741 | `64fc94d6fc0b8b446f842ff784f7c6b0b62d5aba7911e168df2941b6a6ae41bf` |

Ledger `exchange/phase3-4x8-worker2/pilot_recovery_20261206/progress.md`. Coleta M1 já concluída em worktree detached `../sram4x8-worker2-collect-dede983d`; sessão 36468 exit 0, ambos recibos e auditorias independentes conferidos (checkpoint 16h29). Próxima ação: definir novo piloto/refinamento elegível, mantendo propriedade M2 e manifesto oficial. Não reexecutar os dois jobs já publicados.

A fila oficial continua bloqueada até revisão dos pilotos (três âncoras positivas PASS e nenhum INCONCLUSIVE). Os diagnósticos não contam entre os 384 casos selados. Após corrigir/revalidar os pilotos em campanha autorizada e liberar o gate, retomar a fila oficial com `python3 tools/phase3_worker2.py run`, que publica cada caso em commit próprio. Preservar recibos oficiais e critérios originais.

Na máquina 1, com recursos suficientes para auditoria offline, coletar evidências publicadas pelo worktree dedicado:

```bash
cd ~/projetos/ueletronica/sram4x8-worker2-git-0coI27
git pull --ff-only origin integration/phase3-4x8-worker2
python3 tools/phase3_worker2_queue.py collect --target ~/projetos/ueletronica/projeto-sram
python3 tools/phase3_worker2.py collect --target ~/projetos/ueletronica/projeto-sram
```

A coleta valida entradas, recibos, partes, SHA256, arquivos esperados e reexecuta a auditoria sem ngspice. Não mergear a branch worker2 inteira na principal. Registrar separadamente diagnósticos e contagens oficiais por família. Se houver divergência de refs, preservar os recibos e resolver fast-forward sem force push. Coleta em 06/12: 5/5 diagnósticos reauditorados, exit 0, worktree detached no SHA 36762b87 para preservar o worktree histórico (ahead 1/behind 5). O primeiro collect interrompeu por SHA de preflight CSb (JSON semanticamente igual, deck idêntico); preservado preflight local SHA `b8c86a3d21c01442b5590a1199d56893cf84e52d408b3c2e9ec8b1dbafd6580e` em `build/phase3/worker2_collection_preflight_backups_20261206/csb-setup2000/`, adotado arquivo publicado SHA `4af03863864fd93a22c43a7c98c2bf0edc544552d545b4ccf9b20399e1c83eb6` após verificar arquivo/recibo e validação. Reexecução integral PASS. Nenhum novo recibo oficial. Não inferir estado vivo M2.

## 6. O que precisa ser refeito ou complementado

| Item | Motivo e recuperação |
|---|---|
| Observação ADDR v2 | janela original incompleta; 36 ondas já recuperadas pela reauditoria v3, não repetir as 36 simulações. Completar bisseções e reauditar novos pontos. |
| tEN SS | janela nominal anterior insuficiente; executar três estímulos corrigidos com clock nominal, sem promover valores de diagnóstico. |
| Margem WL80→SCLK20 | TT 24 e FF 72 lanes de leitura com gaps negativos no auditor suplementar (TT −51,34 a −43,75 ps; FF −107,17 a −17,71 ps). Diagnóstico tail/sampler de 216 lanes concluído; tail20 mantém 24 TT/72 FF gaps negativos e FF 9 deltas negativos; tail50 positivo em todas. Revisar início físico de regeneração e critério com equipe; complementar prova ou ECO formal se necessário. |
| Ownership | TT c2 bits 4/7; FF c2 bits 1/2/4/7 e c10 todos os bits sem witness de carga. Suplementos históricos P4 reconciliados por hashes e correspondência exata; relatório nominal 12h46, revisão B pendente; preservar INCONCLUSIVE bruto. |
| Escrita ADDR/DATA/controles | 6 pilotos oficiais preservados; diagnóstico positivo ADDR precharge PASS, negativo publicado FAIL_DIAGNOSTIC, CSb +1500/+2000 ps publicados PASS_DIAGNOSTIC. Coletar e reauditar os dois novos resultados; validar witness/fixture, readbacks e borda real; corrigir/revalidar pilotos antes da expansão oficial. |
| SNM e Monte Carlo | aprovar método, representatividade, modelo e domínio; reusar 240/240 por modo no escopo medido e complementar cobertura exigida, não reiniciar toda a campanha. |
| PVT, carga, slew e potência | executar grade preparada, completar grade aprovada, medir transições ausentes; não confundir valor ausente com zero. |
| Liberty e entrega | regenerar após métricas finais, validar em OpenSTA e SPICE independente; atualizar pacote P10 e reproduzir. |
| Alteração física eventual | se revisão exigir ECO 4×8, abrir candidato separado, DRC/LVS/PEX e regressão; revalidar dependências vinculadas à nova identidade e manter v6 congelada até aceite. |

## 7. Critérios de fechamento e caminho crítico

P5 deve entregar timing (tACCESS, CLK→DATA, propagação, setup/hold, tEN/tDIS), potência/energia, SNM Hold/Read/MC e Liberty qualificada. Usar perfil aprovado, tolerâncias e domínio declarados, com critérios funcionais, controles, ownership, cobertura e medidas; não inventar aceite ou limites. Conferir arcos por bit/polaridade/corner, grade slew/carga, dados estáveis, gaps e ausência de oposição. Evidências P1–P4 devem estar vinculadas à identidade física, com revisão independente e aceite P3.

O caminho crítico passa pelos brackets e PVT em M1, pela fila diagnóstica M2 (ADDR precharge, CSb e benchmark), pela revisão/correção dos pilotos e liberação do gate oficial, pelas 384 âncoras/refinamentos M2, pela coleta contínua e fechamento B, e por Liberty/STA/P10. As 384 âncoras e refinamentos adicionais demandam acompanhamento de duração e capacidade real; não há previsão de conclusão validada. Repriorizar lotes entre máquinas somente ao concluir a fila vigente, com propriedade e manifesto registrados. Marcos vigentes: M4 14/12/2026 e entrega final 19/12/2026, sujeitos ao estado técnico. O item de configurações adicionais do inventário fica fora do fechamento exclusivo 4×8 e deve ser retomado no plano geral.

Só declarar fechamento 4×8 após métricas completas e aceitas, evidências reproduzíveis, biblioteca aprovada, pacote P10 final e aceite explícito. Até lá manter os estados do cabeçalho. Não promover PASS de ferramenta ou piloto a signoff.

