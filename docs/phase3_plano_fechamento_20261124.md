# Fase 3 da SRAM 4×8 — plano de fechamento e expansão P6/D1

> **Retomada ativa SRAM 4×8 (duas máquinas):** [plano operacional distribuído](phase3_4x8_plano_distribuido.md). Ler primeiro a versão canônica e atualizar a cada rodada; o histórico abaixo permanece preservado. Checkpoint 2026-12-14T20:46:23-04:00.

## Consolidação vigente — 2026-12-14, 20:26 Manaus

- **Identidade e escopo:** `candidate_480_v7` (PEX SHA256 `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`), M1 `integration/phase3-danilo-ss` HEAD `084c7d70`; imagem EDA pinada por digest `921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8`, 319 modelos por caso. V6 encerrada, 368 não executados cancelados para agendamento. Fases 1/2 e evidências históricas preservadas.
- **A1:** 27/27 condições, 7.884 medidas, domínio nominal TT/SS/FF 1,8 V, 27 °C. OMP8 M1 qualificado 1,184×. GPU com peso oficial zero e equivalência inconclusiva.
- **A2 setup:** subida nominal DATA[7:0] SS e FF, 8/8 bits por corner delimitados em ≤50 ps. SS DATA0–3 offsets +281 PASS/+312 FAIL e DATA4–7 +180 PASS/+214 FAIL; FF DATA0–3 +156 PASS/+187 FAIL e DATA4–7 +117 PASS/+156 FAIL. Offsets programados, setup medido tem convenção de sinal própria. TT somente DATA0 +218 PASS/+250 FAIL. Falta cobertura restante TT, borda oposta, endereço, controles, slew, modos e interação setup/hold conforme G0.
- **A2 hold:** queda DATA0 SS +31,027303 FAIL/+62,027357 PASS (31,000054 ps); FF +93.028193 FAIL/+125.027843 PASS (31.999651 ps), reauditoria independente M1. SS DATA1 +250 ps PASS (250,028126 ps efetivos); âncora +0 ps observada em execução na M1 às 20:24, sem fronteira concluída. SS DATA2–7 preparados. M2 heartbeat 2026-12-14T20:21:54-04:00 em `RUNNING_V7_A2_FF_HOLD_BITS`, checkout `51471a48a73d993682350c515578a74fd5b8ab20`, PID 310471 observado às 20:21:54, 14 âncoras FF DATA1–7 +250/0 ps alocadas; sete manifestos com 70 candidatos adicionais preparados, ainda sem admissão. Coleta local 2026-12-14T20:21:22-04:00, SHA `51471a48a73d993682350c515578a74fd5b8ab20`. Ref remota de recibos coletados conferida às 20:25 ainda em `96016a97`; publicação da nova coleta não confirmada. Preservar recibos e repetir somente publicação pendente, sem repetir EDA.
- **A3:** TT/SS/FF high 8,5 ns/low 8 ns PASS em recibos diagnósticos. Não estabelece Fmax, pulso mínimo ou domínio qualificado. **A4/A6:** turnaround, startup e cobertura complementar pendentes.
- **A5/S1/S2:** estática 270–310 ns TT/SS/FF 0,073810/0,066968/0,342318 µW, deriva 4,954/6,235/1,025%; aceite de estabilidade, energia e capacitância pendentes. SNM 18/18 convergentes em malha 0,5 mV, diagnóstico; método e população Monte Carlo v7 N≥200 pendentes.
- **Fechamento:** G0/A0 contrato e identidade, completar A2/A3/A4/A5/A6/S1/S2, agregador B, Liberty v7, OpenSTA versus SPICE, P10 reprodução em checkout limpo e aceite formal. Marco 3 integral exige 8×8 (102/102 ciclos e 24/24 ownership auditados; caracterização pendente) e 32×8 (revalidar/corrigir leitura linha 31, esperado 0xDC, observado 0x37); 16×8 integra vistas do Marco 4. M4 de 14/12 e entrega de 19/12 em risco, sem ETA integral validada.
- **Estado de entrega:** P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Prioridade operacional: M1 hold SS por bit; M2 hold FF por bit; refinar até fronteiras válidas ≤50 ps, sem duplicar jobs e com uma EDA pesada por host. Consolidação documental local, sem nova simulação ou alocação nesta revisão.

## Consolidação histórica — 12/12/2026, 17h35 Manaus

- Identidade: `candidate_480_v7`, PEX SHA256 `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`. V6 arquivada; 368 casos não executados cancelados para agendamento. OMP8 M1 qualificado (1,184×).
- M1 (`DESKTOP-FQDJ09B`, `59657c9f`): A1 consolidada 27/27 condições, 7.884 medidas. A2 DATA0/rise/setup TT 218 PASS/250 FAIL (32 ps), SS 281 PASS/312 FAIL (31 ps); hold SS DATA0/fall +31 FAIL/+62 PASS (31,000054 ps de largura, valores efetivos 31,027303/62,027357 ps). A revisão do observador distinguiu FAIL elétrico de caso inconclusivo e preservou +2000/+250 ps PASS. Os limites são pilotos provisórios, não tabelas de todos os pinos.
- A3 M1: fila SS admitida com quatro combinações high/low 10/10, 8/10, 10/8 e 8/8 ns (50, 55,56, 55,56 e 62,5 MHz). 10/10 PASS em 1.401,741 s, exit 0, 319 modelos, sete gates verdadeiros (clock, ausência de IC artificial, endereço/modo/WL, protocolo, retenção, leituras e readback). Hashes de simulação, preflight, waveform e correntes reconferidos nesta consolidação. Controle negativo de clock ausente/múltiplo rejeitado; referência SS -1000 ps rejeitada por corrente DATA0 de 1.305,5 µA, sem relaxar limiares. Às 17:35, 8/10 em execução, ngspice PID 900092, supervisor PID 899879 com locks EDA/scheduler; progresso nativo ~93,23/275,5 ns (~33,8%), dois casos seguintes aguardando. Quatro timers ativos; RAM disponível ~6,8 GiB, disco 738 GiB livres; GPU 0%, 0/6144 MiB. A3 diagnóstico; Fmax/tHIGH/tLOW ainda não qualificados.
- M2 (`DESKTOP-P4UHIV5`): heartbeat 17:32:47, coletado 17:34:38, SHA `8a841ea7cc877d4d5166484a00fdfe25dc71dbe9`, `V7_A2_FF_COMPLETE`, EDA livre no heartbeat. Setup FF DATA0/rise +250 FAIL (setup efetivo -250,036264 ps, 1.775,055 s) e +125 PASS (-125,036403 ps, 1.775,958 s), ambos coletados e reauditorados na M1; largura 124.999861 ps. Próximo ponto proposto +187 ps, ainda sem nova alocação/publicação; refinar até ≤50 ps, preservar propriedade M2, validar fixture, observador e monotonicidade. Não é necessário reiniciar os casos concluídos.
- A5: estática estendida 270–310 ns TT/SS/FF 0,073810/0,066968/0,342318 µW, variação 4,954/6,235/1,025%; estabilidade e estados/capacitância/energia ainda sujeitos a aceite. SNM 18/18 convergentes, malha 0,5 mV, diagnóstico; população MC v7 N≥200 pendente. GPU RTX 3060 permanece opcional para pós-processamento validado; razão CPU/GPU 0,809×, equivalência inconclusiva, peso oficial zero.
- Próxima sequência: concluir/auditar A3 SS e avançar A2/A3/A4/A6 disjuntos; M2 refinar FF e receber próximos lotes; em paralelo reconciliar G0/A0, A5 e método SNM; completar S2, B, Liberty/OpenSTA comparada com SPICE, pacote P10 reproduzido em checkout limpo e aceite formal. Marco 3 integral requer 8×8 e 32×8: 8×8 102/102 ciclos e 24/24 ownership auditados, caracterização pendente; 32×8 verificar/corrigir leitura da linha 31 (esperado 0xDC, observado 0x37) antes da caracterização. 16×8 integra vistas do M4.
- P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Marcos 14/12 e 19/12 em risco técnico, sem ETA integral validada. Consolidação documental local; não inicia EDA adicional nem publica alocação.

[Plano operacional canônico e recibos](phase3_4x8_plano_distribuido.md)

## Revisão de 12/12/2026 às 00:33 Manaus — execução da Fase 3

A2 requer observador de hold capaz de distinguir captura errada de estímulo inválido. No piloto SS, +2000/+250 ps passaram. O próximo refinamento de setup FF pertence à M2. A5 requer tolerância de estabilidade aprovada. Após cobertura das famílias e homologação SNM/MC, validar a Liberty em OpenSTA e contra pontos SPICE independentes.

M1 em `59657c9f`, timers ativos e fila sem caso elegível. M2 em `278ba24f` segundo heartbeat de 00:29:36, aguardando alocação. GPU RTX 3060 ociosa na M1, pós-processamento proposto e peso elétrico zero. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. [Despacho e critérios de conclusão](phase3_4x8_plano_distribuido.md)

## Rodada 2026-12-11T16:35:11-04:00 — piloto Hold v7 SS 2/2 PASS diagnóstico

- M1 `DESKTOP-FQDJ09B`, `integration/phase3-danilo-ss`, HEAD `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`. Casos `SS-DATA0-fall-hold-+2000ps` e `+250ps` concluídos com ngspice returncode 0, 319 modelos por caso, horizonte 305,5 ns e auditoria `PASS`. Hold efetivo 2000,027613 ps e 250,027419 ps; preflight/recibo/onda conferidos. Observações SHA256 `9b9c867eb18e2b9e4a4247f2b06f038ae779e697608cf844e1e339cd2e464b59` e `10053482abbf0fa87cb2ec5dbfb1bb907e85854ae1e20db87841af4be886807a`. Recibos em `build/phase3/v7_a2_data0_hold_ss_20261211/`.
- Acompanhador executou +250 ps apenas após PASS da âncora +2000 ps; `followup-status.json` registra `FOLLOWUP_EXIT` retorno 0. Às 16:34 Manaus sem ngspice nem lock EDA ocupado. Os dois PASS provam somente esses estímulos diagnósticos; nenhum FAIL válido foi observado, então limite de hold está censurado e tH_DIN público permanece `NOT_CHARACTERIZED`. Próximo: revisar observador e controles negativos, preparar pontos mais próximos da borda com busca limitada e definir resolução/critério; expandir bits/pinos/corners conforme G0.
- M2 último heartbeat 04:03:07, antigo; estado vivo não confirmado. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Evidência local, sem commit/push.

## Rodada 2026-12-11T15:34:40-04:00 — piloto Hold v7 SS admitido e em execução

- M1 `DESKTOP-FQDJ09B`, branch `integration/phase3-danilo-ss`, HEAD `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`; sem pausa, EDA livre antes da admissão. Novo piloto isolado `tools/phase3_4x8_v7_hold_pilot.py`, observador `tools/phase3_4x8_v7_hold_observer.py` e fila `tools/phase3_4x8_v7_hold_queue.py`. Manifesto `build/phase3/v7_a2_data0_hold_ss_20261211/manifest.json` SHA256 `c941a9157da56152e17e5f9aaa93179d3c58e5e61e695f6db007dc77e214d483`; admissão SHA256 `5b26bdf850769b6c5c091ca9644bf2868b5fa6f25ce342b7baba45cfea954421`. Dois decks (+2000/+250 ps) preparados com PEX v7, fonte SS 50 ps/10 fF e 319 modelos verificados por caso; regressão de referência PASS.
- Caso seguro `SS-DATA0-fall-hold-+2000ps` iniciado serialmente às 15:34 Manaus; runner PID 396413, ngspice PID 396480 e lock `build/phase3/.eco_simulator.lock` observado. A fila preserva tentativa e exige auditoria PASS no ponto seguro antes de +250 ps. Não há resultado elétrico ainda. Este piloto é diagnóstico; não caracteriza sozinho tH_DIN nem demais bits/pinos/corners. Continuar acompanhando até recibo e, se PASS, executar +250 ps sob o mesmo lock exclusivo após confirmar fila livre.
- A5 estendida TT/SS/FF 3/3 `MEASURED` permanece diagnóstica. M2 sem estado vivo confirmado. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`; alterações locais sem commit/push.

## Rodada 2026-12-11T14:41:23-04:00 — A5 estendida 3/3 auditada

- M1 `DESKTOP-FQDJ09B`, `integration/phase3-danilo-ss` em `59657c9f`: TT/SS/FF v7 A5 estendida concluídos com returncode 0, 319 modelos verificados por caso e auditoria `MEASURED`; cinco gates por corner verdadeiros. Médias 270–310 ns: TT 0,073809891 µW, SS 0,066968431 µW, FF 0,342317917 µW. Diferença relativa entre meias janelas: TT 4,954%, SS 6,235%, FF 1,025%. Recibos em `build/phase3/v7_a5_static_power_extended_20261211/{TT,SS,FF}/static-audit.json`.
- Às 14:41 Manaus não havia ngspice/Magic nem lock EDA ocupado; supervisor `NO_ELIGIBLE_JOB_OR_REVIEW_REQUIRED`, sem erro. A5 estendida é diagnóstico e não leakage final: avaliar critério de estabilidade, janela e domínio; TT/SS ainda derivam. M2 último heartbeat 04:03:07, estado vivo não confirmado. Próximo trabalho elegível requer preparar/admitir piloto Hold e demais filas v7. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Alterações locais, sem commit/push.

## Rodada 2026-12-11T12:14:50-04:00 — A5 estendida TT/SS concluídas; FF em execução

- M1 `DESKTOP-FQDJ09B`, `integration/phase3-danilo-ss` em `59657c9f`: TT e SS da A5 estendida concluídas com returncode 0, 319 modelos verificados, auditoria `MEASURED`, cinco gates por corner verdadeiros. Médias 270–310 ns: TT 0,073809891 µW e SS 0,066968431 µW. Diferença relativa das médias de 20 ns: TT 4,954% e SS 6,235%. Ainda há deriva; não promover a leakage final sem critério de estabilização aceito.
- FF iniciada serialmente pelo runner isolado `tools/phase3_4x8_v7_static_power_extended.py`; ngspice PID 342434 observado às 12:14:38 Manaus, lock EDA retido pelo runner PID 342318. Aguardar recibo e auditoria; não duplicar EDA. M2 último heartbeat recebido 04:03:07, antigo; estado vivo não confirmado. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Rodada 2026-12-11T11:02:20-04:00 — A5 v7 estendida em execução

- Host M1 `DESKTOP-FQDJ09B`, branch `integration/phase3-danilo-ss`, HEAD `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`. Novo runner isolado `tools/phase3_4x8_v7_static_power_extended.py`, sem alterar a campanha A5 anterior. Três decks preparados e validados; manifesto `build/phase3/v7_a5_static_power_extended_20261211/manifest.json`, SHA256 `68f12c29bfed8d5da3633ec05bbb800ffc7987ea9ca6446eea260f4bb035f2bb`.
- Janela estática 270–310 ns, clock baixo, controles inativos, readback deslocado para 330–410 ns, horizonte 425,5 ns. PEX v7 e 319 modelos pinados; preflight por caso e mesmo observador. TT iniciada sob `build/phase3/.eco_simulator.lock`: runner PID 322481, ngspice PID 322550 observado às 11:02 Manaus. Sem segundo EDA no host. SS/FF ainda PREPARED; executar serialmente após recibo TT auditado.
- Esta rodada resolve a ausência de simulação ativa e investiga o transiente de potência. A janela estendida permanece diagnóstica até provar estabilidade e receber aceite. Hold/A3/MC e demais gates do plano continuam pendentes. M2 sem confirmação viva nesta rodada. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Não houve commit/push.

## Rodada 2026-12-11T10:44:33-04:00 — verificação de A5 e fila v7

- M1 `DESKTOP-FQDJ09B`, `integration/phase3-danilo-ss` em `59657c9f`: sem ngspice/Magic, lock EDA livre, sem pausa; supervisor `NO_ELIGIBLE_JOB_OR_REVIEW_REQUIRED`. A fila instalada conhece A1/A2 setup DATA0, SNM piloto e A5 existentes, mas ainda não admite Hold, A3 ou MC. Preparar/validar esses lotes antes de EDA; não repetir trabalhos encerrados.
- Análise offline nova de A5 a partir de `build/phase3/v7_a5_static_power_pilot_20261210/{TT,SS,FF}/currents.dat`, hashes conferidos. Médias em quatro sub-janelas consecutivas de 10 ns diminuem monotonicamente: TT 0,1563→0,1153 µW (−26,2%), SS 0,1668→0,1159 µW (−30,5%), FF 0,4203→0,3818 µW (−9,1%). Recibo derivado `build/phase3/closure_plan_review_20261211/static_window_trend.json`. Janela 150–190 ns ainda apresenta transiente de relaxação; exigir extensão de repouso e estabilidade aprovada antes de usar `P_STATIC` como leakage final. A causa física específica ainda não foi isolada.
- M2: ref/status remotos sem nova publicação observada; acesso direto ao host ainda indisponível. GPU peso oficial zero. Nenhuma simulação iniciada nesta rodada. Próxima ação elegível: implementar piloto Hold isolado com testes de fixture/observador e admiti-lo no supervisor; em paralelo preparar extensão estática. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Revisão do plano de fechamento — 2026-12-11T10:17:59-04:00

- Pedido atual: análise das pendências e atualização documental. M1 `DESKTOP-FQDJ09B`, branch `integration/phase3-danilo-ss`, HEAD/remoto `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`; sem EDA ativa, lock livre e supervisor sem item elegível. M2 ref `278ba24f207d58bf31d7f48b6a636cde43dd19e1`; último heartbeat 11/12 04:03, `V7_A2_FF_COMPLETE`; SSH falhou por DNS, estado vivo não confirmado.
- [Plano canônico atualizado](phase3_4x8_plano_distribuido.md), seções 1–7: matriz G0/A0–A6/S1/S2/B/Liberty/P10, responsabilidades, dependências e critérios de saída. Filas v6 preservadas em arquivo histórico; 368 casos cancelados não são backlog v7. Não reativar os antigos pilotos/gates v6.
- A1 reexecutado offline: 27/27, 7.884 medidas, recibo `e9f62e69287cfad8a20a878e1fa1a0e073864a4cf40944c9c63efe0a70481b94` inalterado. SNM refinado: 18/18 hashes de resultados conferidos, diagnóstico. A5: 12/12 hashes conferidos; diferença entre médias das meias janelas 20,21% TT / 24,14% SS / 6,36% FF, exige revisão de estabilização antes de leakage final.
- Próximo M1: preparar piloto hold v7 e observador, depois cobertura A2/A3; M2: confirmar estado e alocar refinamento FF (PASS 0 / FAIL +500 ps). +250 ps é candidato de bisseção condicionado à auditoria, sem alocação nesta rodada. Domínio/aceite, capacitância efetiva, MC v7, startup, qualificação B, Liberty/STA, reprodução e P10 continuam pendentes. Reutilizar evidência válida; não repetir A1/SNM piloto ou benchmark OMP8 concluídos. GPU peso zero.
- M4 14/12 e entrega 19/12 em risco, sem ETA validada. Fechar 4×8 não fecha automaticamente o Marco 3 dimensional. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Sem mudança de código, simulações, timers, propriedade, commit ou push. Atualização local dos seis documentos; não sincronizada à M2.

## Checkpoint — 2026-12-14T20:46:23-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 558c232db1a37595857f5c89bc55cf4abeeef6c8; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T20:21:22-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 51471a48a73d993682350c515578a74fd5b8ab20; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T20:20:10-04:00 — supervisor SRAM 4×8

- A2 SS DATA1 hold +250 ps: PASS; recibo ffe8945247d0bfaa4123ad3261cce12d8868541c0103a86ba0b8aa35204ff096.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T20:18:50-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA fdb7ebf0eb075b482acaccb68a46b0be2c9e860e; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T20:09:21-04:00 — supervisor SRAM 4×8

- Setup nominal SS/FF 8/8 bits por corner com brackets; DATA7 SS +180 PASS/+214 FAIL (34,000045 ps). M1 hold DATA1/fall/+250 ativo, PID 2070465, 225,835/305,5 ns às 20:08. M2 hold DATA0 FF +93,0281928946 FAIL e +125,0278434738 PASS, largura 31,9996505792 ps, 16 gates válidos; replay isolado do +93 verificou hashes de recibo/ondas e estado anterior. Prova preservada em build/phase3/closure_plan_review_20261211/ff_data0_hold_93_independent_20261214. Lote M2 DATA1–7 +250/0 ps (14 decks, 411 arquivos selados, 319 modelos por caso, seleção validada) publicado em 51471a48a73d993682350c515578a74fd5b8ab20; SHA handoff a5ca915f84753fbdd0896fcae0fd88ab67afd1ebc9c1ce7512aa7c65b49d8185. Heartbeat 20:06:38 ainda anterior à publicação; verificar início. Coletor M1 atualizado para a nova família e para reusar árvores de evidências/coletores Git idênticos após auditoria bem-sucedida; verificação de seleção por árvores reais confirma somente a família DATA0 refine alterada. Coleta em andamento preservada; mudança vale na próxima execução. Whitespace histórico de analyze_ss.py mantido byte a byte (17fa65fb...), único desvio de diff --check no pacote. A2 ainda nominal e diagnóstico; próximos refinamentos e gates A3/A4/A5/A6, SNM/MC, Liberty/OpenSTA, P10 e dimensões maiores pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T19:37:14-04:00 — supervisor SRAM 4×8

- A2 DATA7 SS rise setup: BRACKET_OBSERVED; recibo SHA256 d946332eba57d57166b0ec09f71d967fec6da10d72108bd28c3c56ec6de294e7. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T19:35:17-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup-+180ps: PASS, setup efetivo -180.03959641482552 ps, duração 1123.22 s, observação SHA256 946f3c4b3c6c03bde860ae442730a5a8e69c767d67fee5e51764feaab6cdb06a, simulação SHA256 4614485a9bdf4b78116ea52e393c211dba5855caa47f4a99f00f3a38f4719d8a.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T19:33:37-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 35cb0dc0db01dffdc05d097895dc021d8d507d10; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T19:12:50-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup-+214ps: FAIL, setup efetivo -214.03964168041065 ps, duração 1190.23 s, observação SHA256 3bbaf0e26917908a9c95633874134458dc69e788cd487b1ccc7bb58ff04c8f27, simulação SHA256 0b0ab7476213b7931cd48bc93d9b3d139a046d2dbda197378280e9b51597e648.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T18:59:52-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA d700e7849a7e63d19980a1a79a7a2b2d5413ae78; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T18:49:05-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup-+147ps: PASS, setup efetivo -147.03974766827037 ps, duração 1259.33 s, observação SHA256 a33fa554dac0e27e6975b6e71b980b33ad5dfc15ddbc0f41e21066abeaa20cda, simulação SHA256 69419c8a4680696b0bae5448437977c6c95119cdfe6c0f43c68d320965e16fca.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T18:24:07-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup-+13ps: PASS, setup efetivo -13.039597399761949 ps, duração 1361.28 s, observação SHA256 9591ec7fd904308767473377a0916b615d54c84d3fa6b1d6899d77f3353f9220, simulação SHA256 0e70b12e417f2c24bd914a34aa62eb1113c1d40f63eb6df63dd8e9279f526a6b.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T18:16:56-04:00 — supervisor SRAM 4×8

- Preparação antecipada hold FF DATA1–DATA7: 14 decks locais (+250/0 ps por bit), sete manifestos e 14 preflights com hashes e 319 entradas de modelos verificados. Observador generalizado reproduziu os três resultados FF DATA0 (0 FAIL, +250/+2000 PASS), inclusive gates, cruzamentos efetivos e identidade das ondas/correntes. Próxima alocação depende do refinamento DATA0 e validação do supervisor M2; os 14 decks permanecem PREPARED_PENDING_ADMISSION. M1 segue DATA7 setup SS +13 ps, 201,255/305,5 ns às 18:16, sem pausa/erros. M2 alocação publicada 44d5aa92; heartbeat 18:14:29 ainda no SHA 94cbefb7, EDA livre, execução nova não confirmada.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T18:14:27-04:00 — supervisor SRAM 4×8

- M2: refinamento adaptativo hold FF DATA0 publicado e SHA remoto 44d5aa9282e8ac09e8b16ab6b1772cee2ff4a96c confirmado. Três recibos piloto reavaliados: 0 ps FAIL, +250 e +2000 ps PASS; 16 gates válidos. Sete decks selados, 333 arquivos, manifesto c4632295e846439835e6bb30c941342a9fd5e41809f723196f305cae7494aca8, handoff 63b707661b2a78ce3204307d76eb7972185d7c94cbd1c7c7c9fa443883ff7721; 319 modelos/caso verificados. Bisseção parte de +125 ps, seleciona até três casos úteis para largura real <=50 ps; bloqueia resultados inválidos/não monotônicos. Coletor M1 atualizado. Validação de whitespace excluiu exclusivamente arquivo histórico copiado byte a byte (SHA 17fa65fbebea25ec4715609c7a4e131872afce6770e93b3a15f3774075936be6). Execução M2 depende da próxima confirmação por heartbeat; nenhuma simulação pesada adicional na M1.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T17:57:23-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup--255ps: PASS, setup efetivo 254.9602119519014 ps, duração 1110.05 s, observação SHA256 723e9233af2a1a5ee24325ea7fa28a143f6725b98eba940a65b022738187809e, simulação SHA256 74883afcb1d321eb92118200dc1bf130c50a9931bb228b168aa1bcf828ca8c1c.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T17:47:22-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 94cbefb7961630c33ed6a3c6b917b82dc8d3c169; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T17:35:10-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup--790ps: PASS, setup efetivo 789.9603375226543 ps, duração 1117.02 s, observação SHA256 0507a9b58af9d887fe07bc45d14864150c52f9f2f2db065d5b0ed971a8737d9c, simulação SHA256 1d32a41a1788b6ee2c20a7ced67784e61f86f90fb8e76194227791af4f5c51e5.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T17:13:48-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 2178277f7c1098b444b2508eac32e81e19090387; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T17:11:06-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup--1860ps: PASS, setup efetivo 1859.9601915922406 ps, duração 1105.16 s, observação SHA256 20f44316162d8dd92fea927a3c21e587ef73f5295d97df04c2b281bf91d4663a, simulação SHA256 02f811ad6c95c9730cc946437ce7b4908c19a121158f24f5669468516c95a0e9.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T16:50:52-04:00 — supervisor SRAM 4×8

- A2 DATA7 SS: decisão de refinamento SHA256 b5c4b8b7092bcfec43acfedeab7de861940888468f2824d503cd1c88faf9be90; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T16:50:04-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA ebf35f87c394daaaaeb9ae9fb5dd088db30daca0; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T16:46:47-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup-+312ps: FAIL, setup efetivo -312.03964075979695 ps, duração 1129.54 s, observação SHA256 0507d52b573aa7304ae366c13163840996a79aa70689f47c1d9e70f1dee57695, simulação SHA256 4224b4a8234e2709c5c7e6e7b5ef560914bcfdf713411eda1e0b5c3f4271ce86.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T16:24:15-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup-+281ps: FAIL, setup efetivo -281.03969695333046 ps, duração 1372.51 s, observação SHA256 e1d47a9fbd27a4331871a027cd957a1191f1f8132967a523ce17dd1875cbc9c4, simulação SHA256 10b5b05f7d737ef5db85753327b2c4b04a7df2490ff99b8b5ca373383d8c12a6.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T16:02:16-04:00 — supervisor SRAM 4×8

- M2 nova alocação hold FF DATA0 50ps/10fF: +2000 ps âncora, 0/+250 ps exploração; commit remoto 27297979f2440afbae247d6a03bf044217d01cde, handoff f1ace4b1d95dfd494ddad629ed289b36606f6a13a82b1b421af7de2991d0ed5b, 294 arquivos selados, 319 modelos verificados por caso. Observador v2 reproduziu SS +31 ps FAIL e +62 ps PASS com gates completos; limites FF independentes pendentes. Coleta M1 integrada; aguardar heartbeat da M2 para confirmação operacional.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T15:57:30-04:00 — supervisor SRAM 4×8

- Retomada M1 autorizada; DATA7 SS +281 ps tentativa parcial e marcador arquivados em build/phase3/supervisor_4x8/interrupted_attempts/SS_DATA7_setup_281ps_20261214T135348; hashes verificados, preflight intacto, 319 modelos verificados; reiniciar integralmente pelo supervisor. M2 FF setup 8/8 coletado; preparar hold FF.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T13:54:01-04:00 — supervisor SRAM 4×8

- M1 pausada por solicitação explícita do usuário às 13:53 (Manaus), por deslocamento. Timers tick/status/collect/fetch interrompidos; marcador m1-pause.json impede novas admissões até autorização explícita. Setup SS DATA7 +281 ps interrompido em 8,54167/305,5 ns, sem waveform final; attempt.json, log, progresso e entradas preservados para revisão e reinício controlado. DATA7 -4000 ps concluído antes da pausa; demais resultados preservados. M2 não foi alterada, último heartbeat conhecido com rodada FF 8/8 PASS e aguardando próxima alocação.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T13:48:19-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA7-rise-setup--4000ps: PASS, setup efetivo 3497.216354388643 ps, duração 1217.35 s, observação SHA256 937c1d5c5f582f768ea721eb74f1712ce865487d1374701aba052387bf395874, simulação SHA256 dafaa28526fded50537bb13f9a8dc672ba21ddcc48d3a84e631f330a4f96e39e.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T13:43:54-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA aa0488cd50d4019cfc89f88955bce539909deedd; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T13:27:57-04:00 — supervisor SRAM 4×8

- A2 DATA6 SS rise setup: BRACKET_OBSERVED; recibo SHA256 7da12b984457e41f0d5dfa1dd46711d714adcf87eeb3ea523d019c9a888ac938. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T13:26:08-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup-+180ps: PASS, setup efetivo -180.03301194878233 ps, duração 1180.15 s, observação SHA256 afcf2059aa9b44bbb37d80bcd6249c2be18caf302741ad93e2d017e4917be90e, simulação SHA256 9e8187da38746878d0f458ee81d95f2559c4d98c42ca759ec552d6a37519a3a0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T13:05:29-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA c798730ac2d765be9ff7742929a6ce0fd02efa92; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T12:59:39-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup-+214ps: FAIL, setup efetivo -214.03301149661115 ps, duração 1155.11 s, observação SHA256 4a2ea25052ad73ee38a52b12c12799112125b9475a2501ebdf118cb58ae48b6c, simulação SHA256 7d33d2f5b9177e30e03685b659fc25f2af9bf8128d3a6db435d3091ff4661a27.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T12:38:22-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup-+147ps: PASS, setup efetivo -147.03291476891957 ps, duração 1206.45 s, observação SHA256 8f1f9a4246d3018301fc76d40290265cb94e718e91197a39d98c78e7286c7227, simulação SHA256 38a06be73f6116af749b5f0470d55e3eb3e00874be94beb115f65fcf71fe9b51.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T12:37:07-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 02a4448d412c2e3374b6aa08331c1d7dcbe0cc93; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T12:16:13-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup-+13ps: PASS, setup efetivo -13.032878853008938 ps, duração 1335.69 s, observação SHA256 05b4d2a1310f36551093cc8ec371dd882669ece19be0b3b7b1d976eb60b40b7c, simulação SHA256 fc8f737469a43bca4c194a685358dc516af58c852e2e77a305b9e62e2347545b.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T12:01:52-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 737232b0455b33dd91f7ebb5478a7774c27696c9; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T11:51:52-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup--255ps: PASS, setup efetivo 254.9669521779333 ps, duração 1203.29 s, observação SHA256 b0350d6026834d3d50afc1eb264367f38ceb13b48c41301809533524c7571da5, simulação SHA256 a849c1113e220ae514fef11730545aa3a383f8b17dca1b13d4a0720cdb910fab.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T11:30:39-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 6936016c35b93e031b743f0bbb945501850b5d0a; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T11:27:57-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup--790ps: PASS, setup efetivo 789.9671357917248 ps, duração 1270.36 s, observação SHA256 ca1929b4734e0a8aef8262aa443fafd9ac44cc10950d46806322e036b726e833, simulação SHA256 6dc975c4dfbda0f6c30604ecb8f8a035381fa744374120bc8aeda22e59b605b6.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T11:04:42-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup--1860ps: PASS, setup efetivo 1859.9671030523882 ps, duração 1322.16 s, observação SHA256 8a318f0a5defcc2cd6986fb00b7963cb4efbcbc64cee6657aad7ed2e2a3b826c, simulação SHA256 20527937e353d388290099c76f6b24770345944daddd82ab66a3c7af5a93857c.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T10:54:28-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA fb9020331877db5370c8ac7ef8c50891304748d8; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T10:42:26-04:00 — supervisor SRAM 4×8

- A2 DATA6 SS: decisão de refinamento SHA256 22131d01aef2d76c459163f29a3dd7f919a0c11d09530bb96504d8f3634c4b9c; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T10:40:37-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup-+312ps: FAIL, setup efetivo -312.0330531395619 ps, duração 1252.84 s, observação SHA256 bc3fc1ad0d3145a2088de7fdfa0326f5b97e504c0bd090778d6ed499fdec8357, simulação SHA256 73bf54f6ddd93c989215f4297f2138679803611ebd29af4dc05162d558367a7f.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T10:18:49-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA fe67062fc3caddcfe8aa10b97d5281e18d6dd144; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T10:14:40-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup-+281ps: FAIL, setup efetivo -281.03299284393637 ps, duração 1308.65 s, observação SHA256 a2a958ed72228d2b254947c119ac16ffeebd0dcae78b285655cd7c5eb48b369a, simulação SHA256 e6e8e1763b16e085993f466008f16f953f0d1a5abc20b16179af83baa3fe4358.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T09:50:56-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA6-rise-setup--4000ps: PASS, setup efetivo 3497.2177197579235 ps, duração 1342.01 s, observação SHA256 ca3341d751c1e1f0f19abba0640228851f7d9513fd59c3da0279988f2b6f55d0, simulação SHA256 cf180bdf442dcbbfc1f942312cff21764dca0721b499c251a6f1356c15a3c9dc.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T09:48:39-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA aee75b98c1f67d0b05a037fcb239be3c3960abab; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T09:28:28-04:00 — supervisor SRAM 4×8

- A2 DATA5 SS rise setup: BRACKET_OBSERVED; recibo SHA256 0aa3fb726a52511b6573cb48b7df1613405f06c5b6385db3f5567a2595510914. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T09:26:37-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup-+180ps: PASS, setup efetivo -180.03516872074442 ps, duração 1323.01 s, observação SHA256 b3e8b5c22224f21a1b9a2815afd8ab6a90edcbf1183754a18f0cfc8a4f50079e, simulação SHA256 85c9893a3d0c2e8cc7fa90a87bb426007f61ec12c422b7cef448b067f9d45ac8.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T09:07:04-04:00 — supervisor SRAM 4×8

- M2: publicada alocação be920e22d87112e64436839d7f1917c5fe650db9 para 8 refinamentos independentes FF DATA4–7 (+78/+117 ps), com recibos próprios PASS -4000 e FAIL +156/+187 ps revalidados, 319 modelos/caso conferidos, 8 decks com alteração exclusiva do HOST alvo, observador v4 preservado e coleta M1 integrada. Quatro avisos de whitespace herdados em analyze_ss.py preservam bytes selados. M1 SS DATA5 +180 ps em execução após +214 ps; hold SS DATA1–7 preparados, próximos após setup. M2 aguarda confirmação do supervisor remoto; resultados ainda pendentes. A1 27/27, 7884 medidas; demais gates A2–A6, Liberty/OpenSTA, reprodução e dimensões 8×8/32×8 seguem abertos. GPU sem qualificação. Não há ETA validada.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T09:02:30-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup-+214ps: FAIL, setup efetivo -214.03522751405453 ps, duração 1231.27 s, observação SHA256 1dce913f1ae494e2b2069a4a7631724f8948e0eb553e356bf6609726669780da, simulação SHA256 79c2e66f22b7e1c9f21415dcd0c90425ae3b5e79a681f7ec259aa254e88c1332.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T08:39:59-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup-+147ps: PASS, setup efetivo -147.03531185556375 ps, duração 1148.42 s, observação SHA256 12ffea54212a42b8077e053fedfdca15ece675e00d9b3f3b69e67b38443625eb, simulação SHA256 65b94318055126acfea3a6e459e18d1c93899365df59e5e069de94a225ffd81d.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T08:18:55-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup-+13ps: PASS, setup efetivo -13.035123381501899 ps, duração 1116.17 s, observação SHA256 b173de3d9176d86af347451c35fed7a362e4b6a34bbc1ef1bdd1d3e1af1ee70c, simulação SHA256 98a3a8c26286206762d82315197fb2a205f3fc917cfa800b56992947e12934e1.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T07:59:26-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 089993e4fb3dec4b6bef005ea717413973c9c1d3; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T07:54:29-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup--255ps: PASS, setup efetivo 254.96482806094423 ps, duração 1147.99 s, observação SHA256 f45b5797b2e35b6956e67b366b1c9f2251ccec245fa897029dde4830ad682c78, simulação SHA256 2f272cc883d2f14602f9f0c5c76b33c3c7aa4a2c78f8864f368782227af26935.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T07:33:25-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup--790ps: PASS, setup efetivo 789.9646465042473 ps, duração 1191.42 s, observação SHA256 b468159a7ad8eaf6be806ca53204444a237e11c0a479cf40f6ff83f5c414515a, simulação SHA256 c8f4438e76299b28bbd91848884afc31fc04abcc0264997efb582e3893546917.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T07:31:04-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 75587d9c922a009f98abb10a129f07b90c60b802; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T07:11:41-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup--1860ps: PASS, setup efetivo 1859.9647590447726 ps, duração 1184.21 s, observação SHA256 0ecb66aab47042a5bac47692140ac1852dde51ea622f514502d9de51dfc6e246, simulação SHA256 5dfa1d7151b4eb107c57a0f4402c9a8f8248dc2a3a2f449f5526a92b64da0dc0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T07:00:36-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA d27b8cf1a0d3896770249ed0e4b2c911856d853a; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T06:51:45-04:00 — supervisor SRAM 4×8

- A2 DATA5 SS: decisão de refinamento SHA256 89aa7cf1948769aa7d259a908d659903fb4127beab92b8cd66b31256ebe6d048; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T06:50:05-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup-+312ps: FAIL, setup efetivo -312.0351606738164 ps, duração 1145.52 s, observação SHA256 787e9280cb7b4e929d59ff7b45a6b4f1e50804bb74c1953a307bd359f37bb5e2, simulação SHA256 c1593a75f7e01da02f0c6b22c1833ff2bf3dbbaee925b7ca711be5279c6d9126.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T06:30:14-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 60ba75375a5b969d7418572fc80037991454fdb6; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T06:29:03-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup-+281ps: FAIL, setup efetivo -281.03515895126037 ps, duração 1158.45 s, observação SHA256 59af904407249aad383b249a9cecdf10c991317c83c8043f33ba1e1271f357c8, simulação SHA256 53c39b954ff6e52645ccb419b31a0d3b7399ccc7952f6413ff9c6ef2a4044da5.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T06:07:57-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA5-rise-setup--4000ps: PASS, setup efetivo 3497.218038341679 ps, duração 1164.13 s, observação SHA256 643ce4ffd242d444276c2ff9ece20d7f383c56e2fdfd434ef70e8582bc28b455, simulação SHA256 7439798b39a9a0d66ff98714e575063ba77b5a0dac2c5b15990e324c21cff21c.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T05:58:53-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA b3e32a155ff183f96cef10e071e003ee16308b89; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T05:48:28-04:00 — supervisor SRAM 4×8

- A2 DATA4 SS rise setup: BRACKET_OBSERVED; recibo SHA256 b817f75b21839462c00ed81f9d1bf169d4c8e3f3e2731a0a63fb40e6d0316333. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T05:46:43-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup-+180ps: PASS, setup efetivo -180.03631426213127 ps, duração 1127.66 s, observação SHA256 ce1e0e8a1a200478b53610e20f16503fddce21a233cfeabcd55206793abbdb46, simulação SHA256 737502b9a9fe80c1073136638d15a654b054e7f43768b8e295ff49e12536fd5b.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T05:27:06-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 887dd949e4a7370c45319413fc549a85e68a2413; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T05:22:21-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup-+214ps: FAIL, setup efetivo -214.03632080211122 ps, duração 1147.64 s, observação SHA256 c171c358d841a9b738e8d7c12ce0744717d0cbc77db24bbb03ce82a253b71fab, simulação SHA256 e99a1665ca260606647d82c2d5c6c5286185f3902000bbd16f45fd455315e1c1.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T05:01:22-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup-+147ps: PASS, setup efetivo -147.03641492703625 ps, duração 1168.85 s, observação SHA256 3dddf967cdfc7e0ca5434368a8636aacb95afde76f9b9d02daedd53d0e206648, simulação SHA256 626b4bde87a07719964a11f50f34644247fc2d5ed83d6ff4ee3e99b889fe5ca5.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T04:58:41-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 66446418e34b9c33676bf362e26c5e8e1ef2afab; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T04:39:57-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup-+13ps: PASS, setup efetivo -13.036336311083026 ps, duração 1169.96 s, observação SHA256 d296011cf3b1f8733d8d7f850e74ccd28829a47e9814af06bc141b9bdf286d3d, simulação SHA256 fa0bef9b9fa2038cb3453f3e24a4c4284f753125c257c27856e6d9ee1c27654c.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T04:28:44-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA afd6756448cd22ca178b0f68fc5e5d9ac8359f44; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T04:18:18-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup--255ps: PASS, setup efetivo 254.96367826599615 ps, duração 1107.75 s, observação SHA256 a72c231046cf02a06e083d9fd72a309abb05f39c59ac56024f8fff3457ddc64f, simulação SHA256 1a96eaadab4b45296100d3b0d1d07418c560a8d1cac4b49bda649b13d63f6cef.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T03:57:48-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup--790ps: PASS, setup efetivo 789.9633910543535 ps, duração 1155.65 s, observação SHA256 f1b1f4498f61d042c944cdfb18e0e0b6a4cbd863ea2e4c28a856c492f4a969eb, simulação SHA256 d95fe875ea24affd5fb227188e57baf200f4ef33a642e7be840d011e7704659c.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T03:56:54-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 9258ddcf0f944947c5259adb97c4b427cb3cd273; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T03:36:17-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup--1860ps: PASS, setup efetivo 1859.9632910633538 ps, duração 1164.84 s, observação SHA256 2335e50501873eef8a7a2a56cf65977fc3b8f5d3789e3d6a25968c401ff04a85, simulação SHA256 7e7e93f0906dc33899e181c2ab555b398f5c4552a574412255875a7dd47b3a89.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T03:27:02-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 174b8bdd0be8f546e763be8fad2590fce2d546dd; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T03:16:21-04:00 — supervisor SRAM 4×8

- A2 DATA4 SS: decisão de refinamento SHA256 0c5fd3b9b768debb29aedfdea859156fac4644ab052706b842c4e10dc5410d02; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T03:14:42-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup-+312ps: FAIL, setup efetivo -312.03632379214275 ps, duração 1100.27 s, observação SHA256 bedd4666e7bf09ea9d4d1165505caf40e68d95a0b25e543a4e9f4878db4f94ac, simulação SHA256 4983445781cd733525e9c4424637844d05f383143e5967252fcd71ce7f68f3c9.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:55:16-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 99343feea3f8ad64e41c84ec8452c9df88ae57bc; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:53:08-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup-+281ps: FAIL, setup efetivo -281.03651571918556 ps, duração 1122.20 s, observação SHA256 2cfddc76c9c6c05c820bd8b10e168d443aabc678e28bf8810690c4d984465d83, simulação SHA256 61491995418fc1036db1f99106e24b521389398750f09df2281b2177fb793929.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:32:22-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA4-rise-setup--4000ps: PASS, setup efetivo 3497.213552132021 ps, duração 1331.62 s, observação SHA256 70ed500b068031b6393ae91b25f6364547799eb81188e2118ab4cbf5b40876a6, simulação SHA256 41bcde8c1dfde9b885860c930615a34edbe899a393a05aa070f6a13e1f2f1682.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:24:25-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 15d1d60c0fc18e2c259e8fe876051f86497ca2fd; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:21:38-04:00 — supervisor SRAM 4×8

- M1 DATA3 SS setup concluído: âncora -4000 PASS, +281 PASS, +312 FAIL, largura 31,000160 ps. DATA4 SS âncora PID 1625266, 117.453 ns de 305,5 ns no snapshot 2026-12-14T02:21:18-04:00; 3/15 concluídos, 1 ativo, 11 pendentes. M2 heartbeat 2026-12-14T02:15:15-04:00 V7_A2_FF_DATA4_STEP_COMPLETE, DATA4 FF âncora PASS reportada, 11 pendentes; recibo ainda sujeito à reauditoria M1. Preparados 14 decks hold SS fall DATA1–DATA7 (+250/0 ps), manifesto build/phase3/v7_a2_hold_ss_bits_20261214/plan.json SHA256 c312e824af2fd3d4a74c774a2712135ea6f6ad97f3fd64cceaa0d5feb05e2de3. Comparação 14/14 isolou somente o PWL HOST do bit alvo; replay DATA0 +31 FAIL/+62 PASS reproduziu medidas e gates, regressão de bisseção e compilação PASS. Supervisor integrado após fila setup SS; admissão exige lock livre, 319 modelos, hashes e replay. Limites por bit independentes; inconclusivo ou não monotônico exige revisão, sem promoção automática. Novos bits sem evidência elétrica ainda. M2 hold FF não publicado nesta rodada; fila setup permanece automática. GPU peso zero. A1 27/27, 7884 medidas; A2/A3/A4/A5/A6, SNM/MC, Liberty/OpenSTA, reprodução e 8×8/32×8 ainda pendentes. Marcos 14/19 em risco. Sem reinício dos jobs, sem commit/push nesta rodada.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:09:41-04:00 — supervisor SRAM 4×8

- A2 DATA3 SS rise setup: BRACKET_OBSERVED; recibo SHA256 75b720a8452ad875232f21b3fc30b83df07876c9226e98c80abc56f28564fc4d. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:09:41-04:00 — supervisor SRAM 4×8

- A2 DATA3 SS: decisão de refinamento SHA256 c0034e0e0c8fc16b61e5836e86458687799c82c9d971f2545a8837f74e265c95; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T02:08:03-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA3-rise-setup-+312ps: FAIL, setup efetivo -312.0326970516225 ps, duração 1258.71 s, observação SHA256 fb91ba60329a1bfda2adf83d442c2777701aaea1f2bc3f270c6ed4409b17e787, simulação SHA256 9f6cbb999f68b51a07c91ebef3145765270d5a5fe40ab5893974c240203bb9ed.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T01:45:00-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA3-rise-setup-+281ps: PASS, setup efetivo -281.0325369619897 ps, duração 1315.85 s, observação SHA256 c6743c56a183988a5efce3f3b5c9a4eec219ae880c29501b8793ecc512fb3157, simulação SHA256 9f7ee81047bca569ad5832b54868597144792c5631ccadedf5a614de4558f017.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T01:42:39-04:00 — supervisor SRAM 4×8

- M1 DATA2 SS concluído (-4000 e +281 PASS, +312 FAIL válido, intervalo 31 ps); DATA3 SS âncora PASS e +281 em execução nesta rodada. Quinze casos DATA3–DATA7 SS admitidos e integrados ao supervisor. M2 DATA3 FF concluído e reauditorado: +156 PASS (-156.032743398 ps), +187 FAIL (-187.032932072 ps), intervalo 31.000189 ps. Publicada alocação de 12 casos DATA4–DATA7 FF no SHA 09d7d8d0f52a2b0ae3a1e9a02b04880a68f70ff8, remoto confirmado, verificação de 319 modelos por caso e regressão do observador PASS; cada bit possui âncora -4000 ps e pontos exploratórios +156/+187 ps, sem transferir limites entre bits. Collector M1 reconhece as quatro famílias. Aguardando heartbeat M2 com novo SHA. Quatro avisos de espaço final em cópias byte-idênticas de arquivo selado histórico preservados; diff restante sem erros. GPU peso elétrico zero. A1 27/27, 7884 medidas; A2 parcial; A3 diagnóstico; A5/SNM/MC, Liberty/OpenSTA, reprodução e 8x8/32x8 pendentes. Marcos 14/19 em risco.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T01:21:01-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA3-rise-setup--4000ps: PASS, setup efetivo 3497.219271479587 ps, duração 1278.88 s, observação SHA256 a9b01f811eebcebb167b70bf184464e9efebb841ac4779edf4cd52a7492c97ac, simulação SHA256 43d7a69d65a6952958921cc822d4ff75f0cfc7d16f0307500c371c374df18a2b.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T01:15:11-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA cc37874ae765bc332e67642e697d290983944473; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:56:51-04:00 — supervisor SRAM 4×8

- A2 v7 DATA7 rise setup piloto SS 50ps/10fF, 3 casos preparados, admissão M1 SHA256 782253d3b93231658fc437a61acfe978c1b3375e2c692a2c9d57e0da7d0a5be5; manifesto 61e2bd03cd2aeda8df3049263bc29793e3c395b1284c3f5ca7a1addc4bd520bb; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:56:41-04:00 — supervisor SRAM 4×8

- A2 v7 DATA6 rise setup piloto SS 50ps/10fF, 3 casos preparados, admissão M1 SHA256 3b13d4ccda47a4c81ef3e083e08381c34d13a1346a49ff6833916d4d9ba98a27; manifesto 149999655eaf2a25dc051c49d0ec23251a9e07c2acddf013e07598834bd9f482; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:56:31-04:00 — supervisor SRAM 4×8

- A2 v7 DATA5 rise setup piloto SS 50ps/10fF, 3 casos preparados, admissão M1 SHA256 f0f51d6d873f2e857875746f21869581849457a903b308760cc23ae0e02e7974; manifesto ade4b2fe5f11a31905911df8de1c6e956cf9cd754feb2a0ef3d0b9c622c71514; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:56:22-04:00 — supervisor SRAM 4×8

- A2 v7 DATA4 rise setup piloto SS 50ps/10fF, 3 casos preparados, admissão M1 SHA256 16fa18ede2f3fb1fd4501239ad699d75655dc76a39c683cb895b0136200eab1d; manifesto 53b390a96045e70ffb3ca689e2cffee1f35a612952eee50804d5128a63a20a0f; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:56:12-04:00 — supervisor SRAM 4×8

- A2 v7 DATA3 rise setup piloto SS 50ps/10fF, 3 casos preparados, admissão M1 SHA256 dbc08f270cffc3993c5a89bc48331094887733dd7b2c3add6ec0df3621b02b98; manifesto a2c6fe7432e102eb1261969979c6de83f711f16aed776de6a8179000141c09bb; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:41:10-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 7651132b727c7a289e812be41af5ea4416263fd6; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:36:27-04:00 — supervisor SRAM 4×8

- A2 DATA2 SS rise setup: BRACKET_OBSERVED; recibo SHA256 f36ff83a71cf1cf562ad3ad8aa740ef4326a9188a4e356afcf13b463766fffac. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:36:27-04:00 — supervisor SRAM 4×8

- A2 DATA2 SS: decisão de refinamento SHA256 61bc0732a390ecbcfd288d515ed3b3d7cca552945b998e1f344be11467e26936; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:34:46-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA2-rise-setup-+312ps: FAIL, setup efetivo -312.0358750954442 ps, duração 1195.92 s, observação SHA256 002d7dee7cf5038eeca8ab9d1791b31ae818bfb93902213a23218e0dec360dc6, simulação SHA256 eee7e12551987c274bea85463f9ec46e55f284c868b58d81590039e86f4917e4.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:12:46-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 746a99470af4068c2d83f2daef98e15c5173d3fe; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-14T00:12:44-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA2-rise-setup-+281ps: PASS, setup efetivo -281.0358767753137 ps, duração 1244.23 s, observação SHA256 9526049d18a81df5b2b1c7e2aae6977febb77ae391dc8618f567969db358fc1e, simulação SHA256 957eb914f87d27d19d7543ae0c4e7c6e076c90cefea303c840769e2dc8a2f375.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T23:49:50-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA2-rise-setup--4000ps: PASS, setup efetivo 3497.2175798794847 ps, duração 1178.42 s, observação SHA256 a1dcf6819af086bd9dbc3cececc3229f75bd4537247ccd623d26965406fbe531, simulação SHA256 2857230d8937176ffce0dfe7c9076fdc2be1a47506966163091d7fed511bb757.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T23:30:37-04:00 — supervisor SRAM 4×8

- M1 A2 DATA2 rise SS 50ps/10fF: 3 casos preparados e admitidos (manifesto 209227184932c5fff994056eb9ef27d854e22a7a43aa020d0a3e0d6df8b705db, admissão 2911191793577b712c220febab952209816a241419ef84b61dbd3ae6d753f5fb), regressão offline PASS, 319 modelos por caso; decks diferem de DATA1 apenas nas fontes HOST1/HOST2. OMP8, âncora -4000 ps em execução às 23:30 (PID 1575181), +281/+312 ps pendentes; refinamento automático até ≤50 ps. M2: imagem fixada já baixada, mas tentativa de 21:22 interrompida após 31,7518 ns em 360,14 s, sem ondas/recibo; causa original desconhecida. Publicada recuperação específica f1dc9eb0af67d63d38f3d7f2ca938107b86e51b7, com validação de identidade, arquivamento SHA256 sob locks e bloqueio de novas interrupções; testes locais de recuperação, rejeição de onda existente e segunda recuperação PASS. Ref remoto confirmado às 23:30; heartbeat 23:27 ainda bloqueado, sem confirmação de execução no host M2. GPU peso 0. A1 27/27; demais arcos, potência/SNM MC, Liberty/OpenSTA, 8×8/32×8 e aceite formal pendentes; sem ETA integral validada.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T23:28:47-04:00 — supervisor SRAM 4×8

- A2 v7 DATA2 rise setup piloto SS 50ps/10fF, 3 casos preparados, admissão M1 SHA256 2911191793577b712c220febab952209816a241419ef84b61dbd3ae6d753f5fb; manifesto 209227184932c5fff994056eb9ef27d854e22a7a43aa020d0a3e0d6df8b705db; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T22:01:10-04:00 — supervisor SRAM 4×8

- M2 heartbeat de 21h59:37: checkout 072eeae7, BLOCKED_OPERATIONAL, DATA3 FF três PENDING, EDA livre; heartbeat anterior com RAM disponível 16921056 KiB. Preflight local do lote (292 hashes e 319 modelos por caso) exit 0. SSH para 192.168.50.2:22 expirou (124); sem acesso ao journal M2. Supervisor revisado em commit 6c0abac4eaf0378fa026fba6a30fa052b6e63f6a, publicado e SHA remoto confirmado; três testes de reporte PASS, py_compile e diff --check PASS. Próximo heartbeat após atualização deverá distinguir falha de pré-requisito, EDA, disco/RAM ou outra exceção. Causa específica ainda não comprovada; nenhum deck/recibo alterado e nenhuma simulação nova nesta rodada.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T21:22:45-04:00 — supervisor SRAM 4×8

- A2 DATA1 SS rise setup: BRACKET_OBSERVED; recibo SHA256 8c82f5de888a7613a6eff4ed8601ccace711769f13b75221c14c2c6d1788fcc6. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T21:22:45-04:00 — supervisor SRAM 4×8

- A2 DATA1 SS: decisão de refinamento SHA256 25da68b0f6850181314b4966d9e7855d84220da283a095c01e30ebf6fa3c7dd1; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T21:21:14-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA1-rise-setup-+312ps: FAIL, setup efetivo -312.0367334897768 ps, duração 1871.90 s, observação SHA256 05486ec665de82e2a71441ef9e3e2cd0cc79364c444bdd22e4fde0e2f35419f8, simulação SHA256 13b31e86ee1f43c35aa51b3c1f6271361812a3a0e51813740271cf9da8c51f4f.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T21:14:32-04:00 — supervisor SRAM 4×8

- M1 SS DATA1 rise setup: -4000 e +281 ps PASS, +312 ps em execução às 21h13 (171,462/305,5 ns). M2 DATA2 FF -4000/+156 PASS, +187 FAIL, reauditoria M1 confirmada; intervalo efetivo 31,000062 ps. Alocação independente DATA3 FF -4000/+156/+187 ps, 292 hashes, publicada em 072eeae7 após recuperação do Git Credential Manager; confirmação de início depende de heartbeat M2 atualizado (último remoto 21h11, anterior à publicação). GPU peso zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T15:40:52-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA1-rise-setup-+281ps: PASS, setup efetivo -281.0369539049728 ps, duração 1593.08 s, observação SHA256 507e7ec67afc8afe5cebd2c7681abfe4f96166e7b60b53a70b01dd820093efae, simulação SHA256 5fc6be7f300bdf7c2dbc29483adf1fe544fe7bb56743f9e231f7fdca1165fb02.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T15:12:28-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA1-rise-setup--4000ps: PASS, setup efetivo 3497.2139226632485 ps, duração 1195.43 s, observação SHA256 ed68f71e9e9ab711594f1211ec6f559ebe4990436ca9078681abfaf2b0879548, simulação SHA256 5b0be4190e6e6ad4fbc737aebafbbf762927af4c4e02b02e20aec2a3565029c8.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T15:01:24-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA ae9ff63c6602b8aff5c89a0ab9289e48ffd224a0; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T14:52:19-04:00 — supervisor SRAM 4×8

- A3 8,5/8 ns TT/SS/FF PASS (8/8 leituras, sete gates, 253 ns); 60,606 MHz diagnóstico, sem Fmax qualificada. M1 A2 SS DATA1 rise setup: manifesto 8f999d384ef2a40873d39c3416be73b82a85eebb6542afe386c9ba6d69136b2d, admissão 06cef5fa5007834c71e16f255c728526a52df49e4b285ec63549b9410acf183c, offsets -4000/+281/+312 ps, âncora independente exigida, OMP8; replay FF DATA1 -4000 PASS e +187 FAIL idêntico ao arquivo JSON após normalização; expansão e bisseção até 50 ps condicionadas a observações válidas. M2 heartbeat 14:50:20, DATA2 FF -4000/+156 PASS, +187 em execução PID 587161; GPU peso zero. Fase 3 aberta.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T14:51:55-04:00 — supervisor SRAM 4×8

- A2 v7 DATA1 rise setup piloto SS 50ps/10fF, 3 casos preparados, admissão M1 SHA256 06cef5fa5007834c71e16f255c728526a52df49e4b285ec63549b9410acf183c; manifesto 8f999d384ef2a40873d39c3416be73b82a85eebb6542afe386c9ba6d69136b2d; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T14:30:36-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 0bc60680aed72ba35c81cd1cbc1eb05f5aab9da9; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T14:28:15-04:00 — supervisor SRAM 4×8

- M1 A3 FF 8,5/8 ns: PASS; recibo 8e35b0c648f86090cb5bd368af9be9745d97c1b9f63db108e887405cb62bcca7. Diagnóstico sem Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T14:08:22-04:00 — supervisor SRAM 4×8

- M1 A3 TT 8,5/8 ns: PASS; recibo 7c1257e71ce9445e50bb8e9517b829c0f379703718bb1f8ccb08ec1e3b496141. Diagnóstico sem Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T13:54:34-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 343e8521456bdf17ca5ea13d42429d884f66efbf; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T13:48:18-04:00 — supervisor SRAM 4×8

- M1 A3 SS combinado 8,5/8 ns PASS (8/8 leituras, sete gates, 1.196,248 s, exit 0, horizonte 253 ns), replay independente idêntico, SHA256 0ff9b82e9c549971bfb774061e2930b680640f3c93c1cbe89afe60a26cc6378d. TT e FF no mesmo período 16,5 ns preparados com fontes A1 verificadas, OMP8, 1,8 V/27 °C/50 ps/10 fF, 319 modelos por caso e regressão PASS; admissão ff75f286bfdf284fb24f72f053062112dc307368146f08639c33c3d170d20afa. Fila integrada ao supervisor, TT seguido de FF mesmo se um resultado for inconclusivo; sem qualificação Fmax. M2 segue FF DATA2 conforme heartbeat 13:44:09, SHA cf281bf6. GPU peso oficial zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T13:35:32-04:00 — supervisor SRAM 4×8

- M1 A3 SS-high8.5ns-low8ns: PASS; recibo 0ff9b82e9c549971bfb774061e2930b680640f3c93c1cbe89afe60a26cc6378d. Piloto diagnóstico, sem limite Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T13:15:02-04:00 — supervisor SRAM 4×8

- M1 piloto A3 combinado 8,5/8 ns admitido após replay, 319 modelos e regressão PASS (admissão 4c1ac19349c47c3b1df15367f23027a499e18c87e313ce8cc3b8d4f611fcb9d1), supervisor atualizado. M2 DATA1 +156 ps PASS reauditorado na M1 às 13:14, intervalo 30,999790 ps; coletor reconhece novo lote DATA2 publicado cf281bf6. Sem signoff.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T13:14:01-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA fccf427e11ce29070be3965b92e790922766ad09; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T13:13:46-04:00 — supervisor SRAM 4×8

- M1 A3 SS 8,375/10 INCONCLUSIVE reproduzido (SHA256 788112b02ef96f0760d39990f12dff040f2848903a81ac595bd5d0f2636f2b66), 1/8 leituras, simulação 1151,708 s exit 0; próximo 8,5/8 combinado preparado, admissão aguarda lock do supervisor durante coleta. M2 DATA1 +156 PASS remoto (setup medido -156,037300 ps), coleta independente pendente; DATA2 FF -4000/+156/+187 publicado cf281bf6, 292 hashes e 319 modelos por caso verificados, sem transferir limite de DATA1. GPU peso zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T12:52:05-04:00 — supervisor SRAM 4×8

- M1 A3 SS-high8.375ns-low10ns: INCONCLUSIVE; recibo 788112b02ef96f0760d39990f12dff040f2848903a81ac595bd5d0f2636f2b66. Piloto diagnóstico, sem limite Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T12:32:51-04:00 — supervisor SRAM 4×8

- M1 A3 SS 8,25/10 ns INCONCLUSIVE confirmado por replay independente (SHA256 e165bcd367d8cc8211201bb8c97b1a0f2b20487e19be6a9f4fbe00129b267f3a), 1/8 leituras, sem limite inferior elétrico válido. 8,375/10 ns admitido com 319 modelos e regressão PASS (admissão cfc410098806d8458019001eec7b0618b23dc63781d8058559a0ef9d4c8f8942); supervisor atualizado sob lock. M2 DATA1 FF +125 PASS/+187 FAIL reproduzidos na M1, intervalo 61,999666 ps; +156 ps publicado em 88aa3a83, 272 hashes e 319 modelos conferidos, adoção remota ainda a confirmar. GPU peso zero. Demais gates, 8×8/32×8 e marcos permanecem pendentes conforme plano.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T11:48:44-04:00 — supervisor SRAM 4×8

- M1 A3 SS-high8.25ns-low10ns: INCONCLUSIVE; recibo e165bcd367d8cc8211201bb8c97b1a0f2b20487e19be6a9f4fbe00129b267f3a. Piloto diagnóstico, sem limite Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T11:37:37-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 9d2e1d5deac37368f09975e83a0f5f32dd0fb53f; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T11:29:00-04:00 — supervisor SRAM 4×8

- M1: A3 SS 8,5/10 ns PASS, 8/8 leituras, 1171,03 s; admitido piloto 8,25/10 ns (319 modelos e regressão verificados), recibo fd666809d8cee3941c0ecbcfa3608beb4be6a91938382186d663806b7d67525d. 8/10 permanece inconclusivo; sem qualificação de Fmax.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T11:00:52-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA f8554efe4802e3b8e43de9aaf823f5bb98f72c0e; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T10:29:57-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 4b9324a394ccc846014979a938eabb3663c216f4; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T10:10:26-04:00 — supervisor SRAM 4×8

- M1 A3 SS-high8.5ns-low10ns: PASS; recibo 5e512992010fdc5353c03dd3c05a8cc4d36672b9499581d58b3fb72e014b6001. Piloto diagnóstico, sem limite Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T09:54:25-04:00 — supervisor SRAM 4×8

- M2: fronteira FF DATA0 +156 PASS / +187 FAIL, largura 30,999752 ps, alvo piloto ≤50 ps cumprido; observador v4 reproduziu ambos os resultados integralmente salvo identidade do observador. Novo piloto DATA1 FF -4000/+125/+187 ps, 292 hashes de insumos e 319 modelos por caso verificados, handoff d5a7a31d3aadd9ce58d2f6221b2b9253a09b78c68a2c500684dbfbd7261c5564 publicado em df66a94b; coletor registrado. Adoção M2 pendente de heartbeat. M1 SS 8,5/10 ns em execução; GPU sem peso oficial. Preservar 8/10 inconclusivo e 8/8 pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T09:50:23-04:00 — supervisor SRAM 4×8

- M1 A3 SS 8.5/10 ns admitido após revalidar 10/8 e 9/10 PASS, 319 modelos e regressão do observador. Recibo d79b533cda13f3e388430b5c870c18a43dac37324bf1328d690b9c67208e994a. Piloto diagnóstico, sem qualificação Fmax.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T08:02:14-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 678b52ec58bd4c6d4ce31558a0299b392a73ce04; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T07:43:08-04:00 — supervisor SRAM 4×8

- M1 A3 SS-high9ns-low10ns: PASS; recibo cfddb4d77fc9d997b3804c000f6985e2c680cc26fc3a15eb75dbbb2bc690c4f9. Piloto diagnóstico, sem limite Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T07:24:33-04:00 — supervisor SRAM 4×8

- A3 SS 10/8 ns PASS, 1236,553 s; 8/10 permanece INCONCLUSIVE. Novo piloto independente 9/10 ns com 319 modelos verificados, regressão PASS e admissão SHA256 9c91f09dcdd2ed79e46d8e56ff8a8008a9c9ee8d6c41d98f481945d5faca3f34; supervisor iniciou monitor OMP8. M2 +187 FAIL em -187,036161 ps reauditorado; +125 PASS em -125,036403 ps, fronteira 61,999758 ps. +156 preparado, 272 arquivos e 319 modelos verificados, handoff 5fab550de88e08a340ddfc8b7b22b10203756eb598de040f5a9bc69d1e6dd625 publicado em 3369a41133057680092619fb649afbe88cff1b58, adoção pendente de heartbeat. Coletor atualizado. GPU peso zero. Preservados casos e locks anteriores.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T00:35:11-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 99e53a8ab2a8ad5aa804d4358952d3fe65807603; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-13T00:16:38-04:00 — supervisor SRAM 4×8

- M1 A3 independente SS-high10ns-low8ns: PASS; recibo aee2be47436ab8f9de8f79cb7eb89bdedf2a25730a3848ede689f44df55e3674. 8/10 permanece INCONCLUSIVE; 8/8 exige revisão.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T23:56:10-04:00 — supervisor SRAM 4×8

- M1 A3 8/10 ns permanece INCONCLUSIVE (1/8 leituras, gates de clock/modo/protocolo/retenção válidos); hashes de entradas, simulação e ondas dos dois casos anteriores verificados. Admissão independente 10/8 ns SHA256 45aa06822223588235df5392008013625ae6bc7232b202505aa03350d56aa9d0, ngspice PID 1007107 observado às 23:55. 8/8 aguarda revisão. M2 bisseção +187 ps, fronteira +125 PASS/+250 FAIL, 272 arquivos e 319 modelos verificados; alocação 92ac3cd58e884e6442e21eb8f2a133aca208082c91000388f8823e4ed43bf4b7 publicada em 3fad4a19871f920e524b8df30652e2167178972e; adoção e resultado ainda pendentes. Coletor M1 preparado. Preservados resultados anteriores, locks e peso GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T17:50:39-04:00 — supervisor SRAM 4×8

- M1 A3 SS-high8ns-low10ns: INCONCLUSIVE; recibo 070b6dd67b7e044eb3af731560a5d228a05b3741f9d680b7615841682caa4a97. Piloto diagnóstico, sem limite Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T17:27:10-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 8a841ea7cc877d4d5166484a00fdfe25dc71dbe9; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T17:22:49-04:00 — supervisor SRAM 4×8

- M1 A3 SS-high10ns-low10ns: PASS; recibo c9287429a145e9c46cc13be42ccd1a1b60fe12d5fe42cf5d1094a16ddd661f55. Piloto diagnóstico, sem limite Fmax qualificado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T16:59:07-04:00 — supervisor SRAM 4×8

- Às 16h58 Manaus, M1 A3 SS high/low 10/10 ns iniciou ngspice PID 892086, locks scheduler/EDA ocupados pelo supervisor 891328; três variantes 8/10, 10/8 e 8/8 ns aguardam execução sequencial após PASS auditado. M2 heartbeat 16h57:03 confirmou adoção 4b320cdb e RUNNING_V7_A2_FF_BRACKET125; resultado pendente. Após +125 ps, coletar/reproduzir e preparar próximo midpoint FF se necessário até largura <=50 ps. Nenhum resultado A3 promovido.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T16:58:17-04:00 — supervisor SRAM 4×8

- M1 A2 hold SS DATA0/fall: fronteira 31.000 ps (+31 FAIL / +62 PASS), setup TT 32 ps e SS 31 ps; A3 quatro pulsos SS 10/10, 8/10, 10/8, 8/8 ns admitidos com 319 modelos por caso, replay SS -4000 ps e quatro relógios sintéticos PASS, detecção de bordas ausentes/duplicadas, monitor OMP8 qualificado. Manifesto 3c4968f1a6decf2cef9f602811e943862b70920933a3be425670c98204625e7b; admissão 02d4a4f5820b766680e98e5e369d4f37c51f82ce9de88cacc27633760ebeb572. Fonte preservada; janela de leitura limitada antes do próximo controle. Replay -1000 ps rejeitado como referência por corrente transitória de DATA0. Supervisor executa em ordem, uma EDA por host, exige revisão se inconclusivo. M2 FF +125 ps publicado em 4b320cdb, após +250 FAIL auditado; adoção ainda não confirmada. A1 27/27, 7884 medidas, provisório; demais arcos e A3/A4/A5/A6/SNM/MC/Liberty/STA/reprodução/aceite e 8x8/32x8 pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T08:48:58-04:00 — supervisor SRAM 4×8

- A2 SS DATA0 hold: fronteira 31.000 ps; recibo 729515999c67be2e6a82bd3f2684c0dae521f13abc6cb5f0ef2c79302abc57ac. Outros arcos e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T08:47:26-04:00 — supervisor SRAM 4×8

- M1 hold SS DATA0 +31 ps: FAIL; hold 31.027303 ps; largura 31.000 ps; recibo 065f9ae69f9b2670b28e026a82ef889bf7c4990eda47d4fed3b6c120794ca46e.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T08:22:51-04:00 — supervisor SRAM 4×8

- M1 hold SS DATA0 +62 ps: PASS; hold 62.027357 ps; largura 62.000 ps; recibo 34cbf80935f8ca0ea5e0552c52309cd1c3b093d6cd84140eb1f0c43c4fa11f19.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T08:17:30-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA b2834c99087a438b961397318384000bd46a9cbf; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T07:57:28-04:00 — supervisor SRAM 4×8

- M1 hold SS DATA0 +125 ps: PASS; hold 125.027240 ps; largura 125.000 ps; recibo ab6b859e75614dab7b7213b9c999944e36f8e0781b7bc5f398430df8ee2a3abd.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T07:39:57-04:00 — supervisor SRAM 4×8

- M1: bisseção hold SS DATA0 +125 ps admitida (a303a44057dca62d9cb98016f9430338a487c004c4fdc476a5b5ac4a5d913cc0), ngspice PID 665136 em execução desde 07:33 sob lock exclusivo. M2: lote FF setup +250 ps publicado fast-forward e ref confirmada e851f458621bbb38bd3cf05e7c8c93b5dea7f72c; 319 modelos verificados, 272 entradas pinadas e comparação com o deck +500 ps confirma alteração única do PWL HOST0 de 150,500/150,550 para 150,250/150,300 ns. Push padrão falhou por ausência de credencial HTTPS; recuperado pelo helper Git Credential Manager do supervisor. Única ocorrência de whitespace herdada em cópia selada, byte idêntico à anterior (17fa65fbebea25ec4715609c7a4e131872afce6770e93b3a15f3774075936be6), preservada. A3: gerador isolado tools/phase3_4x8_v7_a3_pilot.py, quatro bancadas SS high/low 10/10, 8/10, 10/8, 8/8 ns, manifest aca38ea182f073b81c7d02ef0669693d3ba5f6f3abcc9e5f30dcd0967a2325f8. Duas preparações idênticas, relógio e janelas checados; host release fall+1 ns para separar ownership. Diagnóstico sem admissão: requer observador de período variável, replay e preflight de modelos antes de EDA. Sem alterar evidências anteriores ou iniciar EDA concorrente. Acompanhar heartbeat M2 para confirmar adoção; ref publicada não prova execução. Próximo: observar hold/FF e refinar, implementar observador A3 com janelas dependentes de clock.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T07:33:08-04:00 — supervisor SRAM 4×8

- M1 hold SS DATA0: FAIL elétrico +0 ps (0,027326 ps) e PASS +250 ps (250,027419 ps), hashes conferidos. Implementada bisseção automática isolada até 50 ps, com replay dos anchors e validação de hashes a cada ponto. M2 coletor preparado para FF +250 ps.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T01:16:36-04:00 — supervisor SRAM 4×8

- M1 hold SS DATA0 v2: nova observação produzida; conferir recibo e fronteira antes do próximo offset.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-12T00:52:21-04:00 — supervisor SRAM 4×8

- Prioridade CPU M1 solicitada pelo usuário. Hold SS DATA0/fall v2 +0 ps admitido, manifesto 45f11777070b7d0dcdb6dc23b3aa2d9ea5912c1f645add8cb5c7d1b3ddcf9ad4, admissão acc5d81d9afc23cf8ee574b116acf80e8318f4b945480eb900d9ece78feb46ca; 319 modelos; replay dos dois PASS +2000/+250 ps e regressão do observador aprovado. Novo teste na M1 via supervisor com lock exclusivo; preservar propriedade FF setup da M2 (heartbeat 00:50, ociosa), pacote +250 ps ainda não publicado. Não duplicar EDA.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-11T12:33:56-04:00 — supervisor SRAM 4×8

- A5 v7 potência estática FF: MEASURED, 0.342318 µW; gates {'deselected_clock_low': True, 'controls_high': True, 'host_disconnected': True, 'retention_32_bits': True, 'post_hold_readback': True}; recibo ae8459d36947a1d33c855254e9ca978bfd9e1bb0196549296cd014a0cebccd05. Capacitância efetiva e domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-11T12:08:36-04:00 — supervisor SRAM 4×8

- A5 v7 potência estática SS: MEASURED, 0.066968 µW; gates {'deselected_clock_low': True, 'controls_high': True, 'host_disconnected': True, 'retention_32_bits': True, 'post_hold_readback': True}; recibo 046c9ece09a2a5b8828ecefe004172d652c2e629e8cbb60e97e951e174fb56e0. Capacitância efetiva e domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-11T11:23:30-04:00 — supervisor SRAM 4×8

- A5 v7 potência estática TT: MEASURED, 0.073810 µW; gates {'deselected_clock_low': True, 'controls_high': True, 'host_disconnected': True, 'retention_32_bits': True, 'post_hold_readback': True}; recibo 187bbb0b548e15ceee86817f86696373d1cb4f4f6d6347422627a4f8450784ef. Capacitância efetiva e domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:51:13-04:00 — supervisor SRAM 4×8

- SNM v7 convergência 0,5 mV: {'CONVERGED': 18, 'REFINEMENT_REQUIRED': 0, 'ERROR': 0}; recibo 375b59fdc1cf96f6cded9bafebbc92461864ec6df2d7324a906237bcc0646ccf; aceite de domínio e MC pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:49:50-04:00 — supervisor SRAM 4×8

- SNM v7 malha 0,5 mV FF: {'status': 'DIAGNOSTIC_ONLY', 'cases': {'tt-hold-1001': 'CONVERGED', 'tt_mm-hold-20001': 'CONVERGED', 'tt_mm-hold-20002': 'CONVERGED', 'tt-read-1001': 'CONVERGED', 'tt_mm-read-20001': 'CONVERGED', 'tt_mm-read-20002': 'CONVERGED', 'ss-hold-1001': 'CONVERGED', 'ss_mm-hold-20001': 'CONVERGED', 'ss_mm-hold-20002': 'CONVERGED', 'ss-read-1001': 'CONVERGED', 'ss_mm-read-20001': 'CONVERGED', 'ss_mm-read-20002': 'CONVERGED', 'ff-hold-1001': 'CONVERGED', 'ff_mm-hold-20001': 'CONVERGED', 'ff_mm-hold-20002': 'CONVERGED', 'ff-read-1001': 'CONVERGED', 'ff_mm-read-20001': 'CONVERGED', 'ff_mm-read-20002': 'CONVERGED'}, 'receipt_sha256': None}; convergência diagnóstica, aceite pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:47:45-04:00 — supervisor SRAM 4×8

- SNM v7 malha 0,5 mV SS: {'status': 'DIAGNOSTIC_ONLY', 'cases': {'tt-hold-1001': 'CONVERGED', 'tt_mm-hold-20001': 'CONVERGED', 'tt_mm-hold-20002': 'CONVERGED', 'tt-read-1001': 'CONVERGED', 'tt_mm-read-20001': 'CONVERGED', 'tt_mm-read-20002': 'CONVERGED', 'ss-hold-1001': 'CONVERGED', 'ss_mm-hold-20001': 'CONVERGED', 'ss_mm-hold-20002': 'CONVERGED', 'ss-read-1001': 'CONVERGED', 'ss_mm-read-20001': 'CONVERGED', 'ss_mm-read-20002': 'CONVERGED', 'ff-hold-1001': 'PREPARED', 'ff_mm-hold-20001': 'PREPARED', 'ff_mm-hold-20002': 'PREPARED', 'ff-read-1001': 'PREPARED', 'ff_mm-read-20001': 'PREPARED', 'ff_mm-read-20002': 'PREPARED'}, 'receipt_sha256': None}; convergência diagnóstica, aceite pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:45:40-04:00 — supervisor SRAM 4×8

- SNM v7 malha 0,5 mV TT: {'status': 'DIAGNOSTIC_ONLY', 'cases': {'tt-hold-1001': 'CONVERGED', 'tt_mm-hold-20001': 'CONVERGED', 'tt_mm-hold-20002': 'CONVERGED', 'tt-read-1001': 'CONVERGED', 'tt_mm-read-20001': 'CONVERGED', 'tt_mm-read-20002': 'CONVERGED', 'ss-hold-1001': 'PREPARED', 'ss_mm-hold-20001': 'PREPARED', 'ss_mm-hold-20002': 'PREPARED', 'ss-read-1001': 'PREPARED', 'ss_mm-read-20001': 'PREPARED', 'ss_mm-read-20002': 'PREPARED', 'ff-hold-1001': 'PREPARED', 'ff_mm-hold-20001': 'PREPARED', 'ff_mm-hold-20002': 'PREPARED', 'ff-read-1001': 'PREPARED', 'ff_mm-read-20001': 'PREPARED', 'ff_mm-read-20002': 'PREPARED'}, 'receipt_sha256': None}; convergência diagnóstica, aceite pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:43:33-04:00 — supervisor SRAM 4×8

- A5 v7 potência estática FF: MEASURED, 0.399227 µW; gates {'deselected_clock_low': True, 'controls_high': True, 'host_disconnected': True, 'retention_32_bits': True, 'post_hold_readback': True}; recibo 0ba27178886dd976dff8c5139839347b75448be2235b1ffe0e05a3ec7bfb74ba. Capacitância efetiva e domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:25:15-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 278ba24f207d58bf31d7f48b6a636cde43dd19e1; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:22:26-04:00 — supervisor SRAM 4×8

- A5 v7 potência estática SS: MEASURED, 0.138776 µW; gates {'deselected_clock_low': True, 'controls_high': True, 'host_disconnected': True, 'retention_32_bits': True, 'post_hold_readback': True}; recibo 4c87d0c90a258b10608f7ebf1cd896c7470c34a43402fb0c3d90a86145466cc5. Capacitância efetiva e domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T23:03:44-04:00 — supervisor SRAM 4×8

- A5 v7 potência estática TT: MEASURED, 0.133828 µW; gates {'deselected_clock_low': True, 'controls_high': True, 'host_disconnected': True, 'retention_32_bits': True, 'post_hold_readback': True}; recibo db17b7051f5544e68f543aa95d79fd46ed1aff6a0bd04b9d0179e5eebd870a34. Capacitância efetiva e domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T22:54:28-04:00 — supervisor SRAM 4×8

- GPU v7: revalidados hashes do par startup SS; CPU 162.69 s, GPU 201.09 s, 878 solves. Perfil prepare 2.954 s, factor 16.843 s, solve_copy 11.362 s (soma 31.159 s). Erro normalizado máximo interpolado V/I 0,000396346/0,000001326994, grade nativa diferente. A economia idealizada de todo o tempo perfilado ainda não cobre a diferença de 38.40 s; investigar custo fora dessas etapas e equivalência funcional completa antes de novo benchmark. GPU peso zero, lock M1 ocupado pelo A5.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T22:53:15-04:00 — supervisor SRAM 4×8

- M2 retomada confirmada por heartbeat 22:50:01 Manaus, checkout 31fcffd2ca59d90f4151be140418143c3a02b9fe, RUNNING_V7_A2_FF_BRACKET500, ngspice PID 303147, 99,7% CPU; ponto +500 ps pendente de recibo. M1 A5 TT continua sob lock; nenhuma duplicação.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T22:52:47-04:00 — supervisor SRAM 4×8

- SNM v7: preparados e validados 18 decks de convergência em 0,5 mV, mesmos modelos/PEX/seeds e topologia do piloto selado; manifesto c5dc45ebdb70a792af1377eed5531c1f0135c36803f09fff95b75f6168845fb0. Fila M1 após A5 sob lock EDA, reanálise independente; diferença de até 1 mV como critério diagnóstico proposto, sujeito a aceite do domínio. Sem interrupção do A5 TT.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T22:51:11-04:00 — supervisor SRAM 4×8

- SNM v7: replay offline independente dos 18 VTCs selados, 11 resultados anteriores reproduzidos e sete recuperados por interseções lineares e pontos fixos R(L(x))=x; três raízes coincidentes em cada caso, sem novos decks ou alteração do recibo original. Recibo 9bf0cc2bc659f579b09efe753da9bce9d87be24a99d7fe074e2a332ab28e3abd DIAGNOSTIC_ONLY_REPLAY_18_OF_18. Convergência em malha fina, aceite de domínio e Monte Carlo de produção pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T22:47:01-04:00 — supervisor SRAM 4×8

- M1: A5 TT potência estática iniciada com PID ngspice 63321, locks scheduler/EDA mantidos; SS/FF preparados. Git fsck --no-reflogs --no-dangling sem erros após recuperação dos objetos vazios. M2: quatro pilotos FF reauditorados no SHA b0f85e78, 3 PASS/1 FAIL (fronteira 0 a +1000 ps); alocação isolada +500 ps publicada na branch worker2, handoff SHA256 ae9af74e4844b28353ed6e084402d8ec63199f7ebe07f073e732803455837758, 319 modelos verificados. Aguardando heartbeat de execução. Status M1 inclui A5; coleta inclui família nova. Diff check da cópia selada indica um espaço final histórico em analyze_ss.py; mantida identidade byte a byte, scripts novos passam diff check.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T22:40:57-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA b0f85e78e91b032f902707ee34b5548a9e60181f; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T07:31:38-04:00 — supervisor SRAM 4×8

- SNM v7 piloto 11/18 medidas; recibo SHA256 6151a3062b98b3e7240fe7b720f2ceb6d1e06afc6ff672521b020807514efc02. MC de produção e aprovação do domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T07:30:23-04:00 — supervisor SRAM 4×8

- SNM v7 piloto FF: {'status': 'PILOT', 'cases': {'tt-hold-1001': 'MEASURED', 'tt_mm-hold-20001': 'MEASURED', 'tt_mm-hold-20002': 'MEASURED', 'tt-read-1001': 'MEASURED', 'tt_mm-read-20001': 'ERROR', 'tt_mm-read-20002': 'MEASURED', 'ss-hold-1001': 'MEASURED', 'ss_mm-hold-20001': 'MEASURED', 'ss_mm-hold-20002': 'MEASURED', 'ss-read-1001': 'ERROR', 'ss_mm-read-20001': 'ERROR', 'ss_mm-read-20002': 'ERROR', 'ff-hold-1001': 'ERROR', 'ff_mm-hold-20001': 'ERROR', 'ff_mm-hold-20002': 'ERROR', 'ff-read-1001': 'MEASURED', 'ff_mm-read-20001': 'MEASURED', 'ff_mm-read-20002': 'MEASURED'}, 'receipt_sha256': None}; domínio 1,8 V/27 °C; 319 modelos; terminais clamped.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T07:28:34-04:00 — supervisor SRAM 4×8

- SNM v7 piloto SS: {'status': 'PILOT', 'cases': {'tt-hold-1001': 'MEASURED', 'tt_mm-hold-20001': 'MEASURED', 'tt_mm-hold-20002': 'MEASURED', 'tt-read-1001': 'MEASURED', 'tt_mm-read-20001': 'ERROR', 'tt_mm-read-20002': 'MEASURED', 'ss-hold-1001': 'MEASURED', 'ss_mm-hold-20001': 'MEASURED', 'ss_mm-hold-20002': 'MEASURED', 'ss-read-1001': 'ERROR', 'ss_mm-read-20001': 'ERROR', 'ss_mm-read-20002': 'ERROR', 'ff-hold-1001': 'PREPARED', 'ff_mm-hold-20001': 'PREPARED', 'ff_mm-hold-20002': 'PREPARED', 'ff-read-1001': 'PREPARED', 'ff_mm-read-20001': 'PREPARED', 'ff_mm-read-20002': 'PREPARED'}, 'receipt_sha256': None}; domínio 1,8 V/27 °C; 319 modelos; terminais clamped.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T07:26:39-04:00 — supervisor SRAM 4×8

- SNM v7 piloto TT: {'status': 'PILOT', 'cases': {'tt-hold-1001': 'MEASURED', 'tt_mm-hold-20001': 'MEASURED', 'tt_mm-hold-20002': 'MEASURED', 'tt-read-1001': 'MEASURED', 'tt_mm-read-20001': 'ERROR', 'tt_mm-read-20002': 'MEASURED', 'ss-hold-1001': 'PREPARED', 'ss_mm-hold-20001': 'PREPARED', 'ss_mm-hold-20002': 'PREPARED', 'ss-read-1001': 'PREPARED', 'ss_mm-read-20001': 'PREPARED', 'ss_mm-read-20002': 'PREPARED', 'ff-hold-1001': 'PREPARED', 'ff_mm-hold-20001': 'PREPARED', 'ff_mm-hold-20002': 'PREPARED', 'ff-read-1001': 'PREPARED', 'ff_mm-read-20001': 'PREPARED', 'ff_mm-read-20002': 'PREPARED'}, 'receipt_sha256': None}; domínio 1,8 V/27 °C; 319 modelos; terminais clamped.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T07:25:41-04:00 — supervisor SRAM 4×8

- M1 setup SS DATA0 rise 50 ps/10 fF: PASS offset +281 ps, FAIL +312 ps (setup efetivo -281,035469/-312,035476 ps), intervalo 31,000008 ps. M2 último heartbeat 04:05:13, três FF PASS (-4000/-1000/0 ps), +1000 pendente na última publicação; estado atual remoto não confirmado. SNM 0/18 por erro de execução 127 (ngspice ausente do PATH); preservado recibo 0811f8915675eec0af09c4cc475704e7d44f69752afda54976bd894d580df8dd. Binário da imagem confirmado /opt/ngspice/ngspice-44.2/bin/ngspice, 18 decks retry validados, manifesto fe5c9c0f36383f2743af859174738fcbae8b508f38de8ea6b6a82b0859ed9593; retry integrado ao supervisor. A5 potência estática 3 decks preparados, manifesto a025c5891d25265424d32045bc2f4f447c171173870278c008ef91a2118dc916, aguardam regressão offline e admissão. GPU peso zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T04:44:55-04:00 — supervisor SRAM 4×8

- A2 DATA0 SS rise setup: BRACKET_OBSERVED; recibo SHA256 a0c558b62b32a3f617b999d5737cc0edd8623f5d8d26644171da07a7bcaa8399. Demais pinos, bordas e condições pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T04:43:38-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup-+281ps: PASS, setup efetivo -281.03546874469345 ps, duração 1200.74 s, observação SHA256 17e0e04744d4fd0f285827fee9e9999b7ad03e2deadc4847cee28c14f6c76900, simulação SHA256 0486ed4c580102693a1b8a3159cadfd82398cbffa2715eeb56459b2e2b86d8fd.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T04:22:40-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup-+312ps: FAIL, setup efetivo -312.03547631458264 ps, duração 1222.26 s, observação SHA256 b84ec0f0d847cb0d1c69cb921100417a515252ce7be15d4cdb399c4019c4fb37, simulação SHA256 e970ce231ea3a0619e4fb571fb95cce13ab0bb948ef5222853f07410fff7d002.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T04:01:20-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup-+375ps: FAIL, setup efetivo -375.03581120104116 ps, duração 1237.93 s, observação SHA256 b989fec7f7ba185152394f07e8a2e8cd820105e41ba93d9f02ed4bc372d1184c, simulação SHA256 cfc19ce84c2a425a3e1b287f1d492bb19405b0c47a6f55dafba2700a3fddcc8d.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:52:23-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 3072c2d4e89834f8a77e55696a9a2e27b2d346c7; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:39:48-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup-+250ps: PASS, setup efetivo -250.0358282164943 ps, duração 1224.05 s, observação SHA256 82e890d07cf459635a59386b6f521ffac111895c667663f84f0f64006cf61b65, simulação SHA256 e4d9761d67398837f6c6ba03a4f88031c338d9dee393cfabccaab3d2d24df9b0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:22:00-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 503577f4b8bb51d98575bcf5a9905996bc4ee85b; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:18:27-04:00 — supervisor SRAM 4×8

- SNM v7 piloto 0/18 medidas; recibo SHA256 0811f8915675eec0af09c4cc475704e7d44f69752afda54976bd894d580df8dd. MC de produção e aprovação do domínio pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:17:11-04:00 — supervisor SRAM 4×8

- SNM v7 piloto FF: {'status': 'PILOT', 'cases': {'tt-hold-1001': 'ERROR', 'tt_mm-hold-20001': 'ERROR', 'tt_mm-hold-20002': 'ERROR', 'tt-read-1001': 'ERROR', 'tt_mm-read-20001': 'ERROR', 'tt_mm-read-20002': 'ERROR', 'ss-hold-1001': 'ERROR', 'ss_mm-hold-20001': 'ERROR', 'ss_mm-hold-20002': 'ERROR', 'ss-read-1001': 'ERROR', 'ss_mm-read-20001': 'ERROR', 'ss_mm-read-20002': 'ERROR', 'ff-hold-1001': 'ERROR', 'ff_mm-hold-20001': 'ERROR', 'ff_mm-hold-20002': 'ERROR', 'ff-read-1001': 'ERROR', 'ff_mm-read-20001': 'ERROR', 'ff_mm-read-20002': 'ERROR'}, 'receipt_sha256': None}; domínio 1,8 V/27 °C; 319 modelos; terminais clamped.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:15:55-04:00 — supervisor SRAM 4×8

- SNM v7 piloto SS: {'status': 'PILOT', 'cases': {'tt-hold-1001': 'ERROR', 'tt_mm-hold-20001': 'ERROR', 'tt_mm-hold-20002': 'ERROR', 'tt-read-1001': 'ERROR', 'tt_mm-read-20001': 'ERROR', 'tt_mm-read-20002': 'ERROR', 'ss-hold-1001': 'ERROR', 'ss_mm-hold-20001': 'ERROR', 'ss_mm-hold-20002': 'ERROR', 'ss-read-1001': 'ERROR', 'ss_mm-read-20001': 'ERROR', 'ss_mm-read-20002': 'ERROR', 'ff-hold-1001': 'PREPARED', 'ff_mm-hold-20001': 'PREPARED', 'ff_mm-hold-20002': 'PREPARED', 'ff-read-1001': 'PREPARED', 'ff_mm-read-20001': 'PREPARED', 'ff_mm-read-20002': 'PREPARED'}, 'receipt_sha256': None}; domínio 1,8 V/27 °C; 319 modelos; terminais clamped.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:14:38-04:00 — supervisor SRAM 4×8

- SNM v7 piloto TT: {'status': 'PILOT', 'cases': {'tt-hold-1001': 'ERROR', 'tt_mm-hold-20001': 'ERROR', 'tt_mm-hold-20002': 'ERROR', 'tt-read-1001': 'ERROR', 'tt_mm-read-20001': 'ERROR', 'tt_mm-read-20002': 'ERROR', 'ss-hold-1001': 'PREPARED', 'ss_mm-hold-20001': 'PREPARED', 'ss_mm-hold-20002': 'PREPARED', 'ss-read-1001': 'PREPARED', 'ss_mm-read-20001': 'PREPARED', 'ss_mm-read-20002': 'PREPARED', 'ff-hold-1001': 'PREPARED', 'ff_mm-hold-20001': 'PREPARED', 'ff_mm-hold-20002': 'PREPARED', 'ff-read-1001': 'PREPARED', 'ff_mm-read-20001': 'PREPARED', 'ff_mm-read-20002': 'PREPARED'}, 'receipt_sha256': None}; domínio 1,8 V/27 °C; 319 modelos; terminais clamped.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T03:13:21-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup-+500ps: FAIL, setup efetivo -500.0358190045004 ps, duração 1503.92 s, observação SHA256 6e646bd92025273a94aed169ea2389618ea4e1f5c3f137af40e4b6a3aafac9ba, simulação SHA256 b5005d1598cf10a7d8b475f55b1810727c70c4cec28073aa83b035f16840dc94.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:51:26-04:00 — supervisor SRAM 4×8

- S1/S2 v7: reextração 32/32 bitcells (192 MOS únicos) com igualdade de topologia, papéis e parâmetros em relação ao recorte v6 clamped; reauditoria de 480 VTCs mismatch (240 Hold/240 Read) e 6 nominais por hashes/replay. Biblioteca histórica combined/continuous 18 arquivos difere da v7 ngspice 319 arquivos, portanto sem promoção automática das medidas. Piloto v7 18 decks (6 nominal + 12 mismatch TT/SS/FF) 1,8 V/27 °C, linha0/bit0, modelo pinado 319/319 e seis seções verificadas, manifesto b00dd0f9bc99c396ff328644b0112da1ff0339b753946dc55cf13b7bb06004ba, auditoria histórica 987dc78e25fbb9f4b697393524e4654a4363697308b231777398b1130174cb60; agendado em três rodadas por corner entre os jobs A2 SS, sem interromper caso ativo. Corrigida incompatibilidade hashlib.file_digest do Python 3.10 da imagem durante preparação, reutilizados inputs parcialmente preparados conferidos. MC de produção e domínio/aceite pendentes. Piloto SS A2 3 PASS e +1000ps FAIL; bisseção automática iniciada. GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:48:33-04:00 — supervisor SRAM 4×8

- A2 DATA0 SS: decisão de refinamento SHA256 7de3787cd5f8124ec72d53f3e3dbc28f06e927e9136c42073aa5f348c08d0535; busca até largura de 50 ps com observações verificadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:48:01-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA fc806b7617aad56c81a3d3a1bcfe0ece98994412; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:47:19-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup-+1000ps: FAIL, setup efetivo -1000.035718762212 ps, duração 1551.07 s, observação SHA256 ec40a5e62d87bfbd71a90d3b1d0b471433dd3980f54410ada91b693c5fa13185, simulação SHA256 d782af903dd4bfe7f0f282461b67f40f8af077790ef85200e5c7233ce24d0e97.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:38:34-04:00 — supervisor SRAM 4×8

- A1 v7 reaproveitamento offline A4/A5: 27/27 condições, 7884 medidas observadas (25 compactas e dois nominais TT/FF), recibo SHA256 e9f62e69287cfad8a20a878e1fa1a0e073864a4cf40944c9c63efe0a70481b94; tDATA_ENABLE e tDATA_DISABLE 1296 cada, 3 controles x 2 estados x 8 bits x 27 condições; energia/potência 1620 medidas, timing acesso/CLK/slew 3672. Candidato e recibos conferidos, 319 modelos por caso, sem nova simulação. Domínio 1,8 V/27 C/50 MHz e grade slew/carga; A4 requer aceite de critérios, A5 potência estática com CLK parado e capacitância efetiva pendentes, A3 Fmax/pulsos não comprovados. NOT_CHARACTERIZED, signoff_achieved=false.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:36:24-04:00 — supervisor SRAM 4×8

- M1 SS piloto: três PASS revalidados com hashes de waveform, currents, preflight e simulação; +1000 ps ainda em execução PID 1150054. M2 FF piloto confirmado pelo heartbeat 02:33:42 Manaus, checkout 7b85278e037d72f49e5e3dc2b28a45f68371015e, PID 233547, primeiro caso -4000 ps em execução. Refinamento SS automatizado no próximo tick após piloto, script SHA256 ba5f1e6fba8b7b35c9b7edddcb4daf7d75e03886d4d95ff841561bb723509d2c; testes offline de bisseção, expansão limitada +2000/+4000 ps, monotonicidade e encerramento sem FAIL observado aprovados; admissão de cada caso exige 319 modelos e recibo próprio. Nenhum job interrompido. P5 PROVISIONAL; P10 INCOMPLETE; GPU peso 0; NOT_CHARACTERIZED; signoff_achieved=false.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:20:33-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup-+0ps: PASS, setup efetivo -0.03569246666082029 ps, duração 1545.51 s, observação SHA256 d3a3ee0571bd81e2d00121d3fbc09d2d58d1078e081289c62a0373f22b2d6591, simulação SHA256 e9a7e69afbe288a7200749bc5090a7bdc1e83b2396339e3e273e322056f6aaca.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T02:13:09-04:00 — supervisor SRAM 4×8

- A2 v7 DATA0 rise setup FF: alocação de quatro pontos 50ps/10fF à M2 serial publicada em 7b85278e; handoff SHA256 1749eaa58ab4db75a6021e307d03494ba52fce7c06d83405d5fb934f5c13c3a6; manifesto 4dca0a5cdc29c0f24022646c1debe2972239e0516bc1968ad1442e9455946ef6. Check de 319 modelos por caso PASS na imagem fixada; replay independente do observer v3 reproduziu exatamente SS -4000ps PASS. Supervisor M2 e coletor M1 integrados; aguardando heartbeat de ativação remota. A1 27/27; TT bracket 32 ps; GPU peso 0. Processo SS M1 preservado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T01:53:57-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup--1000ps: PASS, setup efetivo 999.9642786937688 ps, duração 1277.51 s, observação SHA256 6bd8f46bd2c934b1747bc789c6d4c34a2df65d91eca9749688ef58050ee3e603, simulação SHA256 acdf3a7430aa89dd53b6fd9a824f966b97ceca9b595f42a1d6193979fceedcdb.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T01:31:48-04:00 — supervisor SRAM 4×8

- A2 v7 SS-DATA0-rise-setup--4000ps: PASS, setup efetivo 3497.2145324802777 ps, duração 1305.82 s, observação SHA256 82e2a6d402b507e35e73c4dd8b3143c64094486b7a4b27287bffc99afab41054, simulação SHA256 d29ab684d90081343b1ffdfd74d250f7241ff73e13088e12c6f2e66b895c18e6.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T01:09:56-04:00 — supervisor SRAM 4×8

- A2 v7 DATA0 rise setup piloto SS 50ps/10fF, 4 casos preparados, admissão M1 SHA256 5dcd5a7f723de2a691406a3759dbc8bf216728b87b99cbf68425354119252d59; manifesto 04541e5c8b73c1c220a0062b498dfb0f001479bf8438d54c184b1621af44ac18; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 27/27 auditados; A2 TT nominal bracket 32 ps; GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T01:01:03-04:00 — supervisor SRAM 4×8

- A2 DATA0 TT rise setup: bracket observado -250.035955 a -218.035926 ps, largura 32.000029 ps; recibo SHA256 1126a6f388fc31d3ce29ac4256682900f29d01a650de78c62f7a41440b7a9694. Demais pinos, bordas e corners pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T00:59:46-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup-+218ps: PASS, setup efetivo -218.03592564591986 ps, duração 1295.28 s, observação SHA256 b5ed891f388bb93c8e24b5f8809485d7c59d32184fdb2787dae239905856457a, simulação SHA256 783abf5ea76d0d281c5a0d414bdc9e17ab633afdeff561b8fe88bc2f81ab26b2.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T00:37:36-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 8f72a5ddf7eb0c43c6179d8617a9a02576a0d375; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T00:37:02-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup-+187ps: PASS, setup efetivo -187.0359868827669 ps, duração 1278.73 s, observação SHA256 15f76bbb2d307edbbc05fc2a63572924623378a5ef388b33698d3a887ed417b5, simulação SHA256 ee9976ec6fa39d7ec4c096802ac18b38d79910d88e235efd2d5e610130c49c61.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-10T00:14:35-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup-+125ps: PASS, setup efetivo -125.03609501415501 ps, duração 1322.57 s, observação SHA256 37ffd141eb5945068a307323782f7f45b0d21394dc3185fda28bc1c6a8173cd6, simulação SHA256 8651e4d22c2d9fca322ae04a06385db6ccf6332f80c389bc65d23061653b385e.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T23:51:11-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup-+250ps: FAIL, setup efetivo -250.0359549928155 ps, duração 1232.40 s, observação SHA256 9c242fa0a8c7dc804bf709afcd04242b0a50963c5fb7a8b6b87555d1135f46d7, simulação SHA256 bb1ea8865baccba6620a15d9c097471eaac576f7122baab9631c15dabcf5b220.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T23:29:10-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup-+500ps: FAIL, setup efetivo -500.036128784778 ps, duração 1366.62 s, observação SHA256 c68a09935a64b4c48d46bf2c51378677a361c485c858a18b588a5af23725813d, simulação SHA256 a747c36b6368b5b995f48329a8367e9fe9ba6ec8b6dd0775107c1b4798125bc5.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T23:14:59-04:00 — supervisor SRAM 4×8

- M2: heartbeat 2026-12-09T23:14:21-04:00 confirmou execução TT-25ps-5ff no SHA 3fb6084697efbf66d5e5aa76ba8f3767f82af316, PID 192248, elapsed 04:32, CPU 99,7%, EDA ocupado. M1: A2 DATA0 rise setup +500 ps PID 883167, 8 threads, transiente 54,2615/305,5 ns, locks exclusivos. A1 26/27 observado; reprodução pendente de recibo. GPU peso zero. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T23:11:46-04:00 — supervisor SRAM 4×8

- M2: publicada alocação exclusiva para reproduzir TT-25ps-5ff (recibo externo ausente, deck original verificado), SHA remoto 3fb6084697efbf66d5e5aa76ba8f3767f82af316, alocação SHA256 0b35ddbb951a5099836162b2f9148ef3fea66fa99be7ddccfd477428fd6a7544, preflight SHA256 fa02ede4f1f51486b3fd18dbe0d0748cf23d0131fcfb12ceef2d53ba6c1331c3. Sete TT prévios preservados; supervisor atualizado, coleta independente preparada. Confirmação de execução depende do heartbeat M2. M1 iniciou refinamento A2 +500ps com 319 modelos verificados; GPU peso zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T23:05:59-04:00 — supervisor SRAM 4×8

- A2 DATA0 TT: reauditoria v3 preservou 3 PASS e resolveu INCONCLUSIVE como FAIL com recuperação do estado anterior verificada. Limites efetivos -1000.036166 a -0.036140 ps; decisão SHA256 2d724cff7e89bf7127a05e1a076210d4f6d47953a60e9561219d52e325c32dd0; busca por bisseção até 50 ps.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T20:30:25-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup-+1000ps: INCONCLUSIVE, setup efetivo -1000.0361659989699 ps, duração 1174.57 s, observação SHA256 dd3ec95060e5a320ea3f28a0cd3c71f0c502abae7131da1fafc7105d3fb5433d, simulação SHA256 44845b5a4593e277bd2fb760a09b2ed4b4d0cf2f7f16b6a052ae1bcf7f261eaf.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T20:09:30-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup-+0ps: PASS, setup efetivo -0.03613952874455698 ps, duração 1180.87 s, observação SHA256 3952cbdbcac78a076f4125e289a8ca84644434160c78140441d4e11630b73001, simulação SHA256 78b3c4bb02b8a25d06fbc0635fadb25488a946d7346aecd803ee5b5ad59af5fb.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T19:48:34-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup--1000ps: PASS, setup efetivo 999.9638888776393 ps, duração 1193.15 s, observação SHA256 1b6f24410f4ecfb9c75ced8b668a10379f182cb666a9098442f71e753f3ad20e, simulação SHA256 350806925af9350873968fb31ca8856412967b59e0f25a3abbea0979da22998d.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T19:27:21-04:00 — supervisor SRAM 4×8

- A2 v7 TT-DATA0-rise-setup--4000ps: PASS, setup efetivo 3497.2145260595034 ps, duração 1246.63 s, observação SHA256 453b21f0594b1e887d731fe1d0b02209a5c820e0f6a6990839db42003002103d, simulação SHA256 4ca9de95c09c506224900817de0c6530db0120cbbf1a1284a6dcb5257c482c48.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T19:06:06-04:00 — supervisor SRAM 4×8

- A2 v7 DATA0 rise setup piloto TT, 4 casos preparados, admissão M1 SHA256 f3dbc14f50af6198ab8d2417a1ea9919039d062f2cef57bcd42d9534f5842cce; manifesto 3434131f5a5e7f13c7d2f14f02005c5538577941de2fb73b22d59ea3fafd5f8e; regressão offline PASS; 319 modelos verificados por caso; OMP8. A1 26/27, TT-25ps-5ff externo pendente; M2 7/7 TT coletados. GPU peso 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T18:17:11-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 023b00f864a5848b68174b4547b6e270a3ae3b6b; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T16:51:31-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 9ef5c51d9918ca2e45c3f31f85aed0a8400dcb9e; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T16:06:42-04:00 — supervisor SRAM 4×8

- M1 v7 FF-100ps-20ff: OBSERVED, exit 0, tempo 3148.01 s; recibo SHA256 267cdd981dc6be15a529516faa8113c1a70d012bcbdd76f3bdb4709bb4ae6cdc, ZIP SHA256 40352a998b717ef9f9587898d3ef96f50d726441e3dc1e62a623bdef74487566; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T15:29:51-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA b4c789e85980ca0eee5193c5ba9f070834c673da; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T15:11:50-04:00 — supervisor SRAM 4×8

- M1 v7 FF-100ps-10ff: OBSERVED, exit 0, tempo 3274.31 s; recibo SHA256 17add6d4babdd231dd1f77bc3b69677fdf1e64c157908f9a815d517e3930ede6, ZIP SHA256 0686c4ffae99e7221a05b1130a6bfef3345ef6c678378c2df1183c16f72f8e0c; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T14:14:59-04:00 — supervisor SRAM 4×8

- M1 v7 FF-100ps-5ff: OBSERVED, exit 0, tempo 3133.01 s; recibo SHA256 527938ecc53c2ba1d9f1c8f82d9b02dd138fb93d4da1075d82daef1e240b48ee, ZIP SHA256 528b279ddff44a9c3fa072b1e96e6e34893b387426b3a1954d9a32898b73a8d6; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T14:02:05-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA dba67cd48f5a8efe0f63fa4cdf6832534db21ac1; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T13:20:37-04:00 — supervisor SRAM 4×8

- M1 v7 FF-50ps-20ff: OBSERVED, exit 0, tempo 3356.93 s; recibo SHA256 99df459bf2b0f40e623e06214e9d940a5ac245963c9d631bbf5550497e3d5fe6, ZIP SHA256 c8a1c49666e077dc95a6ff0b1485b684e19e70ef77a7df2b80f11a23b8493dfb; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T12:46:00-04:00 — supervisor SRAM 4×8

- Rodada 09/12 12h42–12h46: M2 TT-50ps-5ff coletado no SHA 7d88820fa0f5d7512281b1685d17f8f247408052; review OBSERVED 516 PASS/32 ALREADY_VALID, 53188 amostras, receipt 134f4c8b12327533729738f749fffcaef00f704a5ee0dd0957c6a0e94689b159, onda 2cb4d4f628ac7867e0d1398342a861ea59579e1954b51a3ce6b15a08cf149b51. Heartbeat 12:35:17, 3/7 TT alocados, PID 47021 em TT-50ps-20ff, quatro pendentes incluindo ativo. M1 FF-50ps-20ff PID 4136606, 8 threads, 18m26s às 12:42:10, SS 9/9. Auditoria offline startup v7 CPU/GPU: 319 modelos e todos hashes dos recibos verificados; 132 amostras por modo, delta máximo da grade 3.5693e-13 ns, erros escalados bidirecionais máximos 3.9635e-4 tensão/multivetor e 1.327e-6 corrente, abaixo de 1 sob tolerâncias rel=1e-4, abs V=1e-8/I=1e-12. Recibo separado offline-grid-audit.json SHA 20a924aa5581e9c1549bcba6217b19e663005dba7cba36da53d0308c91c96cf4, replay determinístico. 878 perfis: prepare 2.954s, factor 16.843s, solve/copy 11.362s; grupos de timing sobrepostos. CPU 162.69s, GPU 201.09s (0.809x), equivalência nativa continua inconclusiva; peso oficial 0. Nenhuma EDA adicional iniciada. A2/A3 preparação a partir dos inputs v7; recibo TT-25ps-5ff externo ainda ausente nos ZIPs locais.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T12:36:37-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 7d88820fa0f5d7512281b1685d17f8f247408052; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T12:22:35-04:00 — supervisor SRAM 4×8

- M1 v7 FF-50ps-5ff: OBSERVED, exit 0, tempo 3265.09 s; recibo SHA256 9aea4d87a89319431472f18f283324cd4599e12937ed66e4fc5a369e7816896e, ZIP SHA256 d68b385d5635685f3143af1ab301c1fed0daa3a2f65af7a8554ac44774371dd1; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T11:25:37-04:00 — supervisor SRAM 4×8

- M1 v7 FF-25ps-20ff: OBSERVED, exit 0, tempo 3233.53 s; recibo SHA256 35aa083a7793e91768a41c60a9c99cc633b7a12caedcb5125b579d7d3adc16a4, ZIP SHA256 6741b54370e59a20af7296a03d5bf84b89434dc5e620d2eb90e0432d4594fabd; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T11:11:17-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA f06ad69842ad249971d91fcdc14f32c7d472575c; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T10:35:15-04:00 — supervisor SRAM 4×8

- M2 retomada confirmada por heartbeat remoto 2026-12-09T10:28:00-04:00 (PID 12706, 99,2% CPU, TT-25ps-20ff em execução; 1/7 TT alocados publicado e reauditado). M1 SS 9/9 revisados concluídos; FF-25ps-10ff concluído e reauditado às 10h29, FF-25ps-20ff em execução OpenMP8 (PID 3984607 às 10h35). GPU v7 segue inconclusiva, peso oficial zero. Sem erros no supervisor M1; manter filas v7.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T10:29:24-04:00 — supervisor SRAM 4×8

- M1 v7 FF-25ps-10ff: OBSERVED, exit 0, tempo 3154.56 s; recibo SHA256 2865a919175022a3a20431570da393b4dd382d3bc84bf924a656d4170241ae36, ZIP SHA256 016813cc03379367dbfc7537f9bfbdd5d87b1bd635961aa653e6b371b3b7e0fa; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T09:39:26-04:00 — supervisor SRAM 4×8

- M2 recuperada conforme terminal do usuário de 09h38:27: tentativa TT-25ps-20ff interrompida arquivada com SHA256SUMS, imagem pinada e sete preflights com 319 modelos conferidos; timer reativado, supervisor PID 12002, runner 12069, container 12650, ngspice PID 12706 (96% CPU, 1 thread), nova execução TT-25ps-20ff iniciada às 09h38. Heartbeat coletado na M1 ainda anterior à recuperação (09h31:56); aguardar publicação automática e reauditar novo recibo. M1 grade OMP8: {'SS-25ps-10ff': 'OBSERVED', 'SS-25ps-20ff': 'OBSERVED', 'SS-50ps-5ff': 'OBSERVED', 'SS-50ps-20ff': 'OBSERVED', 'SS-100ps-5ff': 'OBSERVED', 'SS-100ps-10ff': 'OBSERVED', 'SS-100ps-20ff': 'OBSERVED', 'FF-25ps-5ff': 'OBSERVED', 'FF-25ps-10ff': 'ATTEMPT', 'FF-25ps-20ff': 'PREPARED', 'FF-50ps-5ff': 'PREPARED', 'FF-50ps-20ff': 'PREPARED', 'FF-100ps-5ff': 'PREPARED', 'FF-100ps-10ff': 'PREPARED', 'FF-100ps-20ff': 'PREPARED'}. GPU peso oficial zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T09:37:30-04:00 — supervisor SRAM 4×8

- M2: terminal fornecido pelo usuário confirma pull bem-sucedido da imagem v7 pelo digest pinado e preflight dos sete casos com 319 modelos SKY130A verificados. Timer worker2 pausado; nenhum ngspice observado. TT-25ps-20ff interrompido às 04h10, com simulation.json e currents.dat vazios, waveform.dat 40 MiB, ngspice.log 875 KiB e attempt/progress presentes. Preservar os seis arquivos de saída em diretório de recuperação com SHA256; manter entradas seladas, revalidar preflight e retomar pelo supervisor após arquivamento. Recuperação elétrica e execução M2 ainda não confirmadas.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T09:34:28-04:00 — supervisor SRAM 4×8

- M1 v7 FF-25ps-5ff: OBSERVED, exit 0, tempo 3141.35 s; recibo SHA256 ee6a52c9989462abad9abd36bafd72194787d9713dd14daf8f6b540d5db7151e, ZIP SHA256 1be46aa7d9394c2418180ae6c2cefce4de984458e0202ad8bad5a5cefbf69042; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T09:00:33-04:00 — supervisor SRAM 4×8

- M2 DESKTOP-P4UHIV5: terminal fornecido pelo usuário às 08h52:57 confirma dois novos boots, heartbeat recuperado às 08h51:44 (commit f2d01caab01b836eadb3b97fd732f1b3b393ff87), checkout 5fa7caf5 e serviço worker2 exit 1 às 08h52:42 por Docker image inspect: No such image, digest sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8. Sem ngspice no snapshot; 16 GiB RAM disponível, 860 GiB livres; TT 1/7 OBSERVED, seis PENDING. Recuperação indicada no host M2: verificar contexto Docker, restaurar imagem pelo digest, checar preflight e preservar eventual tentativa interrompida TT-25ps-20ff antes da repetição; reativar timer e confirmar processo/heartbeat. Causa da ausência da imagem e recuperação ainda não verificadas. M1 às 08h59: nove SS revisados concluídos, FF-25ps-5ff em execução OpenMP8 (PID 3838958), manter supervisor; GPU peso zero. V6 encerrada. Não redistribuir TT sem conciliar a M2.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T08:39:56-04:00 — supervisor SRAM 4×8

- M1 v7 SS-100ps-20ff: OBSERVED, exit 0, tempo 2885.26 s; recibo SHA256 4243a7398e2db53c38513cf4190142e8caad75f9f7bc3c8e11bf29b5ac98e655, ZIP SHA256 13321408ff70b831976add3ad1b3a404e4e27679b32f2c0ea7917dcb0877d569; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T07:50:12-04:00 — supervisor SRAM 4×8

- M1 v7 SS-100ps-10ff: OBSERVED, exit 0, tempo 3025.43 s; recibo SHA256 c7f607b7b36c959432c5bb96bd742a159afd770e6f5018b67e797d90be1e98b7, ZIP SHA256 f91165cc6641b50e19c1e52d37722ab3b6ee49f2a9bb18a73ac9377120fd63fb; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T06:57:55-04:00 — supervisor SRAM 4×8

- M1 v7 SS-100ps-5ff: OBSERVED, exit 0, tempo 2830.51 s; recibo SHA256 0d052457bc298160434527c3162ddeb80d07831e4d7f81fb278c3c6deedb3414, ZIP SHA256 6fd8cb28295d0d73a3471ebc03ba95db361e0ec8b4fe8a77ab8677080cd090ce; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T06:08:19-04:00 — supervisor SRAM 4×8

- M1 v7 SS-50ps-20ff: OBSERVED, exit 0, tempo 2777.99 s; recibo SHA256 8f726006c792cda3153281684a67cd057fe851aa08a22933a786474b754ce181, ZIP SHA256 7521b0cd19fd203fe44890ec6555bae52c9a83f56999d53b460e7ffd8db11d8a; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T05:19:31-04:00 — supervisor SRAM 4×8

- M1 v7 SS-50ps-5ff: OBSERVED, exit 0, tempo 2732.41 s; recibo SHA256 7c3c0b57e9ab37b635ef5594179461db2e25d507e1e0f14d5c54f3bca564d560, ZIP SHA256 600e8923ce0a5e23d21072e2c9166f19b517fcc7131efcb1db381f05f10695c8; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T04:31:34-04:00 — supervisor SRAM 4×8

- M1 v7 SS-25ps-20ff: OBSERVED, exit 0, tempo 2826.62 s; recibo SHA256 fb18fc9a9484f39ef8ec89122c90e0fd10e4d70d7c487ebb49f621dd0f039d84, ZIP SHA256 055c077f917e473f1f7b3013cc4c4c96b594d09c6dfc85382af9a42aa410d279; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T03:41:48-04:00 — supervisor SRAM 4×8

- GPU v7 startup CPU/cuDSS: INCONCLUSIVE_OR_FAILED_STARTUP_EQUIVALENCE; recibo SHA256 5a4549cbc435c0fed49292906a82f4cecafcb8d196d171a0539e18f6d4a07e3c; peso oficial zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T03:34:36-04:00 — supervisor SRAM 4×8

- M1 v7 SS-25ps-10ff: OBSERVED, exit 0, tempo 2891.32 s; recibo SHA256 9a3b450dbe6474a3d54017e36e494ea2f65dd48e31dcf98dfde063adb2741cc1, ZIP SHA256 e8061a03f84eaef5f279d7a08c34784b11e09e3bcb054771a26a3004ef36c39b; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T02:50:23-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 5fa7caf5e82c9a9bf5fa7814023ec04bb9a001b9; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T02:44:36-04:00 — supervisor SRAM 4×8

- Grade SS/FF OMP8 versionada e liberada após equivalência integral e ganho: manifesto 81202e812beb0fae0080d676d400a307808828bffa3311472357d3000f001d56.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T02:44:36-04:00 — supervisor SRAM 4×8

- V7 OpenMP benchmark: {'status': 'QUALIFIED_OMP8', 'controlled_electrical_equivalence': True, 'speedup': 1.1838083035885267, 'minimum_speedup': 1.15, 'baseline_wall_s': 3397.60856310901, 'benchmark_wall_s': 2870.0665072289994, 'baseline_receipt_sha256': 'd5fbc60ba20507315971e101fe82a8b274a6dcbc7cd38256f1231494457cdb1d', 'benchmark_receipt_sha256': '02bced3e79f349d71d3a49a79b64d5315d704de6e544614683b9993e0f35c10c', 'baseline_review_sha256': '4a2769526a4ee06006846eb1db3cc8c545862926db366d02c5d23f1063c11794', 'benchmark_review_sha256': 'c856852c6acf8934f9d21c7b10e68454613bf7fac5e6869d244d953ce10016d4'}; recibo SHA256 a11610ca4cd5e95394f079c45c1e6678054a8f6e0884f66782a96fd350bf7783.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T02:43:28-04:00 — supervisor SRAM 4×8

- M1 v7 SS-50ps-10ff: OBSERVED, exit 0, tempo 2870.07 s; recibo SHA256 02bced3e79f349d71d3a49a79b64d5315d704de6e544614683b9993e0f35c10c, ZIP SHA256 b46a60ba22087effe578878c8a9b4067f4779459811ce6335fdb7a2ab01567d1; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T01:53:00-04:00 — supervisor SRAM 4×8

- M1 v7 SS-25ps-5ff: OBSERVED, exit 0, tempo 3482.96 s; recibo SHA256 3ff2db21afd0a138929d52e4d3169b022fae85d29488df2009f29f368d740c7f, ZIP SHA256 af22db345de701c567bb4aa32bdc16ea2ae76bd5fa00315d7a7951fa3a4eb6d9; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T01:18:18-04:00 — supervisor SRAM 4×8

- M2 migração v7 confirmada: último recibo v6 TT/DATA1_fall_setup_-1000ps FAIL SHA256 ac7c1e7c0bf940d4587d58e6745d2928b23d31adf91be748c1ba9c88aad96889, commit db84e39083120bd8df10c16dae20ec08a6aaff46, reauditoria e ack 01:13:04; 6 PASS, 8 FAIL, 2 INCONCLUSIVE preservados, 368/384 cancelados para agendamento. Handoff 6a15ca0768da3c2ffd638df7191d78f697877bcb, alocação SHA256 b67c20b59960cab5cc5546a7f61fc36baa5211e9967848602854d001f0a021e9, heartbeat 01:13:43 RUNNING_V7_TT, PID 19893, sete TT alocados; coleta confirmou árvores históricas no novo SHA às 01:17:18. M1 SS-25ps-5ff revisado OMP1 PID 3159962 às 01:17:41, 24m16s, CPU 99,5%, RSS 1721752 KiB, lock EDA e scheduler mantidos. GPU v7: integração do comparador startup ao supervisor concluída nesta rodada, py_compile e 3/3 testes de elegibilidade/despacho sem EDA/duplicidade PASS. Preflight SHA256 37f72632d7d2d2a5f5bd2143974dde4209a36d2fd5e9617964be3d6378d03b2f, ambiente f03aec579d170a632d8c1bcd32ee7cdad84458ca84c86090638fb0b7f7b8d64b, 319 modelos. Após decisão OMP8, um par diagnóstico 2 ns pode ser selecionado sob lock exclusivo; não houve execução GPU nesta rodada, peso zero. Próximos: selar SS atual, benchmark OMP8, continuar grade SS/FF e coletar TT M2; diagnóstico GPU após benchmark, sem promoção. Sem commit/push das alterações M1.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T01:13:04-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA db84e39083120bd8df10c16dae20ec08a6aaff46; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T01:08:18-04:00 — supervisor SRAM 4×8

- Política v7 exclusiva reiterada pelo usuário: cancelar todos os casos v6 ainda pendentes após drenar o único caso M2 ativo, sem apagar evidências nem alterar os recibos históricos. M2 heartbeat 2026-12-09T01:03:33-04:00 RUNNING_DATA_QUEUE, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed; última contagem v6 auditada {'PASS': 6, 'FAIL': 7, 'INCONCLUSIVE': 2, 'PENDING': 369}, cancelamento final após fronteira e confirmação da migração. Comparador diagnóstico v7 SS-50ps-10ff preparado: dois decks idênticos derivados do piloto selado, somente horizonte reduzido a 2 ns; KLU e cuDSS no mesmo binário e imagem, 319 modelos conferidos no container, dependências verificadas, preflight 37f72632d7d2d2a5f5bd2143974dde4209a36d2fd5e9617964be3d6378d03b2f, ambiente f03aec579d170a632d8c1bcd32ee7cdad84458ca84c86090638fb0b7f7b8d64b. Peso oficial GPU 0; comparação ainda não executada. Integração automática ao supervisor não executada: chamada bloqueada pela plataforma; CPU v7 permanece ativa e coleta M2 automática.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T01:05:11-04:00 — supervisor SRAM 4×8

- Encerramento v6 autorizado pelo usuário: novos jobs CPU/GPU v6 desativados no supervisor M1, preservando runners, 27 auditorias locais e evidências M2 ({'PASS': 6, 'FAIL': 7, 'INCONCLUSIVE': 2, 'PENDING': 369}, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed). Campanha exclusiva v7 PEX ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9; M1 SS revisado ativo, sem interromper PID 3159962; M2 aguarda fronteira/ack automático (heartbeat 2026-12-09T00:58:28-04:00 RUNNING_DATA_QUEUE, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed); sete TT reservados no handoff, nenhuma duplicidade. GPU v6 retirada, comparador v7 pendente, peso 0. Supervisor verificado por py_compile e 3/3 checks offline de seleção e bloqueio de fallback.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T00:54:40-04:00 — supervisor SRAM 4×8

- OMP8 inicial falhou antes de iniciar ngspice: IndexError em Path(__file__).resolve().parents[1], monitor montado em /phase3_omp.py, exit 1. Fallback iniciou SS-25ps-5ff OMP1 PID 3159962; preservar execução. Retry versionado com mount /opt/phase3_omp.py, manifesto 5847841925b977b8cc994f87637037bcfab9664cfbb629ff05ace8c2490439e0, monitor a88eafaba02e43d03c18eeceb2726ec51f85c2368c155bb7d8d5fd613aa16a64. Importação CLI no container pinado exit 0, py_compile e identidade verificados. Após conclusão OMP1, supervisor prioriza replay OMP8; se qualificado, grade inclui somente casos ainda não executados, com recibos OMP1 conferidos. Erro e manifesto iniciais preservados; equivalência/ganho ainda pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T00:52:52-04:00 — supervisor SRAM 4×8

- Benchmark OMP8 indisponível: Command '['docker', 'run', '--rm', '--pull', 'never', '--network', 'none', '--mount', 'type=bind,source=/home/danilo_cunha/projetos/ueletronica/projeto-sram/build/phase3/leonardo_v7_execution_20261208,target=/work', '-w', '/work', '--user', '1000:1000', '--mount', 'type=bind,source=/home/danilo_cunha/projetos/ueletronica/projeto-sram/tools/phase3_4x8_v7_openmp.py,target=/phase3_omp.py,readonly', '--init', '--cpus', '8', '--memory', '3g', '--memory-swap', '3584m', '--entrypoint', 'python3', 'isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8', '-B', '/phase3_omp.py', 'monitor', '/work/build/phase3/compact_sweep_v7_omp8_benchmark_20261208/SS-50ps-10ff/SS']' returned non-zero exit status 1.; manter grade CPU1, preservar tentativa.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T00:52:46-04:00 — supervisor SRAM 4×8

- Piloto SS revisado v7 aprovado: 3397.61 s, exit 0, 49/49 verificações, 516 PASS + 32 ALREADY_VALID, 24/24 tDATA_ENABLE recuperadas, gate grade=True, reauditoria SHA256 4a2769526a4ee06006846eb1db3cc8c545862926db366d02c5d23f1063c11794, recibo SHA256 d5fbc60ba20507315971e101fe82a8b274a6dcbc7cd38256f1231494457cdb1d, ZIP SHA256 7659c078f7dc73df20fd79bd4e968952d179e452b00cf7e4b2b3cf670277465c. Próximo benchmark OMP8 automático (ganho mínimo 1,15 e equivalência integral); fallback OMP1. M2 usuário confirmou download da imagem pinada e pausa do timer na fronteira v6; heartbeat 2026-12-09T00:48:17-04:00 RUNNING_DATA_QUEUE, SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed, aguardando publicação e ativação TT. GPU peso zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-09T00:52:25-04:00 — supervisor SRAM 4×8

- M1 v7 SS-50ps-10ff: OBSERVED, exit 0, tempo 3397.61 s; recibo SHA256 d5fbc60ba20507315971e101fe82a8b274a6dcbc7cd38256f1231494457cdb1d, ZIP SHA256 7659c078f7dc73df20fd79bd4e968952d179e452b00cf7e4b2b3cf670277465c; reauditoria {'PASS': 516, 'ALREADY_VALID': 32}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T23:52:07-04:00 — supervisor SRAM 4×8

- M1 v7 SS-25ps-20ff: PARTIAL, exit 0, tempo 3668.81 s; recibo SHA256 ddd16ff39f9e1b249b5792b2a1c9c9bfa49377a40b83f378b2371be6f41dbd1f, ZIP SHA256 033d28f97e83fefe6ff9f969e6e38ee62f7fe6609113cd05b48fb68b90baff87.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T23:44:04-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 6696dabf98d84cd5cdd0f5a549615155b1ebfeed; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T23:37:56-04:00 — supervisor SRAM 4×8

- OpenMP v7 preparado: piloto completo revisado SS-50ps-10ff é baseline OMP1; único replay OMP8 em bancada isolada altera somente set num_threads, afinidade e limite CPU. Manifesto 255ea0c40d0f0eacb4d4c5f8b0d204694f3790a01d90c6927ac6c128a8c20c12; monitor 728cb9e837abfe685b7f3ff8658dc23be5464802d15bf7c2c543ec4b22bb1035. Imagem ngspice44.2 KLU contém libgomp. Piloto precisa passar integralmente antes do benchmark. Decisão de aceleração: exigir waveform/currents idênticos, revisão funcional/métricas idêntica e speedup >=1,15; se aprovado gerar grade OMP8 isolada de oito SS e oito FF, senão manter OMP1. A preparação alternativa 16/16 passou preflight com 319 modelos por caso em workspace temporário; 6/6 testes de seleção/fallback passaram sem EDA. Comparação elétrica e tempo OMP8 ainda pendentes. GPU peso zero. M2 migração depende de iniciar script no host DESKTOP-P4UHIV5; a coleta e confirmação de SHA são automáticas na M1.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T23:34:00-04:00 — supervisor SRAM 4×8

- Reordenação A1 v7 autorizada: M1 termina SS-25ps-20ff ativo, depois piloto SS-50ps-10ff revisado (manifesto c061782c13bccee4caa41aa0e5ffd3875cb0362d83ca14fde236f8922292e493); oito SS revisados (manifesto 6cf009281de0cc9c3bd01f42647e1b9ab0735949e936c6b65147aa00ace473b0) somente elegíveis com 49/49 checks, 24/24 tDATA_ENABLE e cobertura 548 PASS/ALREADY_VALID. Três SS anteriores reauditorados com 492 PASS, 32 ALREADY_VALID, 24 NOT_CHARACTERIZED. M2 sete TT reservados, pacote verificado 330 arquivos, SHA b67c20b59960cab5cc5546a7f61fc36baa5211e9967848602854d001f0a021e9, branch handoff 87087399 (alocação 6c2397ee); migração ainda pendente da execução local M2 na fronteira v6. Coleta M2 624020ca em 23:26:19, 14/384 recibos (5 PASS, 7 FAIL, 2 INCONCLUSIVE) e ADDR1_fall_hold_+1000ps PASS revisado. Confirmação M1 publicada em ref independente 3d63ea1138a2f71aa4c9936cc2f474c53e17fe41; timer sram4x8-collect ativo. GPU permanece peso zero; OpenMP8 exige comparação v7, a imagem possui libgomp e deck fixa num_threads=1.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T23:26:19-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 624020ca4839aa489fe749c53ee8daa81647fde0; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T22:48:24-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 2c7fc8edcb618b216fe79e631037fd845e5c7094; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T22:46:02-04:00 — supervisor SRAM 4×8

- M1 v7 SS-25ps-10ff: PARTIAL, exit 0, tempo 3536.25 s; recibo SHA256 3ba0874e99d88954631d566b23358ca428821a0bae9700012c26371c4cffe30f, ZIP SHA256 a861329161f5491053a9640f3a3e4ebc8665c02cbf52620357ad72792bc55e00.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T21:43:15-04:00 — supervisor SRAM 4×8

- GPU refinamento de pivotamento: COMPLETE_PIVOT_REPLAY; candidatos mais rápidos com residual válido []; recibo SHA256 2e04ff4d1c557cd340671fee5a3a91707c42eae768bd8bf3c7f83ecb25a924e5; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T21:39:43-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 967702af498df11522b71014a19e09c87efe68bf; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T21:37:26-04:00 — supervisor SRAM 4×8

- M1 v7 SS-25ps-5ff: PARTIAL, exit 0, tempo 3555.89 s; recibo SHA256 c3fe7323868853b79b8cf772dd9b59b4a7112d97de88214e282db5f6149ea390, ZIP SHA256 15a66722d8076648846fb88cc9832b4fe06785faba7bb43daacf945a9fc29832.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T21:00:33-04:00 — supervisor SRAM 4×8

- GPU: reauditoria offline das duas malhas temporais CPU/GPU (319 modelos e entradas idênticas), INTERPOLATED_TOLERANCE_EXCEEDED; desvios máximos 4,002 mV / 4,198 µA, tDIS 15,851 ps / tEN 24,392 ps; fatoração 823,665 s, solve/transfer 664,367 s, residual local 40,285 s; recibo SHA256 67350ecb7634528c284657fb47f1b0f16ed9c26d714637a7791c5b73f2f9c6f3. Nova rodada de 20 matrizes × 3 repetições × 5 modos (KLU, pivots 0,01/0,001/0,0001/0,00001) preparada, preflight SHA256 6c9097df33a2fbb3e44bc025ef46e09f81aad93f280bcbd09f38c1f7d0a1c8eb, integrada ao supervisor sob lock exclusivo; execução pendente do término da CPU ativa; GPU peso oficial zero. A recuperação SS v7 tem 46/49 checks e 492/548 métricas PASS; c15/c16/c17 falharam, 32 tREAD_INTERNAL e 24 tDATA_ENABLE NOT_CHARACTERIZED. M2 v6 permanece independente; migração v7 pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T20:35:19-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA d4e5735c754addc4bb75b5ecd651f7e39aa2674c; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T20:33:16-04:00 — supervisor SRAM 4×8

- M1 v7 SS-50ps-10ff: PARTIAL, exit 0, tempo 3445.62 s; recibo SHA256 2e1baa0ccc1d090ca3280243f9f383fb06e97d4598a78d5093c061cdaba782a4, ZIP SHA256 b15a1de8667e4ada2b82102a4d09ff58b57d061d9b104cbad3c5a9b1c7dcffd4.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T19:32:59-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA e0bf45d8a5e728060ed9908de8583e0e6c5a43e9; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T19:30:55-04:00 — supervisor SRAM 4×8

- GPU CSb SS 166,95 ns pivot 0.01: INCONCLUSIVE_OR_FAILED_FULL_EQUIVALENCE; tempo 2656.29 s; CPU/GPU 0.3205937604704306; recibo SHA256 ede3bb7665c2e493af9e31a204745e5dfc4bc1248d1a963c582f15aea1d0dc13; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T19:14:18-04:00 — supervisor SRAM 4×8

- Autorização do usuário em 08/12: candidate_480_v7 de Leonardo é a referência prioritária da SRAM 4×8 (infra 8d8613dd692ed708106bc3f83695dea3468d282c, PEX ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9). Nominal reauditado TT/FF 49/49 gates e 292/292 medidas; SS 31/49 e 205/292, replay SS c26 conjunto 8/8. Fila A1 isolada 24 casos, manifesto 482be7850936b30d6be5386a5f9970b6ef763c7f2d557883a3ae95cf26e92911; piloto TT-25ps-5ff publicado externamente, recibo ainda pendente de recuperação. Recuperação SS-50ps-10ff separada com sequência de controle 5 ns e habilitação host 3,5 ns, manifesto 1cebc0a1d78934a007099138cef0906c18cb9c02ed0d4e9b46f6a3b9c16f13c3; preflight dos 319 modelos verificado no ambiente local. Supervisor M1 seleciona recuperação SS, depois matriz v7, preservando v6. Execução exige imagem original pinada; download em curso e GPU v6 ainda ocupa lock. M2 segue v6 até coleta e transferência explícita de propriedade; nenhuma duplicação de v7. A0/A1 reauditar, A2 setup/hold, A3 Fmax/pulsos, A4 tri-state, A5 potência/capacitância, S1/S2 SNM/MC, A6 startup e Liberty; M4 14/12 e entrega 19/12. GPU peso oficial zero; qualificação de desempenho e equivalência permanece pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T18:19:56-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 9f536e6fb1d8f78593177782acba35b1ed4bb725; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T17:31:54-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 009412f5c8dfa2027ff126b3ba375a610df605fd; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T16:45:13-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 6888d0f82f91cd0ba6dc8a5d40bdff7fda83fd7f; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T16:29:39-04:00 — supervisor SRAM 4×8

- GPU startup pivot 0.01: PASS_OPTIMIZED_STARTUP_DIAGNOSTIC; tempo 181.68 s; CPU/GPU 1.0554271246147071; recibo SHA256 1cc19617783b13cc886156d83c9e0fa0ac9f26967263186a1e0221d3495ed118; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T16:25:33-04:00 — supervisor SRAM 4×8

- M1-06 captura pass_control: simulação SHA256 6b1c653d9b4b3fc25a0cd8092b18d9e06e90f119fe43f160145380c0fadd6cf5, auditoria SHA256 bbab44c7caf161330445636a62f89b3f5c4840601bc249c3f8c07ded68a1236a, exit 0; 4 ciclos, referência idêntica=True.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T15:58:20-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA dfa3f6a0434bc46a44256748ab4f07ddeafb2b35; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T15:56:26-04:00 — supervisor SRAM 4×8

- M1-06 captura din: simulação SHA256 58760bfb4e682383f0893ea75fb0f4f5709cecef08195489114906f90d1400d1, auditoria SHA256 db5b25cc6884f875c535ba6d31d7b41b6b53e05140b89468f1178426efe8de2b, exit 0; 4 ciclos, referência idêntica=True.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T15:51:54-04:00 — supervisor SRAM 4×8

- Reauditoria dos branches Leonardo: infra 8d8613dd692ed708106bc3f83695dea3468d282c e 8×8 0b578d1506951a0e6dc3bd198e73ec6477a2ad04. Nove ZIPs íntegros; recibo download_audit.json ca84c6c6c37a7bdf6e837607eed766e1dd7d43d167e6df92778bc1e638299831.
- 8×8 coordenada reauditoria offline PASS_REGRESSION: 102/102 ciclos, 384/384 bitcell/polaridade/corner, 24/24 ownership, 50 MHz/1,8 V/27 °C/10 fF. tACCESS TT 10,614705–10,856443 ns, SS 10,909673–11,233431 ns, FF 10,453739–10,648052 ns. Recibo 4df4754964f6476088b2b608d1e3bbe8b9992380e8b832a6a3560bbdb9407f73. Candidato M3; replicar metodologia causal com validação individual 16×8/32×8.
- 4×8 candidate_480_v7 é uma identidade física distinta, 480×270 µm contra v6 540×380 µm (-36,84%). Resultados publicados e diagnóstico SS c26 de controle/DATA conjunto orientam piloto v6; restauração consolidada interrompida por CONTINUIDADE.md divergente, reanálise de ondas 4×8 pendente. Restaurar em raízes separadas, manter baseline v6 e testar guardas, testemunhas e readback antes de qualificar.
- Estado observado às 15:47 Manaus: M1 DIN v2 PID 2391098 em 273,771/370 ns; PVT 27/27 auditados com FAIL/INCONCLUSIVE, sense 3/3, mode AUDITED_DIAGNOSTIC, pass_control PREPARED. M2 heartbeat 15:40:31 PID 1967908, SHA 6d6b5135cbb95ceadb0fc6cc39342d6e8f073452, 3 PASS/4 FAIL/2 INCONCLUSIVE/375 PENDING; 187 DATA e 42 ADDR elegíveis. GPU CSb SS CPU 851,59 s vs GPU 4250,91 s, equivalência inconclusiva, peso oficial zero.
- Próximos passos: concluir DIN/pass_control, revisar diagnóstico SS v6, continuar filas M2 sem duplicação, reauditar restante 4×8, adaptar observadores e validar 8×8/16×8/32×8. M4 14/12; entrega 19/12.
- Relatório com hashes, tempos, limites e decisões: docs/phase3_leonardo_reaudit_20261208.md.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T15:22:39-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 6d6b5135cbb95ceadb0fc6cc39342d6e8f073452; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T15:20:47-04:00 — supervisor SRAM 4×8

- M1-06 captura mode: simulação SHA256 2adf5e3e4ce9dfb6d59611ce076c4d726c196100e313398e80c5e8afd1808cad, auditoria SHA256 fc1c393db77bdfa751a8d06838b64d06a918f6262c3775f45e5105347718f764, exit 0; 4 ciclos, referência idêntica=True.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T14:57:37-04:00 — supervisor SRAM 4×8

- M1-06 captura v2: três preflights preparados e verificados com 319 modelos e 240 vetores por caso. Às 14:56:55, mode ativo PID 2353138, CPU 104%, RSS 1585356 KiB, locks EDA e supervisor mantidos; din e pass_control preparados. O deck liga DATA0..7 aos pinos físicos DUT_DATA0..7 por oito fontes ideais de 0 V (V_DUT0..7); os 16 valores no ponto operacional do log v1 coincidem por par. v2 observa o lado externo, eletricamente vinculado pela fonte ideal; preservar execução ativa e exigir auditoria do resultado antes de concluir diagnóstico, com observação direta dos pinos em revisão futura se necessária. M2 heartbeat 14:49:38 RUNNING_ADDR_REVISION, PID 1958089, 3 PASS/4 FAIL/2 INCONCLUSIVE/375 PENDING, SHA 4a4daeb02d0d3f279c73eec54558a06551311831; sem observação direta do host. GPU ociosa com peso oficial zero, aguardando janela exclusiva; pivot 0.01 permanece mais lento que KLU. Sem alteração nos decks ativos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T14:54:30-04:00 — supervisor SRAM 4×8

- M1-06 captura v1 mode INCONCLUSIVE: erro de exportação ngspice no such vector xdut.DATA0 após 1425,896 s, exit 0 sem waveform.dat; recibo SHA256 0612c9fc8b35d719b85c46dfbcee19bef4fe9c8f769b0f10fed036ae71352c38. Tentativa e scripts originais preservados. Revisão v2 usa v(DATA0..7) públicos e mantém os demais nós PEX, estímulos, binding e 319 modelos. Preflights mode=a3ad0930abaa6d352013c3cd911141920bf80694ac8e1b11779ebdafff41fdd1, din=ee8f6da1e5f349df3784b35848b24d9c1d3375d10f2c5f2441adcb0d840bd4ac, pass_control=14152f52260f95e17dfa8468b0eb624a73a4ba9a3131ab3b53b664dc57289d34. Supervisor apontado para v2, sem repetir os diagnósticos de corrente concluídos. Replays elétricos v2 pendentes. M2 3 PASS, 4 FAIL, 2 INCONCLUSIVE, 375 PENDING; ADDR revisão 1 PASS e 43 elegíveis; GPU peso zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T14:35:02-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 4a4daeb02d0d3f279c73eec54558a06551311831; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T14:07:41-04:00 — supervisor SRAM 4×8

- M1-06 sense current SS: diagnóstico auditado, simulação SHA256 00fb03e9a7e7b7ed54724049fb176792bd8e05482b08cedd20a990512adef14a, auditoria SHA256 e95ec27f9f2df97ef39b5f49d27178d9e20a82e86a1ee24f4981020c69a7836c, exit 0; 72 lanes. Preservar qualificação provisória.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T13:38:50-04:00 — supervisor SRAM 4×8

- GPU replay de pivotamento: COMPLETE_PIVOT_REPLAY; recibo SHA256 2aee326f2e2d691bf4631bcc20ae47faa608d2fbc999b95a4159f0878c256cc0; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T13:35:33-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 7b57aa82acbb3703cb92c84630538f1221ce1b01; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T13:33:36-04:00 — supervisor SRAM 4×8

- M1-06 sense current TT: diagnóstico auditado, simulação SHA256 cb2a2f0d49796659836b7d5428a56133fe15c084c6ac6c9415bcdfd815676fd6, auditoria SHA256 81fd4d1e6fa02856080d4c5c49f3e78a8641419662e612e17ee9dc853ba3013c, exit 0; 72 lanes. Preservar qualificação provisória.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T13:30:59-04:00 — supervisor SRAM 4×8

- M1-06 captura de modo/DIN: PEX v6 e binding pareados por identidade e terminais de 30839 componentes, bijeção de 8870 nós; aliases físicos comprovados no .ext. Mapa SHA256 370d988ccfdca4755d2daf3dc6b18d337a237c1747b77724e6aa1389255d54f0; 43 grupos, 240 vetores selecionados, 231 ausentes das ondas anteriores. Replays diagnósticos PREPARED, sem alterar o circuito/estímulos: mode=032f2e865db0abfbc7c75fa9eb4cac9148c2dfd44055243f9a76d24bf5792375, din=a96fee8d42eff4e24a2b24432d67baebf849a5f86ecb5a38dcc7129ddc4c337c, pass_control=d161de8e593a1ea0102e0ccea7d40048ee1a34dd4092fb111f98286445392dc3. Todos os 319 modelos validados em prepare/check; runner SHA256 5bbd36d437d468bc9c3eaa046906f1e7e6b13bb80b31bdd041ddef2676e4637f, auditor SHA256 20f5f78ca41675cfb1943c6f3b67efe676cee54ca88082e7a02cabf466041d9a. Supervisor CPU integra fila após diagnóstico de corrente SS, com auditoria de D/Q, CLK local e seleção do mux nos ciclos 2/3/8/10 e comparação das ondas comuns. Auditoria de replay ainda não executada. TT 330.76599999999996/370 ns; GPU pivot PREPARED peso oficial zero; M2 heartbeat 2026-12-08T13:28:06-04:00 RUNNING_ADDR_REVISION, remoto 0bb2e8669b32b08d02d9cfd1db5de57d97452c34, oficiais {'PASS': 2, 'FAIL': 4, 'INCONCLUSIVE': 2, 'PENDING': 376}. Sem erro operacional no snapshot. Preservada exclusão mútua EDA.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T13:05:14-04:00 — supervisor SRAM 4×8

- Corrigida a chamada da auditoria sense-current no supervisor M1 para executar via tools/sram-eda com caminho /work, mantendo o auditor e referência selados. FF 72/72 lanes com corrente, waveform idêntica à referência nominal, nove BL diferenciais negativos no tail20 (c15–c17), aproximadamente −12,86 a −3,33 mV; eventos tail20 entre −107,562 e −101,255 ps em relação a WL80, sem inferir limiar de regeneração ou aceitação B. Recibo FF 7f02b293035cc62ccbf15e5516f3d1439613cfe1a33098129d539f740faba598. TT iniciado 13:02:31 sob lock exclusivo, PID 2197494; SS preparado. GPU: replay de pivotamento ALG1, thresholds 1/0,1/0,01 e KLU refactor, 20 matrizes congeladas × 3 repetições, resíduo independente ≤1e-10, mesmos 319 modelos; runner SHA256 aeb4c4a5493760e1476302a4d2613528a49f8feb67f875e16c0b002d5425947e, preflight 7ae7e0e263c879c7ebd962c7afab2d71ce98134b508bd2e2de4b1fb83085fd45, preflight reproduzido, py_compile/bash -n PASS, integrado à próxima rodada GPU sem execução concorrente. M2 último heartbeat 12:57:34 RUNNING_ADDR_REVISION, SHA 0bb2e8669b32b08d02d9cfd1db5de57d97452c34, 2 PASS/4 FAIL/2 INCONCLUSIVE/376 pendentes; supervisores M1 ativos e sem erros às 13:04:52. Peso oficial GPU zero; diagnóstico de captura de modo/DIN e qualificação final ainda pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T13:02:09-04:00 — supervisor SRAM 4×8

- M1-06 sense current FF: diagnóstico auditado, simulação SHA256 a51dc4af7fa45b8e7e22d40c9f11777cba4c5037e3a90aefe4f6e28d21dfe641, auditoria SHA256 7f02b293035cc62ccbf15e5516f3d1439613cfe1a33098129d539f740faba598, exit 0; 72 lanes. Preservar qualificação provisória.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T12:47:37-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 0bb2e8669b32b08d02d9cfd1db5de57d97452c34; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T12:17:32-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA f3c07a5c43a951fa62ede12c83b0c82cfdf93959; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T11:50:27-04:00 — supervisor SRAM 4×8

- M1-06 consolidou os 27 casos PVT/carga/slew existentes, verificando SHA256 dos recibos, preflights e auditorias vinculadas; ondas nativas referenciadas por hashes já auditados. Relatório build/phase3/p5_m1_06_consolidated_diagnostic_20261208/report.md SHA256 4c42bb571a5ad418b007738f95060b1be102b4e33a3432690e66a13510710aad, JSON detalhado SHA256 cff4d9689d234d53f7cdd127cd162d4887cd6b29ecca4d15587d721a61860f3b. PVT 15: 1 PASS interno/ownership/público, 6 FAIL internos/públicos, 8 INCONCLUSIVE internos com 9/9 leituras públicas. Carga/slew: 5 PASS, 7 INCONCLUSIVO. SS 1,62 V a +27/−40 °C falha seleção WL c2/c8/c10; SS 1,62 V a +125 °C, SS 1,8 V a −40 °C e TT 1,62 V a −40 °C exibem falhas de armazenamento em escritas com seleção válida e DIN sem testemunho válido. FF 1,62 V −40 °C c16 bit0 mantém célula correta, mas D/Q/pad incorretos e alias SCLK20−WL80 = −146,557 ps. Continuar sondas físicas sampler/tail, captura DIN e WE. FF nominal corrente em execução 60.312/370 ns, TT/SS preparados. Heartbeat M2 2026-12-08T11:46:13-04:00: Command '('git', 'pull', '--ff-only', 'origin', 'integration/phase3-4x8-worker2')' returned non-zero exit status 128.; SHA local 9a55e3516013efe67c44cd690d258a65f4c70f03; remoto e63c0eab7816a25e4c3df205ce67b405241f9870; recibos publicados 6/384, M2 declara 7/384. Sem acesso remoto funcional à M2, recuperação do commit local requer sessão nessa máquina. GPU ordering concluído, peso oficial zero. Dashboard agora registra progresso nominal de corrente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T11:42:14-04:00 — supervisor SRAM 4×8

- M1 DESKTOP-FQDJ09B HEAD 59657c9f: GPU ordering COMPLETE_ORDERING_REPLAY exit 0, 30cf89f6 preflight e todos os 37 hashes dos artefatos verificados; recibo SHA256 d81234c062c896855f99048bfb1fed1940432f9bd4c736159df1909a03c35e81. Três repetições KLU 20/20, mediana 12,012 ms; ALG1 19/20 em cada repetição, 49,613 ms; ALG2 19/20, 84,563 ms; limite 1e-10, peso GPU 0. Próximo CPU FF M1-06. M2 heartbeat 11:36:02 BLOCKED_OPERATIONAL, pull --ff-only exit 128, checkout 9a55e351, remoto e63c0eab. DNS Windows resolveu 192.168.50.2; TCP 22/5985/5986 timeout em WSL e Windows, SMB 445 aberto mas net view retornou erro 5 acesso negado. Sem canal remoto autorizado funcional para inspecionar stderr ou recuperar Git M2. Preservar recibo não publicado; nenhuma modificação M2.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T11:41:32-04:00 — supervisor SRAM 4×8

- GPU replay de ordenação: COMPLETE_ORDERING_REPLAY; recibo SHA256 d81234c062c896855f99048bfb1fed1940432f9bd4c736159df1909a03c35e81; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T11:37:35-04:00 — supervisor SRAM 4×8

- M1 27/27 PVT/carga/slew auditados, incluindo resultados inconclusivos; M1-06 FF/TT/SS corrente sense e GPU replay ordenação ALG1/ALG2/KLU adicionados à fila automática com lock exclusivo. Check de três preflights CPU exit 0, 319 modelos/corner; GPU preflight 30cf89f6d89182393f80d63098e29b24cd1327d391c83df7fd181659c20dc243 preparado. M2 heartbeat 11:30:53 BLOCKED_OPERATIONAL, pull exit 128, checkout 9a55e351, remoto e63c0eab, 189 DATA elegíveis declarados; acesso direto ainda indisponível e causa específica do Git não confirmada. Próximo tick GPU, depois FF CPU; reauditar resultados e recuperar sincronização M2 sem perder recibo local.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T05:25:35-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_clock_slew_sweep_20261205/FF/100ps; recibo SHA256 bd5d75ac9d0bdd4e9cdaa84d01f3f44401706b0238ae154dc6a49427c580338e; {"integrated_verdict": "INCONCLUSIVO"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T04:57:44-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_clock_slew_sweep_20261205/FF/25ps; recibo SHA256 b5e61e6e73b1f40ca56aab6ed3aaff6e6c522bb8920171131067f6da9a922e3c; {"integrated_verdict": "INCONCLUSIVO"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T04:29:10-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_clock_slew_sweep_20261205/SS/100ps; recibo SHA256 6d121e6966d43ace1742ac13c9b1ce5a885e7ad4b67a7d8c6bf310439d243045; {"integrated_verdict": "PASS"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T04:01:08-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_clock_slew_sweep_20261205/SS/25ps; recibo SHA256 d3311bb4728825c76f668dd680fff64ae516ce2ac054329881e0248b8cbf2af9; {"integrated_verdict": "PASS"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T03:32:05-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_clock_slew_sweep_20261205/TT/100ps; recibo SHA256 bffbfcc8d1584a8349784b12b18f39c22b702e711e4de153719580a7d3375427; {"integrated_verdict": "INCONCLUSIVO"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T03:02:24-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_clock_slew_sweep_20261205/TT/25ps; recibo SHA256 15e17be992c1c4b164e54e64fb10b56deaadb5a1dce797908c9a69a0a58221d2; {"integrated_verdict": "INCONCLUSIVO"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-08T02:27:08-04:00 — supervisor SRAM 4×8

- Retomada M1 autorizada em 08/12: host DESKTOP-FQDJ09B, HEAD 59657c9f, 8,1 GiB RAM disponível e 809 GiB livres, EDA/locks livres; preflight TT slew 25 ps CHECK PASS, SHA256 95ae204d9f14fc712890cba6db3f3bd7b9541062dcb3a5c599146c182ed9176c, closure 319 modelos. Tentativa interrompida (exit -15, 289,614 ns) e marcador arquivados com hashes verificados em build/phase3/supervisor_4x8/interrupted_attempts/TT_25ps_20261207T121902; inputs preservados. Próximo TT/25ps reiniciado integralmente pelo supervisor após reativação dos timers. M2 heartbeat 02:25:46 BLOCKED_OPERATIONAL, git pull --ff-only exit 128, HEAD local 9a55e351; remoto e63c0eab sem nova árvore de evidências, coleta anterior 1 PASS/3 FAIL/2 INCONCLUSIVE/378 pendentes, M2 declara 2/3/2/377 (novo PASS ainda não publicado). GPU oficial peso 0; nvidia-smi apresentou SIGSEGV nesta rodada, requer diagnóstico.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T12:20:07-04:00 — supervisor SRAM 4×8

- M1 PAUSADA POR SOLICITAÇÃO DO USUÁRIO (CPU, GPU, coleta e status automáticos). Host DESKTOP-FQDJ09B, HEAD 59657c9f; 21/27 casos auditados. TT slew 25 ps interrompido por SIGTERM em 289.614/370 ns, exit -15, INCONCLUSIVE operacional, sem ondas completas; recibo SHA256 a2ede232138dbb3a3b0183d98f0721b18f0a510cf9c848a335ebd5c81275c6fc, log 5d7bcc5a3727a6a2248cc9ece9d5f3765b393b85548dcdd5eae7daeb0b797de0, preflight 95ae204d9f14fc712890cba6db3f3bd7b9541062dcb3a5c599146c182ed9176c, 319 modelos e inputs verificados. Preservar tentativa e recibo. Timers M1 desabilitados, EDA livre, marcador build/phase3/supervisor_4x8/m1-pause.json; retomada somente por autorização explícita. M2 não alterada; último heartbeat 12:12:24 BLOCKED_OPERATIONAL (git pull --ff-only exit 128), checkout 9a55e351, 2 PASS/3 FAIL/2 INCONCLUSIVE/377 pendentes declarados pela M2, 1/3/2/378 reauditorados na M1 até e63c0eab. Novo PASS ainda requer publicação/coleta; verificar causa real do pull na M2. GPU permanece peso oficial 0; preservar todos os resultados e locks históricos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T11:53:58-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_load_sweep_20261205/FF/20ff; recibo SHA256 359d216c77dfa60506fb5ab59a39d317753a437e57938bafb29491280978cd92; {"integrated_verdict": "INCONCLUSIVO"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T11:24:17-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_load_sweep_20261205/FF/5ff; recibo SHA256 0477d50b6248e195ed4dca0f0db5ed5ca9bfb6e7bc8583831fe5ec73ab92e7bd; {"integrated_verdict": "INCONCLUSIVO"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T10:54:05-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA e63c0eab7816a25e4c3df205ce67b405241f9870; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T10:52:20-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_load_sweep_20261205/SS/20ff; recibo SHA256 2ba1ccb1ce4bfa76adb34110738599b95747d2a5f52e3b5bc97e4f77791febf5; {"integrated_verdict": "PASS"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T10:45:51-04:00 — supervisor SRAM 4×8

- Gate ADDR revisado publicado M2 em e63c0eab7816a25e4c3df205ce67b405241f9870 (fast-forward e922a438, worktree limpo). Gate SHA 0e244186e8c05a71427250b7038f21c4427ab77d26cdc27daf951fd94093a3d3; quatro âncoras históricas 8/8 witness reauditoradas, 44 ADDR revisados elegíveis, 72 controles de escrita e 72 de leitura ainda bloqueados. Supervisor M2 alterna DATA e ADDR por tick, um caso por vez, preservando recibos originais; resultados revisados separados em addr_fixture_revision_v1/results, pausa em inconclusivo. Coletor M1 atualizado para árvore adicional e reauditoria independente. Regeneração/hash, cinco entradas adulteradas rejeitadas, dois casos históricos rejeitados como duplicidade, próximo TT ADDR0_fall_hold_+1000ps preflight PASS, testes sintéticos archive roundtrip/chunk adulterado/inconclusivo PASS, status 190 DATA/44 ADDR elegíveis, coleta de metadados e 2328 inputs PASS, git diff --check PASS. Primeiro resultado elétrico novo e heartbeat M2 pós-atualização ainda pendentes; supervisor físico deve puxar revisão após job corrente. M1 e GPU sem interrupção; GPU peso oficial 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T10:38:00-04:00 — supervisor SRAM 4×8

- Revisão independente ADDR/controle escrita: pacote candidato 120 casos, manifesto b8b99e73859d6598dcba6647d47c68c30d8dba75ec174d72eeee601ee2dd5c8e; 120/120 transformações e seis preflights TT/SS/FF válidos (recibo 2a5096956c7cadc1be64f3df0918fbaacfacefcadc93f0b3eccbd894d26cda43). Runner local phase3_p5_addr_control_revision_runner.py: seis pilotos TT preparados e validados; reauditoria de ondas históricas com inputs idênticos e witness 8/8: ADDR0/ADDR1 +1000 PASS e -1000 FAIL; CSb escrita ±1000 FAIL, +1250/+1500 FAIL e +2000 PASS diagnóstico. Bracket escrita TT (1500,2000] ps. Preservar manifesto e recibos originais; autorização de execução da revisão pendente de integração e teste da fila. M1 18/27 auditados, SS20fF ativo 220,691 ns às 10h37. M2 e922a438, heartbeat 10h29:45 RUNNING_DATA_QUEUE PID 1579195, 190 DATA elegíveis; 188 ADDR/controle pendentes bloqueados. GPU peso 0: startup otimizado 231,93 s versus CPU 191,75 s; equivalência funcional completa pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T10:19:28-04:00 — supervisor SRAM 4×8

- M2 revisão DATA publicada em fast-forward `e922a438b87eb137d43b782d208e28ecfb5ba582` sobre `fa2ecb3e344a5a854db222d1dd0f5a2db8fd70e7`; revisão SHA256 `52df17a04ab060b878525e10ef252e7d1208d0de955104228ed45508654e20d5`. 190/192 DATA pendentes elegíveis, um caso por tick, TT/SS/FF; primeiro TT/DATA0_fall_hold_+1000ps. Âncoras seladas TT +1000 PASS e -1000 FAIL reauditoradas, fixture/ownership válidos. 36 runners selados conferidos e testes offline de falha fechada (recibo/hash/identidade/fixture/ownership/inconclusivo) PASS. ADDR/controle e recibos originais preservados, 188 pendentes dessas famílias bloqueados. Último heartbeat pré-publicação 10:14:25 M2 ociosa, checkout fa2ecb3e; execução da nova fila ainda aguardando confirmação por heartbeat. M1 SS 5 fF PASS auditado, 18/27; SS 20 fF em execução sob lock exclusivo. GPU peso oficial 0; otimizado 231,93 s versus CPU 191,75 s. Próxima atividade offline: preparar revisão versionada ADDR/controle com precharge complementar, sem alterar a campanha selada.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T10:12:12-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_load_sweep_20261205/SS/5ff; recibo SHA256 6752ee44729619e6bdd50c5d743fba1ff3cf054426aa5a528d93599fb88793a3; {"integrated_verdict": "PASS"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T09:38:50-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_load_sweep_20261205/TT/20ff; recibo SHA256 3daea4d3826b12a299d1f6eefbfe91c7440231c38d502bc74846b58fdb9163e8; {"integrated_verdict": "PASS"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T09:06:47-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_load_sweep_20261205/TT/5ff; recibo SHA256 e8c099e6a090fb2a9d476a03f6cbcd2597defacd4a2e122e4d33fafd463ea6a4; {"integrated_verdict": "INCONCLUSIVO"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T09:06:16-04:00 — supervisor SRAM 4×8

- M1 TT 5 fF: simulação exit 0 e hashes verificados; auditoria parcial preservada em build/phase3/p5_audit_recovery_20261207/TT_5ff_partial_090616. Observador offline de carga/slew passa a executar no host, onde está o arquivo histórico congelado; nova auditoria pendente.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T05:46:25-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/FF/1.8v_-40c_50ps_10ff; recibo SHA256 1a1d62ebc051cceb9ebafd6997ad1b4b779fdf3137da8541442c0327b375669b; {"public_reads_pass": 9, "internal": "INCONCLUSIVE", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T05:15:49-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/FF/1.8v_+125c_50ps_10ff; recibo SHA256 b081f0ef48204a370d66ff3e2d496df1d41947211bb0bd8ceb7482430c076cfb; {"public_reads_pass": 9, "internal": "INCONCLUSIVE", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T04:49:27-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/FF/1.62v_-40c_50ps_10ff; recibo SHA256 bbfc2ece5866564fe9bdb48d220c72f74ef12bc39c8f075a3c28bb8f36bd51ad; {"public_reads_pass": 8, "internal": "FAIL", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T04:16:12-04:00 — supervisor SRAM 4×8

- GPU otimização startup diagnóstico: PASS_OPTIMIZED_STARTUP_DIAGNOSTIC; tempo 231.93 s; CPU/GPU 0.8267580735566765; adaptativo/otimizado 1.1513818824645368; replay SHA256 3d5531a537bbdd616f8c92609dd19d177aaf960c19c6cb727d96fd5a60b6470d; recibo SHA256 584f584a998ad525b46231f70d7d3a94cdee27b4249729b8849d8400613ba996; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T04:08:55-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA fa2ecb3e344a5a854db222d1dd0f5a2db8fd70e7; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T04:07:07-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/FF/1.62v_+27c_50ps_10ff; recibo SHA256 cbbdd5a1179fd7f655a2c0c5a590b7d27efe4bbef863b5cdaf507367a7af8e62; {"public_reads_pass": 9, "internal": "INCONCLUSIVE", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T03:49:26-04:00 — supervisor SRAM 4×8

- GPU otimização de desempenho implementada em tools/phase3_4x8_gpu_optimized.patch e tools/phase3_4x8_gpu_optimized.py; patch reproduzido byte a byte, compilação C exit 0 sem warnings, py_compile e bash -n PASS. Fonte SHA256 c336cc8966e85a39cfbe1edb27f01209705df4bec058ecd6ee49791d867a6c76; biblioteca SHA256 d3ba1bb7ecf638dfef20a6c5d4015392e592d249c2e06302f090b71b5fc7b73b; patch SHA256 3d9eb0c4e1ae8a18390c0beb3b0b6e3bc69cffa2e284a8f6bd115480eb24f19f; preflight SHA256 b0b87d71a1a9ab5a121816d547a2ccdbae3b5cc599cdb7af8e4eebd80bce2409. Variante preserva FP64, escalonamento IR0→IR1→IR2→IR4 no mesmo fator, pausa de 16 solves no IR0 após rejeição (heurística experimental), recuperação forçada IR4, verificação independente original CSC <=1e-10 e fallback KLU; buffers host pinned persistentes, stream CUDA explícita e cópias assíncronas ordenadas, tempos de preparação/fatoração/solve-transferência/resíduo. Replay congelado de 20 matrizes (14.317 nós/117.217 não nulos), três repetições com ordem alternada, adaptativo aprovado IR1, otimizado IR1 (isolando transferências), otimizado IR0 e KLU refactor. Auditor independente SuperLU e residual; replay direto é diagnóstico, sem recuperação externa ngspice. Depois, startup SS 2 ns com seis inputs/319 modelos, imagem e limites congelados, grade nativa e 46 sinais contra CPU. Referências: CPU 191,75 s, GPU IR2 273,20 s, GPU adaptativa 267,04 s; ganho novo ainda não medido. Supervisor M1 integrado, optimized=PREPARED, próximo worker GPU após lock EDA; CPU M1 11/27 auditados, FF 1,62 V/+27 °C ativo, PID 222824, 130,05/370 ns às 03h48:53. M2 heartbeat 03h43:36 BLOCKED_PILOT_GATE, remoto fa2ecb3e344a5a854db222d1dd0f5a2db8fd70e7 ainda pendente de coleta reauditorada após lock; CSb escrita +2000 ps PASS_DIAGNOSTIC publicado, 378 oficiais pendentes. Não iniciar segunda EDA; peso oficial GPU zero; sem transferência M2 nem commit/push. Após replay/startup, auditar recibos, repetir comparação controlada e testar 166,95 ns se elegível; qualificação depende de equivalência funcional completa e ganho repetível.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T03:33:41-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/FF/1.62v_+125c_50ps_10ff; recibo SHA256 03a36eb0a2ec8ecfc3d591e8872e0ed723c9adbb606edca2dda28a752fa1092b; {"public_reads_pass": 9, "internal": "INCONCLUSIVE", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T03:05:36-04:00 — supervisor SRAM 4×8

- GPU refinamento adaptativo startup diagnóstico: PASS_ADAPTIVE_STARTUP_DIAGNOSTIC; tempo 267.04 s; recibo SHA256 51b4b1a5bbb2e5663f3d7c027143fb1cf76caa373b54f02812d014487fa21549; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T03:01:08-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA 874f7b6b674024e45f8feb3c27811ae99a2d1d32; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T02:59:14-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/SS/1.8v_-40c_50ps_10ff; recibo SHA256 55108b0ee51b7c9c6d09af7f82b76633da8213b7e997ad2adb1483fe0d2251d3; {"public_reads_pass": 3, "internal": "FAIL", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T02:50:36-04:00 — supervisor SRAM 4×8

- GPU IR0 rejeitado com exit 94 após 50 soluções aceitas; índice 50 erro inicial 2.0448063813331766e-09, final 6.5898292683875998e-10 após recuperação; log SHA256 423859cf40e5a31d14d6a740ed352345063d25c94f33fa6e927c48bd32795c00. Implementado candidato isolado IR adaptativo 1→2→4, recuperação com nova fatoração IR4 e gate independente ngspice 1e-10 preservado, modelos/deck congelados. Plugin compilado exit 0; patch reproduzível; preflight startup 2 ns 1ea3a7730ef872f226d741d098a89b1cca15827494c43095505dabad285bba8e; fila automática GPU preparada para próxima liberação do lock EDA. Validação elétrica, desempenho e execução completa ainda pendentes; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T02:24:46-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA d4e45fcc43b4aeaad3633715b7eef0db2d4599ae; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T02:23:01-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/SS/1.8v_+125c_50ps_10ff; recibo SHA256 d7e0ec6cc377574ad194ee4855dfeabe31a1de854212bb1aa0795cde7ea34160; {"public_reads_pass": 9, "internal": "PASS", "ownership": "PASS"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T01:53:28-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/SS/1.62v_-40c_50ps_10ff; recibo SHA256 6908be98431a00780c89d733ece7ceb59c6fc4d2133e38e70d6de8942ef689ed; {"public_reads_pass": 3, "internal": "FAIL", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T01:27:35-04:00 — supervisor SRAM 4×8

- M1 CPU 7/27 auditados; SS 1,62 V/+27 °C: público 0/9, interno 6 PASS/12 FAIL ciclos, 51 PASS/60 FAIL/9 INCONCLUSIVE lanes; recibo 3da85dc16e5bf1af53febb04ead90e9f63cb1072787d75fd053fdf471730b916. Comparação offline SS +125/+27 °C: 12/16 falhas de armazenamento em escrita, 20/28 leituras com retenção incorreta, 9/15 leituras com retenção PASS e sense válido porém D inválido no clock de captura. No +125 °C todas as nove falhas dessa classe são bits StrongARM 3,6,7 esperados zero; +27 °C inclui também lanes nativas. Causa local ainda requer sondagem de D/CLK e caminho sense→D. M2 coletor SHA ef25ba10f0faba5487a39de4d078bedaf6259e0d, auditoria 2026-12-07T01:26:33-04:00. GPU: preparado ensaio IR0 isolado de 2 ns, mesmo deck, imagem, binário, 319 modelos, CPU/IR2 de referência e resíduo 1e-10; preflight 74d5028ab6dbabf57fdc4222bcf7f81e90464439a336889df9ad8be83506665c. Runner integrado ao supervisor como diagnóstico único, próxima janela GPU sob lock; sem alteração de resultados antigos ou peso oficial.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T01:26:34-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA ef25ba10f0faba5487a39de4d078bedaf6259e0d; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T01:25:01-04:00 — supervisor SRAM 4×8

- M2: recibo negativo write-csb-negative-precharge publicado em 6231315a, FAIL_DIAGNOSTIC com oito testemunhos de carga e ownership válido; reauditoria independente pendente. Fila bracket TT +1250/+1500/+2000 ps publicada em ef25ba10f0faba5487a39de4d078bedaf6259e0d, confirmado no remoto; heartbeat de adoção ainda pendente. M1 CPU 6/27 auditados, SS 1,62 V/+27 °C em 363,868/370 ns às 01h24:17. SS +125 °C ciclo 2 bit 1: armazenamento invertido apesar de DATA público 1,620 V; leitura ciclo 6 bit 1 retém estado incorreto e BL diferencial assinado −0,323 V antes de SCLK. Investigar também leitura de células com retenção válida. GPU full SS: 41000 perfis, preparação 43,053 s, fatoração 1292,162 s, solve/cópia 2042,375 s; IR0 em matriz sintética 39,417 ms vs IR2 65,876 ms, ainda acima de KLU 16,041 ms. Batch 8 também 2,532× mais lento por sistema; nenhum ganho qualificado. CPU 851,59 s e GPU 4250,91 s, equivalência inconclusiva; manter peso GPU zero, investigar IR adaptativo e caminho de captura. Nenhum job pesado adicional iniciado; preservar lock e resultados.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T01:24:52-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/SS/1.62v_+27c_50ps_10ff; recibo SHA256 3da85dc16e5bf1af53febb04ead90e9f63cb1072787d75fd053fdf471730b916; {"public_reads_pass": 0, "internal": "FAIL", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T01:07:51-04:00 — supervisor SRAM 4×8

- M1 CPU: 6/27 auditados. SS 1,62 V/+125 °C: 0/9 leituras públicas, interna FAIL, ownership INCONCLUSIVE; recibo f70307ea689085b67fc8027217ca63c420fdf2a34f4a2f6a3d56c2224371c4bf. SS 1,62 V/+27 °C ativo. M2: positivo +1000 ps coletado e reauditorado em faf81127, FAIL_DIAGNOSTIC com 8 testemunhos de carga e ownership válido; negativo −1000 ps ativo no heartbeat 01h05:53. Preparados e validados três diagnósticos TT write CSb fall setup +1250/+1500/+2000 ps na imagem original (319 modelos por caso, apenas V_CSb e V_WPAY0–7 alterados), preflights write-csb-setup1250=5603b5eb92760dd2ec9248684222a743c9a5dca629718a00ac37f9bdb32cd3c6, write-csb-setup1500=c53b585d9385f10ef6682ddea091f9809892aa35c32e881166f5b6acfed4fdfb, write-csb-setup2000=d342a8aae67aeb35c0aea9e43b701e683ca5827675a9ebca80dc6450a23583fb. Fila e integração M2 preparadas no worktree ../sram4x8-worker2-bracket-20261207 (base faf81127), coletor M1 atualizado. Publicação pendente até o recibo negativo ser publicado, para evitar divergência de push durante a execução M2; nenhuma simulação nova disparada. GPU full SS: CPU 851,59 s, GPU 4250,91 s, ambos PASS_CSB_DIAGNOSTIC, equivalência inconclusiva por grade nativa distinta, peso oficial zero. Próximas ações: publicar revisão M2 após verificar novo SHA, testar bracket, localizar falhas PVT e otimizar solver GPU em janela de lock livre.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T00:56:59-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA faf8112753c1de94f2ea1b591b8e25979fea251c; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T00:55:20-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/SS/1.62v_+125c_50ps_10ff; recibo SHA256 f70307ea689085b67fc8027217ca63c420fdf2a34f4a2f6a3d56c2224371c4bf; {"public_reads_pass": 0, "internal": "FAIL", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T00:29:44-04:00 — supervisor SRAM 4×8

- Comparação GPU diagnóstica cpu: build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-full-recovery-cpu-20261206; recibo SHA256 d87239a3b82f88f91ddbf07e40f5d9fa36dc60203149a16a9298be1be2c6216f; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T00:15:31-04:00 — supervisor SRAM 4×8

- M2 coletada e reauditorada no SHA b0472ada70f170e811d503329bc25ab8b3fa74c9; campanha oficial continua sujeita ao gate de pilotos.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-07T00:13:49-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/TT/1.8v_-40c_50ps_10ff; recibo SHA256 63d016158b4207211dadf3194cf3a3ac57039423ab73e475b0f37a993f6afe77; {"public_reads_pass": 9, "internal": "INCONCLUSIVE", "ownership": "PASS"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T23:46:09-04:00 — supervisor SRAM 4×8

- Correção do gate M2 em andamento: commit worker2 b0472ada publicado em integration/phase3-4x8-worker2. Dois diagnósticos TT CSb fall setup ±1000 ps com precharge complementar 0xC3 (somente V_WPAY0–7) preparados e validados na imagem selada; 319 modelos conferidos por caso, manifesto original 4a9c942546b4713bcc22e51e7b389c67c2221bd750f3b5ba8281d1c90b9a93aa intacto. Supervisor M2 recebeu a fila versionada; execução e recibos dependem do próximo ciclo e confirmação por heartbeat; coletor M1 atualizado para reauditoria. Após os dois resultados, revisar a campanha ADDR e controles mantendo os recibos anteriores. M1 continua PVT CPU; GPU CSb SS completo PASS_DIAGNOSTIC, comparador CPU e equivalência/ganho pendentes; peso oficial GPU 0.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T23:38:44-04:00 — supervisor SRAM 4×8

- Comparação GPU diagnóstica gpu: build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-full-recovery-gpu-20261206; recibo SHA256 543a2cbe8ca3af144db6c45559c062be225333fab3cb29eeb9df8b2f7e9e6195; peso oficial GPU zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:29:39-04:00 — supervisor SRAM 4×8

- Automação validada ponta a ponta: M1 CPU PVT TT 1,8 V/+125 °C concluído 370 ns, exit 0, 2196.409 s, recibo de auditoria SHA256 c036472cce2fc32ca5621f4e90518bf40e73ae8d1a77840aa874ec386a1493c4; pública 9/9 PASS, interna 15 PASS/3 INCONCLUSIVE, ownership 17 PASS/1 INCONCLUSIVE. Supervisor auditou automaticamente às 22h26:51 e iniciou GPU CSb SS 166,95 ns às 22h27:50, PID ngspice 3975402, runner 3975283 com lock exclusivo; às 22h29:15 GPU diagnóstica em execução, comparador CPU preparado, 4/27 casos CPU auditados (4/15 PVT), 23 preparados, sem erros operacionais reportados. M2 heartbeat 22h27:36 confirma BLOCKED_PILOT_GATE após correção de checkout, sem EDA ativa, 6/384 oficiais (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 10 diagnósticos reauditorados. Próxima intervenção: revisão versionada dos pilotos ADDR com precharge e CSb bracket +1000 FAIL/+1250 PASS, preservando manifesto e critérios. Após GPU, auditar e comparar com CPU controlada; continuar PVT/carga/slew e investigar inconclusividades; peso oficial GPU zero até equivalência e ganho repetível. Não iniciar filas manuais em paralelo aos supervisores. Painel central build/phase3/supervisor_4x8/status.html.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:26:51-04:00 — supervisor SRAM 4×8

- M1 CPU auditado build/phase3/p5_pvt_sweep_20261205/TT/1.8v_+125c_50ps_10ff; recibo SHA256 c036472cce2fc32ca5621f4e90518bf40e73ae8d1a77840aa874ec386a1493c4; {"public_reads_pass": 9, "internal": "INCONCLUSIVE", "ownership": "INCONCLUSIVE"}.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:26:19-04:00 — supervisor SRAM 4×8

- M2: FETCH_HEAD não rastreado preservado em backup sob build/phase3/supervisor_4x8; git status limpo e início não bloqueante do supervisor confirmado pelo terminal do usuário. M1 fetch/status exit 0 às 22h26:04; último heartbeat ainda 22h22:27 (anterior à correção), liberação do serviço ainda não confirmada por novo heartbeat. M1 TT 1,8 V/+125 °C 364/370 ns, lock ativo, GPU preparada. Gate elétrico original preservado.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:25:10-04:00 — supervisor SRAM 4×8

- M2 checkout bloqueado por único arquivo não rastreado FETCH_HEAD na raiz (git status fornecido pelo usuário), sem alteração rastreada reportada. Orientado preservar arquivo em build/phase3/supervisor_4x8 com nome único, verificar checkout limpo e retomar serviço automático. A causa de criação do arquivo ainda não confirmada; gate elétrico original permanece.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:23:38-04:00 — supervisor SRAM 4×8

- Comunicação M2 → M1 validada: GCM 2.8.0, push não interativo, heartbeat dde1e140e4514fba32ab43ff89303eaf7a6a0348 publicado às 22h22:31 e recebido às 22h23:09 (idade 0,7 min). M2 DESKTOP-P4UHIV5, HEAD cfd13628, 8 threads, RAM disponível 15.736.804 KiB, sem EDA ativa; BLOCKED_OPERATIONAL: Dirty worker2 checkout; preserve changes. Solicitar git status --short --branch na M2 para identificar alterações sem descartá-las. 6/384 oficiais e 10 diagnósticos, gate elétrico preservado. M1 PVT TT 1,8 V/+125 °C em 330,911/370 ns, lock ativo, 3/27 auditados; GPU preparada, peso oficial zero.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:17:23-04:00 — supervisor SRAM 4×8

- M2 monitor instalado mas primeira publicação em 22h13:13 falhou por autenticação HTTPS não interativa (exit 128, serviço exit 1), conforme journal fornecido pelo usuário. O commit local de heartbeat c11e8ac26182462da782388f4e10935bb3e66d6d não foi publicado. M1 fetch permanece exit 0, heartbeat indisponível. Correção proposta na M2: usar Git Credential Manager com autenticação persistente por dispositivo, configurar helper no checkout, validar push dry-run não interativo e iniciar ambos os serviços; ainda depende da configuração física M2. Gate elétrico e evidências preservados.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:14:17-04:00 — supervisor SRAM 4×8

- M2 instalou supervisor cfd13628 por fast-forward 8c95d8e8..cfd13628 em 06/12/2026 22h13:12 (evidência terminal do usuário): timers sram4x8-worker2 e sram4x8-worker2-monitor habilitados e disparados; Linger=yes. M1 consultou remoto às 22h13:55, fetch exit 0, ainda sem heartbeat publicado. CPU M1 segue PVT TT 1,8 V/+125 °C, 204,803/370 ns às 22h13:43, lock exclusivo ativo. GPU diagnóstico completo preparado. Gate M2 preservado, 6/384 oficiais e 378 pendentes.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T22:12:31-04:00 — supervisor SRAM 4×8

- Automação persistente M1 CPU/GPU instalada e testada (tick 60 s, status 30 s, fetch 300 s; linger=yes); tick respeitou lock EDA ativo. CPU 3/27 auditados (3/15 PVT), caso ativo {'case': 'build/phase3/p5_pvt_sweep_20261205/TT/1.8v_+125c_50ps_10ff', 'state': 'ATTEMPT', 'progress_ns': 191.128}; GPU e comparador CPU CSb SS 166,95 ns preparados, peso oficial zero. M2 supervisor/heartbeat publicados cfd13628, remoto cfd136287cf869a3ddd4716c68acea9313381113, última evidência auditada 8c95d8e8, 6/384 oficiais, 10 diagnósticos; heartbeat ainda indisponível e instalação física pendente. Painel build/phase3/supervisor_4x8/status.html. Gate original preservado, revisão dos pilotos e equivalência/ganho GPU pendentes; nenhuma duplicação de EDA.
- P5 PROVISIONAL; P10 INCOMPLETE; NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 2026-12-06T21:53:17-04:00 — M2 revisão concluída, comparação CPU/GPU e quarto PVT ativo

- M2: terminal fornecido pelo usuário confirma conclusão dos três jobs da fila de revisão, push `8c95d8e8` e retorno ao prompt. Fetch exit 0, remoto `8c95d8e81eb350a8e389140878e5c3a0018a13d0`; worktree detached `../sram4x8-worker2-collect-dede983d` atualizado, coleta sessão 90809 exit 0, 2328 inputs/384 casos verificados. ADDR1 +1000 ps PASS_DIAGNOSTIC (2657,591 s), −1000 ps FAIL_DIAGNOSTIC (2644,836 s), CSb +1250 ps PASS_DIAGNOSTIC (2647,934 s, exit 0, fixture, função, endereço, controles, Q e ownership válidos). Recibo CSb SHA 2494fe5e6d727235c3d4a13d5dcd771f22630e85c645369e5912b8c3e1f9e15b, audit da04a5944a72f44d3bfb8fa2a6257a8446f9cef96acfb9c748ad7f9c4fb23044, onda 0c0cba224fd884864b8226e4a0884c6b17087165bf90ec065af334137a48c9e5, execution d7bcc6a2ab9d9dbf18eadfa7dd78d154e799aabf8524e0622657858308dd9e96. Evidência em build/phase3/worker2_pilot_revision_20261206/csb-setup1250. Dez diagnósticos reauditorados (8 PASS, 2 FAIL); oficiais 6/384 (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes. Processo/lock atual da M2 não observado diretamente. Próxima atividade M2: preparar revisão versionada dos pilotos ADDR com precharge validado e CSb leitura com bracket provisório +1000 FAIL/+1250 PASS, preservando recibos/manifesto selados, critérios e identidade. O gate do runner original exige positivos PASS e ausência de INCONCLUSIVE; não liberar os 378 casos por resultados diagnósticos nem repetir fila concluída.
- CUDA recovery SS 2 ns sessão 97038 exit 0, 273,20 s, PASS_STARTUP_RECOVERY_DIAGNOSTIC, 844 solves, 2/2 retries recuperados (0,412404356 s), zero fallback KLU, resíduo máximo 2,08858322891e−12 (limite 1e−10), 319 modelos, 46 sinais em 130 amostras e grade idêntica. Recibo SHA ed5a969a612f2b7973d0abffff1afbefb6927d92e84655a4bef316f90952a3f6. CPU sessão 26930 exit 0, 191,75 s, PASS_CONTROLLED_STARTUP_RECOVERY_COMPARISON, recibo c6bd16f4b1f37e8ab9bd68dc15437c118157c5a6e4ba6527a489fccbf1df2d37. Mesma imagem/deck/binário/2 CPUs/4 GiB/OMP1; diferença máxima 1,95e−22 V e 1,00e−15 A, tolerâncias originais; speedup CPU/GPU 0,701867× (GPU demora 42,48% mais). Recibos comparison-receipt.json sob build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-recovery-{gpu,cpu}-20261206. GPU peso oficial zero; desempenho desfavorável no startup, equivalência funcional completa de 166,95 ns e ganho repetível pendentes. Prosseguir com profiling e otimização isolados, preservar candidato e critérios; CPU oficial retomada.
- PVT TT 1,62 V/−40 °C: localização offline write-capture-localization.json SHA b6b4ebc679424a6a71d68f6b23fcf9692e9be2e5c68c9c6db022576300325564 em build/phase3/p5_pvt_audit_20261206/TT/1.62v_-40c_50ps_10ff. Comparação com +125/+27 °C: cada 48/48 DATA pad no clock, DIN no WE20 e armazenamento corretos; −40 °C 48/48 pad, 42/48 DIN/armazenamento. Seis falhas nos Q dos registradores de escrita (_71_, _73_ ciclo 2; _72_, _74_ ciclo 8; _71_, _73_ ciclo 10), DIN alto apesar de pad baixo e BL−BLB positivo; D e CLK locais não salvos. Diagnóstico por amostras/interpolação; mapear terminais v6 e preparar sondagem focal isolada, causa de captura ainda aberta.
- M1 DESKTOP-FQDJ09B, HEAD 16ebe15587c7203bae37c6047e724b6b64dc13d5. Quarto PVT TT 1,8 V/+125 °C, 50 ps/10 fF, sessão 25094, PID host 3923098, runner 3923067 com flock exclusivo, observado às 21:52:11 CPU 94,2%, RSS 166488 KiB. Preflight a844103579256c41d4964406b980df4690b062a7e59452f6eaa5781ad3977721, attempt 194ade344d9d65800d1661ee614fc5a83d86be83b2252d6218e9b4f58e0d1440. 3/15 concluídos/auditados, quarto ativo e 11 adicionais pendentes. Auditar antes de novo job. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Preservar fases anteriores, sem commit/push M1.

## Checkpoint — 2026-12-06T20:28:19-04:00 — terceiro PVT auditado e startup CUDA recovery ativo

- M1 DESKTOP-FQDJ09B, HEAD 16ebe15587c7203bae37c6047e724b6b64dc13d5. PVT TT 1,62 V/−40 °C, 50 ps/10 fF, sessão 63461 exit 0, 370/370 ns, 2186,378 s, RSS pico 1.781.588 KiB. 319 modelos e hashes preflight/log/waveform/currents conferidos. simulation.json SHA ec7de137cfadd0098fc2a29954543bc2c3063dca7112433dfbfda5783eddaed4. Auditoria sessão 4545 exit 0, recibo SHA 2ac32e671a24e75ed610cd70229db6a2dfd78cf419bc8028a10e06b21bb5ebb0 em build/phase3/p5_pvt_audit_20261206/TT/1.62v_-40c_50ps_10ff. Pública 4/9 leituras PASS (62/72 lanes), falhas ciclos 6,9,11,13,14; interna FAIL (6 PASS,8 FAIL,4 INCONCLUSIVE; lanes 66/16/38), ownership INCONCLUSIVE (11/18 PASS). Audits SHA pública bf513b5451db24bfd852efa33277f9bde65f9c7c0fea7031a3e88d0f25c49b37, interna 71f1fc15c1cb0ccd9a1010994d0070ae5c328654ffea910e904d594b4772be99, ownership 16be80f5fb870050f4bb7cf161e75d9245bbe0b0ab68d7ea842493c932cb6fcd. Seleção PASS em 18/18; writes ciclos 2,8,10 armazenam 1 indevido nos bits 4/6,5/7,4/6 respectivamente, embora DATA pública no clock esteja baixa; leituras subsequentes reproduzem falha de escrita/retention. Investigar caminho de escrita e margens internas sem promover PVT. 3/15 PVT executados/auditados; 12 pendentes, próximo TT 1,8 V/+125 °C.
- M2 fetch exit 0, remoto 3b0f95b46c5d4bf462134415b4658f82d3f181c0 sem nova publicação; nove diagnósticos reauditorados, CSb +1250 ps aguardando recibo. Oficiais 6/384 (1 PASS,3 FAIL,2 INCONCLUSIVE), 378 pendentes. Processo vivo M2 não observado.
- GPU: após auditoria e lock livre, iniciou startup recovery SS 2 ns, sessão 97038, runner 3807317/ngspice 3807425. Docker pinado, 2 CPUs/4 GiB/OMP1, limite 600 s, lock exclusivo. GPU observada 9%, 25 MiB durante início. Validar exit, hashes, 319 modelos, resíduo <=1e−10, contadores e comparação de 46 sinais/grade com referência; se PASS, executar CPU controlada, auditar e decidir próximo ensaio funcional 166,95 ns. Sem EDA oficial concorrente. GPU peso oficial zero até equivalência funcional e ganho repetível; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Preservar artefatos, sem commit/push M1.

## Checkpoint — 2026-12-06T20:10:41-04:00 — ADDR1 negativo reauditorado e perfil CUDA detalhado

- M1 DESKTOP-FQDJ09B, HEAD 16ebe15587c7203bae37c6047e724b6b64dc13d5. Às 20:10:13 PVT TT 1,62 V/−40 °C, sessão 63461, PID 3739208, 327,051/370 ns (88,39%), CPU 93,7%, RSS 1.690.948 KiB, runner 3739148 detém lock exclusivo. Dois PVT completos e auditados; terceiro ativo. Após saída, validar recibo e auditorias pública/interna/ownership antes do startup GPU corrigido.
- M2 fetch exit 0, remoto 3b0f95b46c5d4bf462134415b4658f82d3f181c0. Coleta sessão 8189 exit 0, 2328 inputs e 384 casos verificados. ADDR1 positivo PASS_DIAGNOSTIC reconfirmado; ADDR1 negativo −1000 ps FAIL_DIAGNOSTIC, exit simulador 0, 2644,836 s, onda SHA 6fb838a031ca11a8f0a06b0a7f9cea7b664be0b88e42804623c09ff3ad7bd57a, auditoria c40532cf8b052e40f738fbd501826a19b7475fbbd4d56bc704691ab79d340e08, execução 96eedeee75bb9dea8f59075c5c1971d3d0fabd91d50ee4543600ed5e3d076092. Precharge complementar seguro 8/8, sufixo 316,499 ps; readback linhas 0 e 2 falha, 1 e 3 passa. Evidência em build/phase3/worker2_pilot_revision_20261206/addr1-negative-precharge. Nove diagnósticos reauditorados, campanha selada 6/384 (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes; CSb +1250 ps aguardando publicação. Estado vivo M2 não observado.
- CUDA análise independente da linha 7566, rejected-row-analysis.json SHA fe15fca909dde31262ef7116fd524c7152f94942f31836bbae06dee6b8de534c: RHS zero, cancelamento de cinco termos da ordem 1e−74, erro componente capturado 1,0408354e−10; KLU 6,5735e−17, nova fatoração cuDSS IR2 3,1252e−18 na linha, diferenças absolutas de x ~1e−82. Perfil phase-profile-summary.json SHA 82e10eb015e2bcfa0c7eef27c600cf16d02d74e9b1c6f2df4f9be75e1358a96a (19 amostras por perfil excluindo a inicial): refator IR2 preparação 1,116 ms, fator 34,766 ms, solve+cópia 51,163 ms; nova fatoração IR2 1,068/164,591/44,127 ms. Ambos arquivos em build/phase3/gpu_experiment_20261206/ngspice44-gpu/rejected-trajectory-replay-20261206. Manter limite 1e−10; candidato recovery compilado, startup ainda não executado. GPU peso oficial zero; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T19:43:24-04:00 — replay CUDA auditado, recuperação compilada e terceiro PVT ativo

- M1 DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss, HEAD 16ebe15587c7203bae37c6047e724b6b64dc13d5. PVT TT 1,62 V/−40 °C, 50 ps/10 fF, iniciado sessão 63461, preflight 5da5975f34cfe88dbfc69cf88d71a59dc2d19b9f464b021c7550e033602665e1, attempt 551fef2f53536806c9e9acf25dd9ef361cfeb6c7da5850f1d05a2f14217cdd9f, 319 modelos conferidos; PID ngspice 3739208, runner 3739148 com flock exclusivo. Às 19:42:28 CPU 94,4%, RSS 1.599.728 KiB, 3m16s, ainda sem ponto de transiente publicado no log. 2/15 PVT concluídos e auditados, terceiro ativo, 12 adicionais pendentes. Os dois anteriores têm pública 9/9 e ownership 18/18 PASS, interna INCONCLUSIVE. Auditar terceiro antes de liberar EDA.
- Captura CUDA sessão 44229 exit 94 em 191,00 s, 319 modelos, 20 matrizes reais em build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-capture-20261206. 19 aceitas, rejeição índice 19 linha 7566, resíduo −5,851734302956141e−84, denominador 5,622151363564833e−74, erro componente a componente 1,0408354248302799e−10. CSC/RHS/x SHA 593972cdd895d6e59bef90a28f1dacde249bc78ff2d818c9cb79c94e1bfff7f5, metadados 3b5109050be5e50955515b4073be21677c4567f44ca36f258ce5881b042b7abc, log 75cb5b1f8208c0f3cdcfdba516443a3040bc139222089fbc4518cc6dae1c019d. Reproduz rejeição no mesmo índice com magnitude variável, sem completar onda.
- Replay sessão 8448 exit 0, recibo independente rejected-trajectory-replay-20261206/receipt.json SHA bc048a7b96c4b403538393135440439aa9c58494b8a8268524eac5f92641ebd5. KLU fator/refator 20/20, máximo 4,4409e−15; cuDSS nova fatoração IR2/5/10 20/20, máximos 1,2894e−15/2,6788e−15/2,4222e−15; refator IR2/10 19/20 (3,0409e−10/2,4960e−10), IR5 20/20 mas 9,2607e−11, margem estreita. SuperLU 0/20 pelo critério componente a componente, máximo 1,0 em equações de magnitude muito baixa; diferença absoluta no índice 19 ~1e−73, não constitui referência residual aprovada. Medianas KLU refator 14,324 ms, fator 30,391 ms; GPU refator IR2 88,140 ms, fator IR2 207,502 ms. Diagnóstico de trajetória, sem comprovação de ganho ou equivalência funcional. Limite 1e−10 mantido.
- Candidato isolado residual-recovery-20261206: nova fatoração cuDSS FP64 em caso de rejeição/refatoração malsucedida, valida resíduo antes de copiar a solução, KLU fallback somente se retry falhar, também validado pelo mesmo limite. Contadores cumulativos retries/recovered/fallbacks e tempos retry_s/fallback_s. Cópias e patches preservam fonte anterior; source SHA 81ae74069fc686218410561fed467d7de90f3fa2c6c12e9361f24b4b78a8f736, plugin source 6aebf857df0361473fe1f6f613d43bbbbb98246519537dc3118f4ef896f0ddd3, patches 4834a2587e1683afb5b3039ef1ddb36d6529c3cd7f8da80aced77919e9340a85 / 5c07e1218b7c367b5fc3cf1a7baebde9745c923adb976acc230cba09e47a2425. Build sessão 2322 exit 0, ngspice SHA 62fcaed2c3a6fe2b513c2faedd11fe079d5383a6f43fc42418be41e605c1485f, plugin bb20d0f0bda12c6698b2f0ccc268e340b32d6354fff5486dd4012deda635d3b0, log 7c7999ce6cae758850cf193325d64a69037d9fb25cc64b42adff44222b749add; símbolos solve/factor_solve exportados. Compilação limitada 1 CPU/1 GiB enquanto PVT oficial ativo; sem simulação GPU concorrente.
- Próximo CUDA após liberar lock: executar bash build/phase3/gpu_experiment_20261206/ngspice44-gpu/residual-recovery-20261206/run-startup.sh gpu; auditar com python3 .../residual-recovery-20261206/audit-startup.py gpu. Em caso de PASS, repetir run-startup.sh cpu e audit-startup.py cpu. Runner SHA e680c53efa1577e45c282428352e4248a60234de678305b39f3a7703ad9e9ee6, auditor 6bcf25ab86a1e41651b8b5cea5607568c9d77e47ef64bb79385a2104ea4f4cd5; sintaxe validada. Preflights GPU 80bc45b05f6015b3db7572be8138adb93551ed696add7aea17966b8776c46c68 e CPU 64ab09e9f7d533bb7657497927b5c3336c32b3085e1411ae18e1dcc7975d0a82. Mesma imagem, binário, deck, 2 CPUs/4 GiB/OMP1, limite 600 s, 319 modelos e seis entradas, 46 sinais/130 pontos/grade temporal exata, tolerâncias existentes. Nenhuma tentativa ainda. Após startup controlado, CSb SS 166,95 ns e auditoria funcional/temporização/ownership, medições repetidas de ponta a ponta; GPU peso oficial zero. Candidato compilado, recuperação integrada ainda não validada em transiente.
- M2 fetch sessão 75288 exit 0, remoto 14f581f0f791064c372494d8bcc88441b8687aca inalterado. 6/384 oficiais (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes, 8 diagnósticos coletados; ADDR1 negativo e CSb 1250 ps aguardam publicação. Sem observação direta do processo M2. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Preservadas fases anteriores, critérios e resultados.

## Checkpoint — 2026-12-06T19:32:31-04:00 — segundo PVT auditado e captura CUDA em execução

- M1 DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss, HEAD 16ebe15587c7203bae37c6047e724b6b64dc13d5. PVT TT 1,62 V/+27 °C, 50 ps/10 fF, sessão 50484 exit 0, COMPLETED 370 ns, 1982,641 s, RSS pico 1.778.932 KiB. Recibo simulation.json SHA 9687783870d7f24383469e5bff0fa4bc61621460c25bed3b808f6a234fc76416; preflight, 319 modelos, log, waveform, currents e inputs recalculados. Auditoria em build/phase3/p5_pvt_audit_20261206/TT/1.62v_+27c_50ps_10ff, recibo 8d49714fa32a84ad2963571244d4045dd5c9d2884f8e40921d9f81051a6a5543. Pública 9/9 leituras, ownership 18/18 PASS, interna INCONCLUSIVE (15/18 ciclos, 96/120 lanes PASS; ciclos 15 row2 e 16/17 row3), repetindo padrão +125 °C. Pública SHA 2eb4f3f5a4e45e43acedd4882bbe869e2abca0f6217639a84cdca8e7d7f8533f, interna 936bc1d50b1f808859a9e3f76b0f08004da37735c4e14151458eaf3b9a18e4d0, ownership c9cf895b511d0b4fcc179c7d3beef2723c2f8e1a545edb57390e1eaa3f3142fd. 2/15 PVT concluídas e auditadas, 13 pendentes. Próxima TT 1,62 V/−40 °C após lock.
- CUDA: cópia isolada residual-capture-20261206 em build/phase3/gpu_experiment_20261206/ngspice44-gpu, mantendo fonte e recibos anteriores. Patch SHA 9fb1082207a5acb9928fdd7a05cb8d2b7fe035f151b1efc7f6b0c45f0aed8edb, fonte b219c86ee523ae860cf71dda44e6eb943163519023eeff4b6bd65ae173d368a6, binário 3a116e453d34685f90afbcf68234863062f12d37efa6a4d4dde335579fe96e02. Build exit 0. Captura CSC/RHS/x e linha, resíduo, denominador nos índices 0–19 e qualquer rejeição, sem mudar limite 1e−10 nem critérios. Sessão 44229 em sram4x8-ss-startup-capture-20261206, preflight 2036eb5c89298ea3dd8e9405a9b8caf3dcf5d486b868be163d95b0eebb3510ef, PID 3725975, runner 3725837 detém lock (probe 1), 319 modelos conferidos no container fixado. Às 19:31:54 CPU 94,4%, RSS 1.462.924 KiB, RAM disponível 6,8 GiB, swap 1,6/4 GiB, RTX 26/6144 MiB. Captura ainda sem resultado; aguardar exit, conferir trajetória.
- Replay real preparado em rejected-trajectory-replay-20261206, binário SHA 61e821339ea638e60eb09bd328566af34e68b2dd01b0746676a4bdb44e19c8c2, fonte ab16d26f5957b406be63b279d54c0ab29dea5aafcbe4e5ef793f18bca36eb200, auditor ad7a4daacfff4f754107c794e512fcbe7d7f1cba540148bd4a532bb59f7e6b57. Primeira ligação falhou por símbolos KLU ausentes; recompilação com libKLU.a completa exit 0. Replay KLU fator/refator, SuperLU e cuDSS fator/refator IR2/5/10 da sequência real, preservando captura e limite. Ainda sem execução. Próximo após saída da captura: auditar saída e executar replay exclusivo; retomar CPU TT −40 °C. GPU peso oficial zero.
- M2 fetch exit 0, remoto 14f581f0f791064c372494d8bcc88441b8687aca, sem novos recibos. 6/384 oficiais (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes, oito diagnósticos reauditorados, ADDR1 negativo e CSb 1250 ps aguardam publicação. Estado vivo M2 não observado. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T19:23:12-04:00 — diagnóstico CUDA da 4×8

M1 `DESKTOP-FQDJ09B`, branch `integration/phase3-danilo-ss`, HEAD `16ebe155`. PVT TT 1,62 V/+27 °C em 352,895/370 ns (95,38%), ngspice 3672532 a 94,1% de CPU, lock EDA no runner 3672503. M2 no remoto `14f581f0`, com recibo ADDR1 positivo e sem publicação do ADDR1 negativo ou CSb 1250 ps. Estado vivo da M2 desconhecido. Campanha selada em 6/384 e oito diagnósticos reauditorados.

O startup SS de 2 ns com cuDSS refatorado e KLU de referência passou em 844 resoluções. O candidato que dispensa a resolução KLU abortou no índice 19. O log registra erro por componente de 1,6525870022e−10 para limite 1e−10. O ramo de rejeição em `SMPsolve` registra índice e erro e encerra antes de preservar a matriz rejeitada. O plugin só dispõe de captura opcional da primeira matriz. Próxima intervenção em candidato isolado: capturar CSC, RHS original, solução GPU e linha de pior resíduo na rejeição, reproduzir com KLU/SuperLU e comparar refatoração com nova fatoração e refinamento. Caso se adote recuperação por KLU, contar cada ocorrência. Após PASS no startup, comparar com CPU controlada e auditar o CSb SS completo (166,95 ns). Replay controlado: 65,772 ms GPU contra 16,041 ms CPU por refatoração e resolução. Ganho de campanha segue pendente. Consulta de código, recibos e processos, sem nova EDA. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T19:09:20-04:00 — M2 ADDR1 positivo reauditorado; PVT M1 ativo

- M1 TT 1,62 V/+27 °C sessão 50484, progresso 168.528/370 ns (45.55%). Às 19h07:59, ngspice PID 3672532 CPU 94,3%, RSS 1.672.952 KiB, runner 3672503 detinha lock exclusivo, RAM disponível 6,1 GiB, swap 1,6/4 GiB, RTX 3060 0/6144 MiB. 1/15 PVT concluída, 1 ativa, 13 sem tentativa. GPU residual exit 94 anterior, peso oficial zero; investigar após lock livre.
- M2 remoto avançou para `14f581f0f791064c372494d8bcc88441b8687aca`. Coleta sessão 65757 exit 0, worktree detached `../sram4x8-worker2-collect-dede983d` atualizado para esse SHA; 2328 inputs/384 casos verificados e `addr1-positive-precharge` PASS_DIAGNOSTIC reproduzido por auditoria independente na M1. Recibo publicado SHA `b3208754b7503e168de810b219fc770615353957723c22cc135fd33f4dde7aff`, waveform `888b642687ad876dbae4ed99d76a745072901ea6476cdf87be7ff168fa02d1a2`, 2657,591 s monotonic. ADDR1 rise setup +1000 ps, fixture/payload/addr válidos, row0→row2, witness verificado, precharge seguro 8/8, sufixo conservador 316,499 ps. Dados coletados em `build/phase3/worker2_pilot_revision_20261206/addr1-positive-precharge`. `addr1-negative-precharge` e `csb-setup1250` ainda sem recibos no remoto. Estado vivo M2 não confirmado diretamente. Total oficial permanece 6/384 (1 PASS, 3 FAIL, 2 INCONCLUSIVE); 8 diagnósticos reauditorados, sem promover resultado a oficial. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T18:53:54-04:00 — M2 retomada confirmada, CPU M1 retomada após falha diagnóstica GPU

- M2 DESKTOP-P4UHIV5: evidência de terminal fornecida pelo usuário às 18h52:24 confirma fast-forward `dede983d..18795e3a`, verificação 2328 inputs/384 casos e 319/319 hashes PDK por TT/SS/FF (manifesto modelos `3145e3762bf282bb0428afb9f28ef1710bb40c11447442d93b206c43369249b6`), container `d344e0bb16c9`, ngspice 44.2. Fila `phase3_worker2_pilot_revision_queue.py run` iniciou `addr1-positive-precharge`; PID 1228269, elapsed exibido 29m57s, CPU 99,9%, RSS 1.647.104 KiB, NLWP 1, estado R. `addr1-negative-precharge` e `csb-setup1250` pendentes. O tempo exibido é o informado pelo terminal, sem inferir horário de início. Não duplicar. Manifesto selado `4a9c942546b4713bcc22e51e7b389c67c2221bd750f3b5ba8281d1c90b9a93aa`, 6/384 oficiais (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes. Remoto M1 reconfirmado às 18h52:58 em `18795e3af6475c3af2280f1340084cfba35a0218`; nenhum recibo novo publicado. Estado da M2 baseado no terminal do usuário, sem acesso remoto direto. Coletar e reauditar recibos após publicação.
- M1 GPU residual sessão 3997 exit 94 às 18h51:34, 171,50 s, 20 solves, 19 aceitos, rejeição no solve índice 19 por erro componente a componente 1,6525870022032652e-10 acima do limiar diagnóstico 1e-10; solver wall 2,517013962 s. Sem waveform completo, sem equivalência demonstrada. Preservar `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-residual-20261206/`: attempt SHA `5bcbb1493690beacf80e603c9bc70564367a9e1b86132f2d03e9eee83911bb67`, log `3bc196a3eb35b9a03502a8b707e3e90bc7d404a5cb0748e8efd3967e216a9344`, exitcode `6fc16b03d8c15b9885876848a301a01816cccaf7b48e74f2b51db99c007a3bd5`, wall `b51ee45fa4bfd4092cb8cdc0b3516e685f06459a7ecd019bc6a3c315c11568db`, modelos `52ce1af0925c04427708625a1078ef82ec2c41ebf5394d9be2df445b363ee6ab`. CPU controlada preparada permanece bloqueada pelo gate de PASS; investigar matriz/RHS do solve rejeitado e refinamento/escalonamento ou fallback KLU em candidato isolado, mantendo critério e comparação elétrica. Peso GPU oficial zero.
- M1 retomou PVT oficial TT 1,62 V/+27 °C, 50 ps/10 fF, sessão 50484, preflight `7d545bb580acc5bb352c53697e49ee4bade3484e1d474362152c0426fd468449`, 319 modelos verificados, 370 ns previstos. Às 18h53:19 runner 3672503 detém flock, ngspice 3672532 ativo (94,5% CPU, RSS 166.516 KiB), RAM disponível 8,0 GiB, swap 1,6/4 GiB, RTX 3060 ociosa. Pasta `build/phase3/p5_pvt_sweep_20261205/TT/1.62v_+27c_50ps_10ff`. Acompanhar e auditar exit/hashes/public/internal/ownership. 1/15 PVT concluída, 1 ativa, 13 sem tentativa. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T18:50:53-04:00 — primeiro PVT auditado, diagnóstico GPU iniciado

- M1 DESKTOP-FQDJ09B, HEAD `16ebe15587c7203bae37c6047e724b6b64dc13d5`. M1-04 TT 1,62 V/+125 °C, 50 ps/10 fF, sessão 83466 exit 0, COMPLETED 370/370 ns, 1922,897 s, RSS pico 1.768.780 KiB, sem erros, preflight verificado. Recibo `build/phase3/p5_pvt_sweep_20261205/TT/1.62v_+125c_50ps_10ff/simulation.json` SHA256 `a65d2f67fdbfb832b2a6cfbe36b56c1e28cf0277693be7d0790e8938d00834e0`; waveform `278e04ffdf4ae00aa2cd44a42021d66b5bd8fdedb27317db843fa385ee618117`, currents `4a992a9708152cdb158c5bd072778f6e39e071b0dfb6db1ef534b08a98b7e532`, log `bf8cf92f330bce2c8b282c5d1a5e9a3f7d6909d597859d99e70360bddffd1a6c`.
- Auditorias encadeadas concluídas em `build/phase3/p5_pvt_audit_20261206/TT/1.62v_+125c_50ps_10ff/`, recibo `bf8032be09b2a846aebfd02528284ca1f03e19a426928206e310356c3d91fa55`; hashes conferidos contra recibo e simulation.json. Pública `874b0ca90ea4ab175a0e2bea09ccb39bbd7762a57b2b70f25777946b5337582f`: 9/9 leituras e 72/72 bits PASS_PUBLIC_SAMPLE, 48 transições com timing exploratório e 24 dados estáveis; energia média ciclo completo leitura 13,5373 pJ (9 ciclos), escrita 9,2074 pJ (6 ciclos). Interna `710013953e182f7193d1e13de2d4799dcc4dafd511255935bd063a8bcd278b9c`: INCONCLUSIVE, 15 PASS/3 INCONCLUSIVE nos ciclos, 96 PASS/24 INCONCLUSIVE nos bits; ciclos 15 (row2), 16/17 (row3). Ownership `d7602f5f5b19e3643d68e5af1a28bce16fb731584e52513063f5c7ce92e8635a`: 18/18 PASS. Investigar inconclusivos internos preservando testemunhos e critérios; 1/15 simulações PVT concluída, 14 pendentes. Qualificação provisória.
- GPU sessão 3997 iniciou às 18h48:42 após auditoria PVT, candidato residual ALG_1 IR2, 319 modelos conferidos, PID ngspice 3665860, runner 3650604. Às 18h49:43 CPU 94,5%, RSS 1.134.992 KiB, RAM disponível 6,9 GiB, swap 1,6/4 GiB. RTX 3060 leitura pontual 0% e 0/6144 MiB; log inicial apenas aviso spinit, sem evidência de solve CUDA ainda. Lock exclusivo confirmado por tentativa não bloqueante. Não duplicar. Após saída, auditar `sram4x8-ss-startup-residual-20261206/audit.py`, confirmar resíduos/grade/46 vetores/modelos e receipt; somente com PASS iniciar CPU controlada preparada conforme checkpoint anterior, depois comparação e caso funcional completo CSb SS. Retomar PVT oficial com lock livre; peso GPU oficial zero até equivalência e ganho comprovados.
- M2 remoto confirmado 18h49 no SHA `18795e3af6475c3af2280f1340084cfba35a0218`, sem nova publicação, 6/384 casos (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes. Estado vivo M2 indisponível; fila de revisão publicada, confirmar execução e coletar recibos novos. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T18:43:49-04:00 — auditoria GPU e CPU controlada preparadas

- M1-04 TT 1,62 V/+125 °C: sessão 83466, runner 3620461/ngspice 3620484, avanço observado 303.010/370 ns (81.89%). Às 18h43:09, CPU 94,2%, RSS 1.684.052 KiB, RAM disponível 5,9 GiB, swap 1,6/4 GiB; lock oficial detido, sessão 3997 aguardando, RTX 3060 0/6144 MiB. Não duplicar.
- Auditor do startup residual `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-residual-20261206/audit.py`, SHA256 `393d43a748007130b244c0256b48fba30d1518c2e0d236974dfd5a880632e8e6`, `--check-reference` reproduziu 130 amostras × 46 vetores. Após sessão 3997, auditar exit, hashes, 319 modelos, todos os resíduos, grade temporal e equivalência V/I contra CPU e shadow (abs 1e-8 V/1e-12 A, rel 1e-4). Resíduo componente a componente sozinho não prova erro direto em matriz mal condicionada.
- CPU controlada preparada em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-controlled-cpu-20261206`; preflight `d806a73ee21c638a718e630d21ce40b706858d22fe5935c67b1442a76cdea74e`, runner `35228b8396806519ea642c631953a505f10dcef3f80032f947fb138fd0a2afaa`, auditor `a6358d85396845e7246bc5d46086db007317bda6f8952fef1eb29b045765c16f` (hashes reconferidos). Mesmos seis inputs, binário candidato, imagem `sha256:e6057cbf33eb9d8f088bcf142c5ffb9162adc8dc8833b37c7a87760595023178`, 2 CPUs/4 GiB, OMP1, GPU desabilitada. Bash/AST/preflight PASS; executar somente após PASS do startup residual e lock livre, depois auditar equivalência e wall time. Benchmark diagnóstico, sem extrapolar ganho de campanha. Próximo caso funcional CSb SS completo e retomada PVT oficial conforme checkpoint anterior.
- M2 remoto reconfirmado 18h43 no SHA `18795e3af6475c3af2280f1340084cfba35a0218`, sem nova publicação. 6/384 recibos (1 PASS, 3 FAIL, 2 INCONCLUSIVE); acesso vivo à M2 indisponível. GPU peso oficial zero. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T18:38:26-04:00 — candidato GPU residual compilado, PVT em andamento

- M1 DESKTOP-FQDJ09B, branch `integration/phase3-danilo-ss`, HEAD `16ebe15587c7203bae37c6047e724b6b64dc13d5`. M1-04 TT 1,62 V/+125 °C sessão 83466, runner 3620461, ngspice 3620484: 238,597/370 ns (64,49%), 21m15s, CPU 94,2%, RSS 1.678.976 KiB, RAM disponível 6,5 GiB, swap 1,6/4 GiB. Lock EDA detido pelo runner; RTX 3060 ociosa, 0/6144 MiB. Não reiniciar nem duplicar.
- GPU: candidato isolado `build/phase3/gpu_experiment_20261206/ngspice44-gpu/residual-solve-20261206`, build sessão 24614 exit 0, fonte KLU `f6e7a06c23b5c2c75278fab375639b900d23f501df6e37079982b458656d3a1b`, binário `b45f83231a20f21d768542013394f8bf6f3eb1c5255a5ca3563d7328cc8d01f5`. Modo experimental `SRAM_CUDSS_RESIDUAL_ONLY=1` mantém fatoração/refatoração KLU e tratamento de singularidade, aplica solução GPU ALG_1 IR2 após resíduo componente a componente ≤1e−10 (long double), evita solve KLU redundante; aborta exit 94 em resíduo excessivo/não finito. Limiar diagnóstico escolhido a partir da matriz capturada, ainda não validado em trajetória. Teste sessão 39560 exit 0: ALG_1 3,14686e−16, ALG_2 3,11815e−16 aceitos; default/eps14/eps16 erro 1 rejeitados; NaN rejeitado. Recibo `6eaa9916c473fb52711f7a97d1030240d45ce20a89b0013fc45bda00e749b754`, `residual-test-receipt.json`. Modelos e evidências anteriores preservados.
- Startup 2 ns candidato em `sram4x8-ss-startup-residual-20261206`, seis entradas iguais ao startup refatorado, preflight `e694597dbd721f0a93f031130ce3fc483e930d1c91acbe49e2005675474224da`, runner `caea1791fc4a365ed9b3e9ca82ef458fc341688ccc2e47425cda3b3b2aeb58ec`, bash -n PASS. Sessão 3997 aguarda flock (runner 3650604, flock 3650629) desde 18h38:07, sem attempt nem GPU ativa. Após liberar lock, runner valida recibo PVT, 319 modelos, hashes e executa auditorias pública/interna/ownership em `build/phase3/p5_pvt_audit_20261206/TT/1.62v_+125c_50ps_10ff/` antes do startup; gate de execução WEb SS e modelos congelados preservado. Se qualquer etapa falhar, auditar erro e preservar artefatos. Após startup verificar exit, resíduo de todos os solves, 46 vetores, grade temporal e comparação com CPU/KLU shadow; comparar tempo em ambiente controlado, depois caso funcional CSb SS completo. O modo residual retém custo de fatoração CPU; não representa execução GPU pura. Próxima CPU M1-04 após auditoria.
- M2 remoto `18795e3af6475c3af2280f1340084cfba35a0218` reconfirmado 18h36:16; sem novos recibos, 6/384 selados (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes, 7 diagnósticos reauditorados. Estado vivo remoto indisponível; executar fila revisão no checkout M2 conforme checkpoint anterior. GPU peso oficial zero até equivalência funcional e ganho de campanha comprovados. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T18:20:29-04:00 — revisão M2 publicada

- Publicação recuperada na M1 via Git Credential Manager 2.9.1 do Git para Windows (helper utilizado somente no comando, sem alterar configuração persistente). Push sessão 49943 exit 0, fast-forward `dede983d` → `18795e3a`; `git ls-remote` confirmou SHA `18795e3af6475c3af2280f1340084cfba35a0218` na branch `integration/phase3-4x8-worker2` às 18h20:07. Manifesto de 384 casos preservado. O erro HTTPS do checkpoint anterior está resolvido; patch local preservado como fallback histórico. M2 precisa atualizar e executar a fila, pois acesso remoto direto ao host indisponível. Comandos na M2: `cd ~/projetos/ueletronica/projeto-sram-worker2`, `git pull --ff-only origin integration/phase3-4x8-worker2`, `python3 tools/phase3_worker2.py check`, `python3 -u tools/phase3_worker2_pilot_revision_queue.py run`. Status: `python3 tools/phase3_worker2_pilot_revision_queue.py status`. Coletar novos recibos após publicação. Gate oficial preservado.
- M1-04 PVT TT 1,62 V/+125 °C (sessão 83466) às 18h20:07 ativa, PID 3620484, 1m58s, CPU 94,5%, RSS 1.428.640 KiB, lock EDA detido pelo runner 3620461, RAM disponível 6,6 GiB, swap 1,5/4 GiB. GPU startup auditado; GPU peso oficial zero. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T18:19:06-04:00 — M1 PVT iniciado, cuDSS refatorado auditado e retomada M2

- M1-03 WEb SS sessão 28413 exit 0; 16/16 tDIS/tEN, 16/16 ownership (host quiet, drive-before, release, drive-after), máximos tDIS 1069,3909708 ps e tEN 2953,4453765 ps. Audit SHA256 `36c9166771d8662a4d7a234af7d09b16685d8a5e2adcbd524dbdb01e5b5c07fc`; gate de hashes do runner GPU conferido. CSb/OEb/WEb SS concluídas no escopo nominal.
- GPU M1 RTX 3060, sessão 56655 exit 0 às 18h02:31. Startup 2 ns SS ALG_1 com refatoração e KLU shadow: 844 solves, 130 amostras, 46 vetores, grade idêntica, 319 modelos e 6 entradas verificados. Erro normalizado máximo V 1,960e−14, I 8,394e−5 contra CPU; máximo periódico KLU 2,797e−5. Três avisos de stepping compartilhados com CPU, transiente concluído. Recibo `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-refactor-20261206/comparison-receipt.json`, SHA256 `65424bf5df999d6fc70d241ae08cbc79632f375a316bb16c3cbabd48198ee507`. Wall CPU 186,88 s, GPU shadow ALG_1 375,52 s, GPU shadow refatorado 252,02 s (1,49× sobre versão GPU anterior, 1,35× tempo da CPU). Solver GPU 56,887 s. DIAGNOSTIC_ONLY; peso GPU oficial zero; faltam equivalência funcional e benchmark sem shadow.
- M1-04 iniciado na CPU oficial, sessão 83466: TT 1,62 V +125 °C, 50 ps, 10 fF, preflight `fe3b5ad93266f3f3a04f45bf8abdb57c7ba58760e19f958953d036c3649099d7`, 319 modelos conferidos, transiente esperado 370 ns. Às 18h18:25 PID ngspice 3620484, runner 3620461, flock exclusivo mantido; CPU 94,7%, RAM disponível 7,9 GiB, swap 1,5/4 GiB. 15 pontos PVT preparados, primeiro ativo. Auditar exit, recibo, onda e critérios elétricos antes do próximo caso.
- M2 DESKTOP-P4UHIV5: evidência do terminal do usuário às 18h02, 6/384 oficiais (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes; 7 diagnósticos coletados anteriormente. Somente watches, sem ngspice/locks; 8 threads, RAM total 19 GiB/15 GiB disponíveis, swap 5,9 GiB livre. Remote `dede983d6d1b6e2d1a224f48fb7399a97b43cefc` reconfirmado nesta rodada, sem novos recibos. Runner de revisão preparado e validado no worktree `../sram4x8-worker2-collect-dede983d`, commit local `18795e3a` (3 diagnósticos novos ADDR1 ±1000 ps precharge e CSb +1250 ps, manifesto selado inalterado). Preflight 3/3, 2328 entradas verificadas, sem duplicar casos. Push HTTPS exit 128 `could not read Username for 'https://github.com': No such device or address`; sem helper Git/gh disponível, SSH com checagem estrita falhou por chave de host desconhecida. Patch alternativo `../worker2-pilot-revision-18795e3a.patch`, SHA256 `9fc20e786b8a93450aa793a347129cf36e39fbcb65540348cf405ea445d123b9`. Transferir para M2 autenticada, aplicar com git am sobre base dede983d após confirmar branch limpa e fila parada, publicar com push normal e iniciar `python3 -u tools/phase3_worker2_pilot_revision_queue.py run` após `python3 tools/phase3_worker2.py check`. Coletar recibos pela M1; não liberar campanha oficial enquanto gate de piloto não for satisfeito.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Preservar fases 1/2, v6 e evidências; uma EDA pesada por host. Próximo após PVT: completar grade, carga/slew, revisão B, integrar M2 e Liberty/P10.

## Checkpoint — 2026-12-06T17:55:38-04:00 — cuDSS FP64 em lote

- Benchmark GPU em lote nativo cuDSS (ALG_1, IR2, refatoração), sessões 84247 e 46686 exit 0, lotes 2/4/8 de sistemas independentes com a mesma matriz real 14.317 nós/117.217 não nulos e escalas de coluna distintas, 12 passos por lote. Auditoria sessão 84865 exit 0, 168 soluções finitas dentro da tolerância SuperLU, erro normalizado máximo 2,6678e−8, resíduo máximo 2,9816e−17. Recibo `07335146fda4aadb27e6d0b24e3224ac57719daabcc8983a0b1c63b178e0a74c` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/batch-profile-20261206/receipt.json`.
- Mediana por sistema 45,919/45,225/40,616 ms para lotes 2/4/8, vazão 21,78/22,11/24,62 sistemas/s, VRAM adicional 354.418.688/698.351.616/1.384.120.320 bytes. A CPU KLU no benchmark controlado de uma thread alcançou 62,34 sistemas/s (16,041 ms). Lote 8 melhora vazão cuDSS comparado a solução isolada IR2 (15,20 sistemas/s), mas ainda requer 2,532× o tempo por sistema CPU. Uma repetição por tamanho, container 1 CPU/1 GiB, CPU oficial simultânea; sem simulação transiente em lote. Não atribuir peso de produção à GPU ainda; eventual integração em lote exigiria sincronização de trajetórias independentes e validação elétrica/recursos.
- Às 17h55:16 WEb SS oficial sessão 28413 avançou a 133,555 ns, PID 3565632 CPU 94,2%, RSS 1.646.688 KiB, RAM disponível 6,4 GiB, swap 1,5/4 GiB. Lock detido pelo runner 3565550; sessão 56655 GPU em espera, flock PID 3572285, sem duplicação EDA pesada. M2 ref `dede983d6d1b6e2d1a224f48fb7399a97b43cefc` reconfirmado sem novos recibos; 6/384 selados, 378 pendentes, estado vivo indisponível. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T17:52:42-04:00 — comparação controlada CPU/KLU e GPU/cuDSS

- Matriz real de startup 4×8 SS, 14.317 nós, 117.217 não nulos, SHA `a243775205acbb020838a081e3e4072db534a84aefdb4dfb827ac2b83f2a9067`. Replay KLU do mesmo código ngspice 44.2, AMD/BTF, escala max, memgrow 1,2, 12 passos por perfil. Host KLU auditado contra SuperLU: 26,207 ms fatoração+solve e 14,914 ms refatoração+solve; recibo `e1bdbf68cd54b8e411608f8d6b56439f9ea21f7cc83584cfc26c81b41b019ba3` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/klu-profile-20261206/receipt.json`. Comparação inicial com GPU tinha ambientes distintos.
- Benchmark controlado sessão 23402 exit 0, 3 repetições por perfil × 12 solves (144 soluções), mesmo container CUDA, 1 CPU/1 GiB, OMP 1, matriz e perturbações idênticas; WEb CPU oficial continuou ativa. Auditoria independente sessão 89563 exit 0. Medianas KLU fatoração 30,545 ms, refatoração 16,041 ms; cuDSS ALG_1 IR2 fatoração 172,322 ms, refatoração 65,772 ms. GPU/CPU = 5,6416× e 4,1001× tempo, respectivamente. Todos os perfis dentro da tolerância (máximo normalizado 3,6133e−8), resíduo máximo 1,9462e−17. Recibo `c0610efc30c89a0b10228fb20b7f02df538e49ca235b77f5d7866a38be077462` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/controlled-matrix-profile-20261206/receipt.json`.
- Diagnóstico IR0/1/2, sessão 8543 exit 0, 108 soluções, mesmas condições e referência independente: medianas GPU com refatoração 39,417/52,521/65,876 ms; erros normalizados máximos 7,1464e−8/2,6293e−8/2,3669e−8. IR0 reduz tempo do perfil, mas ainda cerca de 2,46× a refatoração KLU, e não foi validado na trajetória transiente. Recibo `e6b53a8f1720bbe859b7188115e862f5302c1c42038c02e6cbb47d184833e7b2` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/ir-profile-20261206/receipt.json`. Manter IR2 e KLU shadow no startup já em fila; qualquer IR alternativo exige novo candidato/preflight e verificação por solve, sem relaxar tolerâncias. Esses benchmarks não qualificam macro nem comprovam ganho de campanha; peso GPU oficial zero, testar classes mais pesadas apenas em diagnóstico e conforme recursos.
- M1 WEb SS sessão 28413 ainda ativa, PID 3565632/runner 3565550, progresso 99,156 ns às 17h52:11, CPU 94,3%, RSS 1.646.332 KiB. GPU startup refatorado sessão 56655 permanece aguardando flock PID 3572285; nenhum attempt novo. M2 ref reconfirmado `dede983d6d1b6e2d1a224f48fb7399a97b43cefc`, 6/384 selados e 378 pendentes, estado vivo indisponível. Próximos: auditar WEb e startup refatorado, caso funcional exato sob lock e PVT oficial. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T17:03:26-04:00 (Manaus)

- M1 HEAD `16ebe15587c7203bae37c6047e724b6b64dc13d5`. CSb SS sessão 11701 exit 0; audit 16/16 tDIS e tEN, ownership (host quiet, drive antes, release e drive depois) 16/16. tDIS máximo 896,2072028 ps; tEN máximo 2954,9929865 ps. SHA audit `c0177d7eb6db4caaec16cdec7532fd33df86da89fd892352cfe9f68cabaebbb8`, onda `f149d8a4fcec98a8383180055f0ab6aaac7bbb09396d5dae85dd2fcfd4721aac`, log `bab29bd19c57e4bec4913cd4d2185e7fcf65760a55bf944d286b16f1637a516e`; hashes registrados conferidos. OEb SS sessão 84128, runner 3458142, ngspice 3458165, às 17h02 CPU 94,7%, RSS 1643436 KiB, lock EDA exclusivo ocupado; depois WEb SS. Preservar execução CPU oficial.
- GPU: CUSPICE 27 tem 142 erros de parser SKY130A e BSIM4v5 sem CUDA. Alternativa isolada ngspice 44.2 (código-fonte Debian SHA `8a800a23ac479b8c340ac22c1703ec4d9e7441a368d7bf69a89998bb6a1799d5`) + CUDA 12.5.1/cuDSS 0.4.0.2 para resolução matricial esparsa FP64. Build exit 0 sessão 15004; cuBLAS 12.5.3.2 SHA conferido, smoke matriz 3×3 CPU/GPU com erro zero tanto host quanto container. Binário diagnóstico SHA `fc2ca99adf930ab4be277f2ff6ad60770cfbe42d5df0d0286666e2b9596e16cf`, plugin container SHA `95499cd99ea6a52ef1efd767ed84ec678bba2e4a1ab0242ff46e33826d2de17a`. Pasta `build/phase3/gpu_experiment_20261206/ngspice44-gpu/`. Verificados 319/319 arquivos pinados do PDK (log SHA `52ce1af0925c04427708625a1078ef82ec2c41ebf5394d9be2df445b363ee6ab`). RC, inversor TT e inversor SS com biblioteca original congelada, CPU/shadow/GPU exit 0, 2020 amostras por teste; SS GPU 4066 resoluções, máximo erro interno 1,11e-15, ondas versus ngspice oficial máximo 1,0e-15 V (mesma grade temporal); tempo SS CPU oficial 7,66 s, CPU diagnóstico 7,77 s, shadow 11,81 s, GPU 12,41 s. Recibo `smoke-receipt.json` SHA `973dc9ab623506c605a6d25d0547979d1abc2af4397909f7d792af38afc70222`. Testes pequenos com CPU oficial concorrente; modo GPU mantém fatoração e solução KLU de referência, aplica solução cuDSS ao integrador. Avaliação MOS segue CPU, modelos intocados. Sem speedup demonstrado. Próximo: validar macro 4×8 extraída sob lock exclusivo no intervalo entre casos oficiais, confirmar equivalência elétrica, depois avaliar modo GPU sem KLU redundante com critérios de erro/resíduo e benchmark comparável. Nenhuma alteração no simulador oficial.
- M2: último remoto observado `dede983d6d1b6e2d1a224f48fb7399a97b43cefc`, dois novos diagnósticos já coletados/reauditados (ADDR -1000 FAIL, CSb +1500 PASS). 6/384 selados (1 PASS, 3 FAIL, 2 INCONCLUSIVE); 378 pendentes, estado vivo desconhecido. Não duplicar.
- P5 PROVISIONAL, P10 INCOMPLETE, `electrical_qualification=NOT_CHARACTERIZED`, `signoff_achieved=false`; preservar fases anteriores e critérios.
- 2026-12-06T17:06:13-04:00: GPU — preparado diagnóstico de startup SRAM 4×8 v6 SS de 2 ns (CSb/SS, somente stop alterado; PEX e binding congelados), `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-20261206/diagnostic_preflight.json` SHA `7073c24412e006edc168f4056cf6fe45b3519c76865aea28f3cfa262b9897277`; runner SHA `c83291a26d9bf72a89680ad87d575a233f164b21346c1488aa3e87f27e8a6b62`. Sessão 52800 aguardando flock exclusivo, PID 3516916/flock 3516935; mesmo inode 2096:2342089 em host/container. OEb SS oficial ativa, PID 3458165, lock detido por 3458142, avanço 88,68 ns às 17h05, RAM 6,7 GiB disponível. Após OEb, diagnóstico CPU oficial e GPU sequenciais (timeout 600 s por modo) e auditoria de ondas, depois WEb SS. Nenhum trabalho EDA pesado concorrente; teste de startup não qualifica leitura/escrita. Remoto M2 reconfirmado `dede983d6d1b6e2d1a224f48fb7399a97b43cefc`, sem novos recibos.


## Checkpoint — 2026-12-06T16:29:33-04:00 (Manaus)

- M1: HEAD `16ebe15587c7203bae37c6047e724b6b64dc13d5`; preflights nominais SS CSb/OEb/WEb 3/3 revalidados (sessão 7449, exit 0). M1-03 CSb SS iniciada na sessão 11701, runner PID 3417062, ngspice PID 3417085; às 16h28, 4m48s, CPU 94,8%, RSS 1644172 KiB, lock exclusivo `/work/build/phase3/.eco_simulator.lock` ocupado. RAM disponível 6,0 GiB, swap 1,3/4 GiB. Aguardar resultado e auditar exit, recibo, onda, métricas e ownership 16/16; depois OEb e WEb serialmente. Preflight SHA `e08d7c4f6607857fe8690e64727f9c99527b492dd5313029f8a912890bd6b4bf`.
- M2: remoto `dede983d6d1b6e2d1a224f48fb7399a97b43cefc`, coleta isolada em `../sram4x8-worker2-collect-dede983d`, sessão 36468 exit 0; 2328 inputs/384 casos verificados e duas auditorias independentes reproduzidas. `addr-negative-precharge`: FAIL diagnóstico a -1000 ps, witness 8/8, precharge seguro, seleção de escrita não exclusiva, readbacks row0/1 FAIL e row2/3 PASS, SHA audit `cf91753a52df27126565531c91e03a218ebc5cbdbb350a755a9047839bbdab45`, receipt `502e86944e0d93c00a95d8136f8c915ae560b34e5c99becde2e72d36865b06c8`, exit 0. `csb-setup1500`: PASS diagnóstico, quatro readbacks e ownership 8/8, SHA audit `8889de051f70a46ef53a368e29079822ae9da37bd0eb855c1be60f6faab76500`, receipt `64fc94d6fc0b8b446f842ff784f7c6b0b62d5aba7911e168df2941b6a6ae41bf`, exit 0. Evidências em `build/phase3/worker2_pilot_recovery_20261206/`. Campanha selada permanece 6/384 (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes; revisão versionada dos pilotos e fixtures de escrita necessária antes do gate. Estado vivo M2 não verificado (hostname não resolve nesta máquina e nenhum alias SSH correspondente identificado); não duplicar seus casos.
- GPU: RTX 3060 Laptop SM8.6, CUDA driver API 12050; smoke FP64 direto via `tools/phase3_cuda_smoke.py` PASS, 65536 elementos, erro absoluto máximo 0, 0,001355713 s sincronização, VRAM livre 5372903424/6441992192 bytes. `nvidia-smi` falhou por segfault após cabeçalho. CUSPICE ngspice27 ainda incompatível com SKY130A original: investigar expressões `.param` com operadores após fechamento de chaves e parâmetros indefinidos; BSIM4v5 sem suporte CUDA no código, v7 tem flag CUDA. Manter modelos e versões pinados, isolar correções; GPU ainda sem equivalência elétrica SRAM e sem ganho medido. CPU oficial preservada.
- P5 PROVISIONAL, P10 INCOMPLETE, `electrical_qualification=NOT_CHARACTERIZED`, `signoff_achieved=false`; fases anteriores e artefatos selados preservados. Próximos M1-03, revisão piloto versionada M2, investigação parser em build isolado, PVT/carga/slew, revisão B, Liberty/STA e P10. Aceite externo e domínio aprovado pendentes.

## Checkpoint — 03/12/2026, 23h38 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `83d19301`.

- ECO READ_SELECT físico 8×8 (`nor3b_4`) concluído, sessão 7731 exit 0, `PASS_CAPTURE_PHYSICAL_FLOW` e `PASS_PUBLIC_STREAM_DRC_LVS`. DRC 0, LVS único, 2231/2231 MOS e 17 portas. Auditoria independente exit 0 conferiu todos os recibos, inputs e artefatos do stream. Flow SHA256 `690fc6a9d24f25e83c3aa9266c6141b21e10749cd16662d30d81eadc22bd22a6`, stream receipt `0c45a1e0c89da1df73d91afb9cda5f0933ebf99b911314f746f77b197621839b`, GDS `e1f518422725d08b62982ccd51494e0f75adae68bd6f7a540b20ea2f6278060a`. Evidências em `build/phase6_public_read_select_eco_20261203/8x8/physical`.
- PEX real do novo GDS iniciada sessão 42661 com Magic 8.3.703 portcache e CAD_ROOT explícito, destino `build/phase6_public_read_select_eco_20261203/8x8/pex`. PID Magic 743742 e lock EDA exclusivo ocupado (runner 743684) observados. Recursos antes da PEX: RAM 13 GiB, 7,0 GiB disponíveis, swap 4 GiB (226 MiB usados). Não duplicar execução. Verificar recibo, hashes, RC, capacitâncias, terminais, portas e conclusão antes do diagnóstico.
- Runner integrado `tools/phase6_public_read_path_probe.py` criado e compilado via `py_compile` exit 0, SHA256 `a5e53d0d856d29d98543c60b6f6e33d1a05ca9a33ad93ddf67841e6a3cbe5be4`. Preparação e simulação no novo PEX ainda pendentes. Instrumenta os oito bits (captura escrita, Q/QB, BL/BLB, sense e saída) e grupos de controle para investigar os erros restantes do piloto; resolver aliases do novo layout, sem reusar IDs MOS/RC anteriores. Executar TT linha 7 após aprovação estrutural do PEX. O piloto de sensibilidade tinha 4/8 bits corretos e não comprova aprovação elétrica; SS/FF, regressão completa, expansão, caracterização, Liberty e aceite M3/M4 seguem pendentes.

- 2026-12-03T23:43:07-0400 — Preflight offline do runner integrado concluído (sessão 72599 exit 0) no PEX físico anterior, sem novo EDA e usando diretório temporário próprio: 4 ciclos, 90 ns, 224 vetores públicos, 8 caminhos de bits, 15 grupos de controle e 1091 vetores internos únicos, todos os checkpoints instrumentados. Ajustado fallback dos nomes RC/C-only para os artefatos brutos quando não há restauração necessária, conforme `phase6_public_rc_fixture.py`. `py_compile` exit 0 e SHA256 vigente do runner `ff093fc9d8081dd61c3dc93eaeefd8be0d4fa9ce231eb1a8445067d24bc900b0`. A prova é de preparação offline no PEX anterior; a preparação e simulação do novo PEX continuam pendentes. NOT_CHARACTERIZED; signoff_achieved=false.

- 2026-12-03T23:47:41-0400 — Regressão offline dos utilitários P5 (setup/hold ADDR, coleta de métricas, controles, read arcs e emissão Liberty), sessão 98078 exit 0: 16/16 testes unitários aprovados, 1,577 s, sem executar EDA adicional. Os relatórios de teste indicam métricas PROVISIONAL e lacunas de cobertura; não caracterizam a macro. Novo ECO 8×8 com die 725 × 590 µm no recibo de placement; LEF a regenerar após a PEX sob lock exclusivo.

- 2026-12-03T23:59:18-0400 — Reanálise offline das ondas nativas do piloto TT READ_SELECT drive4, sessão 53110 exit 0, hashes de manifesto, auditoria e ondas conferidos (`HASHES_OK`). Na escrita, WRITE_SELECT cruza 0,9 V entre 27,832212 e 27,954720 ns, CAPTURE_CLK entre 30,516710 e 30,558032 ns; margem diagnóstica mínima 2,561990 ns. WRITE_Q cruza entre 31,022429 e 31,028379 ns, PCLK entre 34,866933 e 35,068066 ns, sem subida de SCLK durante escrita. Na leitura, READ_SELECT cruza entre 48,089709 e 48,172214 ns, CAPTURE_CLK entre 50,516259 e 50,557238 ns; READ_Q entre 52,143022 e 52,241623 ns, PCLK entre 54,855527 e 55,046612 ns e SCLK entre 56,380854 e 56,426990 ns. WRITE_SELECT e READ_SELECT nos respectivos ciclos têm todos os terminais acima de 1,44 V em 29,75/49,75 ns. A captura de controle do piloto está recuperada, mas o resultado 4/8 bits exige observar armazenamento e caminho de dados no PEX físico novo. As margens não são setup caracterizado. PEX sessão 42661 ainda ativa, sem EDA duplicado. NOT_CHARACTERIZED; signoff_achieved=false.

- 2026-12-04T00:16:29-0400 — PEX física do novo ECO READ_SELECT 8×8 concluída sessão 42661 exit 0, `PASS_PUBLIC_RC_STRUCTURE`. Auditoria independente `check_pex` exit 0 (chunk 0a3ec3) verificou hashes de todos os artefatos, identidade do GDS/stream, referência de terminais, ausência de curto VDD/VSS e marker PHASE3_EXTRACTION_COMPLETE=1. Manifesto SHA256 `fbb537c38ec32ed0cb28d5b0d1783d9cf2c593ee2979dece36aff91f3554e23f`, netlist bruto `6419bf9db890e0fb5e93e2bf98d5c142cf10ccd2a91de0fe977ada6d97b88c1c`, restaurado `9bbe305503f9be9aa0080ad644e48a93498ceec87d0762e07543b95c28f6f696`. 2231 MOS, 23965 R, 15080 C, 17 portas, terminais VDD/VSS 1918/1917; 8 divergências brutas corrigidas pela restauração auditada, 6536 pares de capacitâncias e zero divergências finais. PEX em `build/phase6_public_read_select_eco_20261203/8x8/pex`. Lock livre e 7,1 GiB RAM disponível. Preparar e executar diagnóstico integrado TT linha 7 com o RC restaurado. NOT_CHARACTERIZED; signoff_achieved=false.

- 2026-12-04T00:17:08-0400 — Diagnóstico integrado TT linha 7 do novo PEX físico preparado (sessão 3501 exit 0), 4 ciclos, 90 ns, 224 vetores públicos e 1088 internos resolvidos no novo RC, oito caminhos de bits. Manifesto SHA256 `d61bee978c05d2308977db58fd4e07770d695c054fdbca16a937ab632c1322fe`, destino `build/phase6_public_read_select_eco_20261203/8x8/TT_read_path_r7`. Execução ngspice iniciada sessão 38069, PID 797710, runner 797694 com lock EDA exclusivo. RAM disponível 7,0 GiB. Auditar saída, recibos, ondas e estados Q/QB antes de qualquer promoção; LEF, SS/FF e regressões ficam serializados após o diagnóstico. NOT_CHARACTERIZED; signoff_achieved=false.

- 2026-12-04T00:19:04-0400 — Comparação offline dos CSVs de capacitância auditados por SHA256 dos dois ECOs 8×8 (chunk 92a33e, exit 0). Soma de capacitâncias incidentes nos pares RC por rede (fF), anterior → novo: READ_SELECT 109,5629 → 101,0176 (22 → 34 terminais RC); WRITE_SELECT 121,9737 → 111,6020; CAPTURE_CLK 36,1479 → 40,4494; READ_Q 134,3257 → 138,4503; PCLK 364,6003 → 358,3961; SCLK 154,2710 → 147,3628. A soma de pares inclui acoplamentos e não equivale a capacitância efetiva de um modelo lumped; o layout e a topologia distribuída mudaram e requerem validação TT/SS/FF própria. TT linha 7 segue em execução, sessão 38069.

- 2026-12-04T00:31:18-0400 — TT integrado do ECO READ_SELECT físico 8×8 concluído sessão 38069 exit 1 por critério elétrico; ngspice exit 0 em 819,311 s, 5447 amostras, `FAIL_PUBLIC_RC` 3/4 ciclos, 4/8 bits lidos, overlap zero. Auditoria `verify_attempt` e interna concluídas. Recibo SHA256 `aa34fc06cab7a94620a2ae4d938122aa1c05900c5cce8fdfd67bbf0b976b2424`, audit `f6f435ad86be8024cbfa318fb315cd8764ecd3877b70f3aa48e4243e18d08c94`, internal `462d2557f48e6bed89c6708f862387a2f17c4f8ad164035832d524fe08ffd2eb`, read_path `bebb046faaf2d4aac73be4d2c8de37bd50d34f7963fc730abf1ff36ec128ee74`. Q/QB corretos em 8/8 bits nas três janelas após escrita, antes e após leitura; bits 0,1,4,7 `READ_OUTPUT_MISMATCH_WITH_STORED_STATE`. SENSE_OUTPUT e READ_CAPTURE_D já incorretos na janela do clock de saída ~60,07 ns; leitura 0x37 em vez de 0xA4. A escrita foi recuperada e a falha residual localiza-se antes do FF de saída; investigar diferencial BL/BLB, WL7 e temporização/decisão sense. Evidências em `build/phase6_public_read_select_eco_20261203/8x8/TT_read_path_r7`. NOT_CHARACTERIZED; signoff_achieved=false.

- 2026-12-04T00:36:54-0400 — Reanálise offline TT do ECO READ_SELECT físico 8×8, sessão 73815 exit 0 (chunk ed1ca9) com hashes de manifesto, recibo e ondas e timebase conferidos. WL7 cruza 0,9 V nos 16 terminais entre 57,127477 e 57,127758 ns; SCLK cruza nos 38 terminais entre 56,305000 e 56,349549 ns. SCLK antecede WL7 em 0,777928–0,822758 ns; WL7 ainda ~0,2 mV aos 56,3 ns. PCLK sobe entre 54,698975 e 54,922657 ns. Aos 58 ns, diferencial BL/BLB periférico com polaridade do dado esperado nos 8 bits, magnitude 1,198076–1,386222 V. A hipótese de avaliação prematura está sustentada pela ordem dos eventos; a eficácia do atraso ainda depende de simulação. Preparado piloto de sensibilidade TT linha 7 sessão 97448 exit 0, preservando todos elementos RC extraídos e estímulo público, com 60 kΩ/30 fF em cada um dos dois gates complementares de entrada de Xmapped12837, sem equivalência física presumida. Identidade e coordenadas de X125/X1992 verificadas no PEX atual; manifesto SHA256 `e5e5dbdcb3cb2a592da8476ba6561b47011723b87d3ff02014493af59921f37e`, sensibilidade `8a06bcc1f6928b6ee2252dd2294a5f09a838879df098be6e19341338b8e8f1b6`, core `4f243d1628c8580724bb384011552f76e98970a526d497eae8d5573543c51757`, runner `8c997d4030d528437b255ed412ea2eaf35e7b8c95a97b07e45e9bc93fe047ba7`. Destino `build/phase6_public_read_select_eco_20261203/8x8/TT_sense_timing_r7`. Execução iniciada sessão 92930, runner PID 824384, lock EDA ocupado, RAM disponível 5,4 GiB em 00h36. Auditar recibo, forma de onda, WL→SCLK, bits e ciclos antes de selecionar novo ECO físico. NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 04/12/2026, 00h50 (Manaus)

- **Piloto TT do atraso local do sense aprovado:** sessão 92930, chunk fa3fee, exit 0, ngspice exit 0 em 827,634 s, 5468 amostras, 4/4 ciclos, leitura 8/8 bits de 0xA4 na linha 7, zero overlap. `PASS_PUBLIC_RC_SENSITIVITY_DIAGNOSTIC`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Em `build/phase6_public_read_select_eco_20261203/8x8/TT_sense_timing_r7`, a intervenção diagnóstica de 60 kΩ/30 fF nas duas entradas MOS do AND de SCLK deslocou a subida SCLK para 58,064281–58,107551 ns, após WL7 em 57,127350–57,127618 ns (margem 0,936663–0,980201 ns). Diferencial BL/BLB com sinal esperado nos oito bits na primeira subida SCLK: 1,193304–1,359788 V. A entrada D de captura de leitura recuperou os oito bits antes do clock de saída (~60,07 ns). Comparação baseline: SCLK precedia WL7 em 0,778–0,823 ns e leitura 4/8 bits. O piloto comprova a sensibilidade ao sequenciamento WL/sense para esse caso TT, sem equivalência física, cobertura integral ou qualificação PVT.
- Auditoria independente dos hashes de todos os inputs e artefatos internos: PASS. Manifesto `e5e5dbdcb3cb2a592da8476ba6561b47011723b87d3ff02014493af59921f37e`; recibo `336faff86c1f40a312e88b954ddc4ef1fe25e0ff90696f7608687b8292103b61`; audit `09786564b3631bb5b32562c605bf18b133da6b254f7e584f49d5d26f67ba36a5`; internal audit `376ea82a70360db368ea5fa9fcbad40b4296f5984fb2e4dd25766b55c27ef1d4`; timing `6fdad78d5932654debcc5d85b4e50c855e622b43d5ef85267282136bf78807ac`; waveform `95a98f579816d3e4d3e1d183d9c4752fa907fc665be9cb4beeac8e06405507ed`. Lock EDA livre após conclusão.
- Próximo passo: implementar candidato físico com células HD de atraso adicionais, preservar o ECO anterior, repetir DRC/LVS/PEX e piloto TT, depois SS/FF e cobertura exigida. O ponto de 50 MHz e o resultado TT diagnóstico não são Fmax nem signoff; M3 permanece aberto, demais pendências P3/P5/P8 e Liberty mantidas.


## Checkpoint — 04/12/2026, 00h53 (Manaus)

- Candidato físico sucessor do ECO 8×8 criado em `build/phase6_public_sense_delay_eco_20261204/8x8/core`: sete estágios reais `dlygate4sd3_1` (cinco adicionais à cadeia anterior), mantendo os dois `nor3b_4`, decoder pullup2 e demais conexões. Escolha exploratória motivada pelo ganho de ~1,76 ns observado no piloto RC e incremento TT de ~0,36 ns/estágio no piloto isolado; atraso distribuído e margem em SS/FF precisam de prova. Geração e regeneração independentes exit 0, 14 entradas físicas verificadas, pai read-select SHA `b0c58ef9e475823d742806beaacc41745c0064a5214efb9d06372376b22c5b66`. Core SHA `1b250755cf4dca949201b3e4e868f0b994d277ff1dc26a0786603c674e1dd6ba`, manifesto `1c2a0e20067bf778b5e50cd0d5da21bbb9c711323cc6ab8aeda488421cbce087`. Scripts novos `tools/phase6_public_sense_delay_candidate.py` SHA `0e0921a52020847391fe752a5b3ef4e210c5a79f14da8ec8d3fa8208d8b31ab0` e `tools/phase6_public_sense_delay_flow.py` SHA `a2860bab7df9a193f7957c0f693f3613b94e6c8d515b5fbc13b0700914562e57`, py_compile PASS, preservados os geradores anteriores.
- Fluxo físico iniciado na sessão 19333, colocação `PLACED_PUBLIC_CANDIDATE` 725×590 µm, recibo `7d32fd67f08fbdc17c2b1a9d612157a783d8e6c285d8c5722865be4ef24a6a45`, hashes dos artefatos conferidos. Às 00h53:34, OpenROAD PID 846728 roteando, lock EDA ocupado, 5,3 GiB RAM disponível. Retomar somente esse job, depois DRC/LVS, PEX e teste TT com a identidade do novo GDS. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.


## Checkpoint — 04/12/2026, 00h59 (Manaus)

- Fluxo físico do ECO de sete estágios concluído sessão 19333, chunk ad5336, exit 0. `PASS_CAPTURE_PHYSICAL_FLOW`, `PASS_PUBLIC_STREAM_DRC_LVS`, DRC 0, LVS único, 2271 MOS esperados/extraídos, 17 portas públicas. Auditoria independente de todos os hashes dos recibos e respectivos artefatos aprovada. Diretório `build/phase6_public_sense_delay_eco_20261204/8x8/physical`; flow SHA `f52811756bfad9c17a68a8aa4efbb2478434e0bcc2a10274f0fa1d158b71601f`, stream `a37082f91662905eff3c98fa14bf4eb3045f722fff5f89a91c3185a94a3e7bb0`, GDS `89aa71248de139aaef0add4706ad5b61c7243b6807875dc83c95cc398ff2074b`.
- PEX do novo GDS iniciada na sessão 60994, destino `build/phase6_public_sense_delay_eco_20261204/8x8/pex`. Serializar EDA pelo lock existente. Próximo: verificar exit/manifesto/RC e executar piloto TT linha 7 com identidade física do novo ECO; só então avançar aos demais corners e cobertura. `NOT_CHARACTERIZED`, `signoff_achieved=false`, M3 aberto.


## Checkpoint — 04/12/2026, 01h15 (Manaus)

- Regressão completa de preparação offline com o ECO anterior de dois estágios: sessão 30533, chunk be247c, exit 0; 4 ciclos, 90 ns, 224 vetores públicos, 1092 internos. Plano, identidade física, hash do core RC, oito caminhos de bits e todos os grupos de controles originais conferidos idênticos; nenhuma execução EDA adicional. Manifesto `6c40cf5c5ec3112eabc549a6ffdd277e43956fc6320ee284876982835fd06171`, em `build/phase6_public_sense_delay_probe_regression_20261204/TT_r7_prepare`.
- Instrumentação offline do ECO de sete estágios preparada em `tools/phase6_public_sense_delay_probe.py`, SHA256 `bf5eb2c2c9fa293f133601e3f84e63d6c469f6a3b9b7dfa7272d144c08e696ac`. `py_compile` exit 0. Regressão offline sessão 57448 exit 0, chunk 01a69f: no PEX anterior de dois estágios, a sonda final reproduziu exatamente o grupo de terminais distribuídos da auditoria existente (4 vetores); ligação entre estágios e entrada do AND conferida. A nova instrumentação verifica todos os estágios na PEX e mantém o core RC e os estímulos inalterados. A associação dos sete estágios será auditada após a conclusão da PEX.
- Às 01h15:40 a extração de resistência Magic seguia ativa (PID 855893, runner 855839, sessão 60994, 17m40s, CPU 93,4%, RSS 255388 KiB); lock EDA exclusivo confirmado e nenhum job duplicado iniciado. Branch `integration/phase3-danilo-ss`, HEAD `83d19301`. Próximo passo: auditar a PEX e executar TT linha 7 do novo ECO com as sondas físicas. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.

## Checkpoint — 04/12/2026, 01h22 (Manaus)

- Auditoria offline do envelope de captura dos terminais MOS (CLK local 50%, D válido 20/80%, limites censurados explicitados) em `tools/phase6_public_sense_capture_margin.py`, SHA256 `96d9d2ed166921fa72f961750ed59f7ef3f3506d6d0692cd13e408681a70601b`, py_compile e sessão 93633 exit 0. Baseline físico anterior TT: 4/8 bits com D válido no clock de captura, relatório `b5516b8ef7e7eb3536828b92c64265cea5a857b5257a8982d77a9da9efdd0e0f`. Piloto RC de atraso: 8/8, margem mínima observada antes do clock 0,931692 ns e após o clock ≥4,928520 ns até a janela de observação; relatório `d250be04e768ef3fcfb302e96342729d1f6c450b7c661168f134ec4846d948f7`. Ambos em `capture_margin_audit.json` dos respectivos diretórios TT_read_path_r7 e TT_sense_timing_r7. Margens diagnósticas de uma leitura, sem equivalência física ou constraints setup/hold caracterizadas. Aplicar a mesma auditoria ao ECO novo após simulação.
- Gerador de sete estágios testado offline em 16×8 e 32×8 com respectivos decoders pullup2, chunk ba5a39 exit 0, validação estrutural 18/19 portas, hashes dos textos SPICE gerados em memória `a2c6f912f342f84a89ba4b988281cfcab075d649691fdedf7a89aba0533ca840` e `c2b07d649d19e4343f1bc5cf7b0453a834dd2bc04cf159de0e6d7879a5dd13d6`. Seleção de atraso e validação física/elétrica precisam de prova por dimensão/corner; nenhuma simulação concorrente iniciada.
- PEX 8×8 sete estágios sessão 60994 ativa às 01h22:09, PID Magic 855893, elapsed 24m34s, CPU 93,4%, arquivo .res.ext cresceu de 24 KiB para 440 KiB desde 01h15. Lock exclusivo ocupado. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.

## Checkpoint — 04/12/2026, 01h53 (Manaus)

- PEX do ECO físico 8×8 de sete estágios concluída na sessão 60994, chunk eb9387, exit 0. `PASS_PUBLIC_RC_STRUCTURE`, 2271 MOS, 24429 R, 15213 C, 17 portas, VDD/VSS 1958/1957 terminais MOS alcançáveis, sem curto resistivo entre rails. Nove discrepâncias brutas tratadas pela restauração de capacitância do fluxo; 6608 pares conferidos e zero divergências residuais. `check_pex` independente (chunk 83e241, exit 0) verificou hashes dos artefatos, identidade GDS, DRC/LVS, conectividade de alimentação e marcador final Magic. Manifesto SHA256 `a3ab1465053528b16b4872e95e25c7c5c70f81f952826250ddbacd841d83edc4`; RC restaurado `9ff83dc008b94bd8a128aca2a1d92075227e625fe50d252e287cc9c60972bc6f`; GDS `89aa71248de139aaef0add4706ad5b61c7243b6807875dc83c95cc398ff2074b`. Diretório `build/phase6_public_sense_delay_eco_20261204/8x8/pex`.
- Lock EDA livre na verificação às 01h53:05. Próximo passo: preparar e executar o piloto TT linha 7 com as sondas dos sete estágios e auditar margens de captura. A validação estrutural não encerra a qualificação elétrica. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.

## Checkpoint — 04/12/2026, 01h54 (Manaus)

- Fixture TT linha 7 preparada para o RC do ECO físico de sete estágios, sessão 58250, chunk b5742d, exit 0. Quatro ciclos, 90 ns, 224 vetores públicos, 1116 internos, oito caminhos de bits e sete estágios de atraso associados aos terminais MOS físicos. Manifesto `762953d5bef5ff31e860f786c4693807a0bee35448d492eff407b414f5cde581`, em `build/phase6_public_sense_delay_eco_20261204/8x8/TT_read_path_r7`.
- Execução TT iniciada na sessão 91047. Às 01h54:05, ngspice PID 930408 ativo, runner 930391 com lock EDA exclusivo, RAM disponível 7,1 GiB. Auditar exit, recibos, bits/ciclos, WL→SCLK e margem D/CLK local após conclusão. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.

## Checkpoint — 04/12/2026, 01h56 (Manaus)

- Preparadas offline as fixtures SS e FF linha 7 para o mesmo PEX do ECO físico de sete estágios, sessão 98780, chunk 170642, exit 0. Cada uma tem quatro ciclos, 90 ns, 224 vetores públicos, 1116 internos e sete estágios de atraso fisicamente associados. Manifestos SS `46f40bd67a17c0caf0ef19adaa6d4ea530df0cd6c343da65f31ecdbe83ec8374`, FF `779a8c18d3fda601778bd7886370afab47bbfb2df2ff2b09479b878147f31484`, em `build/phase6_public_sense_delay_eco_20261204/8x8/{SS,FF}_read_path_r7`. Nenhuma simulação concorrente iniciada.
- TT sessão 91047 segue ativa às 01h55:59, PID ngspice 930408, runner 930391, 2m11s, CPU 93,3%, RSS 1505556 KiB, lock exclusivo ocupado. Após auditar TT, usar fixtures SS/FF para verificar a janela temporal em PVT. `NOT_CHARACTERIZED`, `signoff_achieved=false`, M3 aberto.

## Checkpoint — 04/12/2026, 02h43 (Manaus)

- TT do ECO físico de sete estágios concluído na sessão 91047, chunk aee4f1, wrapper exit 1 e ngspice exit 0 em 895,942 s. `FAIL_PUBLIC_RC`, 3/4 ciclos, 6/8 bits, 5505 amostras, zero overlap. Bits 3 e 6 mantiveram estado armazenado correto, mas a saída lida foi 1 em vez de 0. Recibo `977727cd7034a35fc46a3134a804ffc35318954fc4e0cee78c16aebcef22c47c`; audit `e06953f79f0eb07a13fb23cb0ab42afedac4225e31da7f7a75634024abcbc004`; internal `6517af0f4a0675b4ed1ac588eae6a5ca836993b7dcda6b1f670b0c9f20e62eac`; read path `9b0f9ca124cdcc4844f50235a46c253050e338c07bc570efe0f3e8bb9e1c04ea`; captura `bc46a24fb62457f65f6d8e9144b295f24d9a9723ab26549eec9514861b65db96`. Diretório `build/phase6_public_sense_delay_eco_20261204/8x8/TT_read_path_r7`.
- SCLK sobe em 59,345949–59,388585 ns (2,165580–2,208488 ns após WL); D50 dos bits 3 e 6 chega respectivamente em 60,394706–60,397286 e 60,318963–60,320807 ns, após captura local em 60,067645 e 60,070428 ns. Nos bits 0/1/4, margem mínima D válida antes da captura de aproximadamente 0,142/0,178/0,100 ns. O atraso físico medido por estágio é aproximadamente 0,60 ns. Seleção exploratória de cinco estágios (dois a menos), visando antecipar SCLK em ~1,2 ns, aproximando o piloto de sensibilidade aprovado (58,064–58,108 ns). A nova geometria e PVT precisam ser comprovados; SS/FF preparados para sete estágios ficam preservados, sem promover o candidato reprovado. Às 02h43:06 nenhum processo EDA ativo e lock livre; HEAD 83d19301, git diff --check PASS. `NOT_CHARACTERIZED`, `signoff_achieved=false`, M3 aberto.

## Checkpoint — 04/12/2026, 02h44 (Manaus)

- Sucessor de cinco estágios criado em `build/phase6_public_sense_delay5_eco_20261204/8x8/core`, `STRUCTURAL_PASS_SENSE_DELAY_ECO`, core SHA256 `8350e1625701bc22758befdfcb7d68ee6dc812e09815392ecbc5408d436247e2`, manifesto `f7491f47f123460259716a616b1bfe5d2cadd546ec37b9d3344fc13f4bc8ba57`. Fluxo físico com regeneração e verificação dos blocos, sessão 21521, placement `PLACED_PUBLIC_CANDIDATE`, recibo `c93a2bb61b433095c79b61c56175b35c0c0eb61d02eae8c00f7898f0e0982782`; hashes dos artefatos conferidos. Às 02h44:12 OpenROAD PID 997735 ativo em roteamento, runner 997659 com lock exclusivo. Após DRC/LVS aprovados, executar PEX e repetir TT linha 7 instrumentado com cinco estágios; preservar os resultados anteriores e manter `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.


## Checkpoint — 04/12/2026, 02h54 (Manaus)

- ECO físico 8×8 com cinco estágios concluído na sessão 21521, chunk 8cf8a7, exit 0. `PASS_CAPTURE_PHYSICAL_FLOW`, `PASS_PUBLIC_STREAM_DRC_LVS`, DRC 0, LVS único, 2255 MOS esperados/extraídos e 17 portas. Auditoria independente dos recibos e artefatos exit 0 (chunk 2099ca). Flow SHA256 `b3b3fe582f52d6bada17b3fd0b73cf41f8a2a16c3e698923b894ab77a53e5872`, stream `b30259be793258658abdb5c6d32fb0f29e51c237acbc666e163e6e896fa54385`, GDS `a733bc7964e2873d00c495f1ce06bcc9960de7e1bb8023583b2d3d3da37570e2`.
- PEX do novo GDS iniciada na sessão 69615, chunk eee253, usando Magic 8.3.703 e CAD_ROOT explícito, em `build/phase6_public_sense_delay5_eco_20261204/8x8/pex`. Próximo: auditar manifesto, hashes, alimentação, capacitâncias e conclusão; preparar TT linha 7 instrumentado após aprovação estrutural. Branch `integration/phase3-danilo-ss`, HEAD `83d19301`. RAM disponível antes da PEX 6,8 GiB. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.


## Checkpoint — 04/12/2026, 02h56 (Manaus)

- PEX cinco estágios sessão 69615 permanece ativa, Magic PID 1011605, CPU 92,8%, extração de resistências e lock EDA exclusivo ocupado. Fila local serial sessão 41117, runner host PID 1014872, `WAITING_FOR_PEX`, em `build/phase6_public_sense_delay5_eco_20261204/8x8/diagnostic_queue/status.json`, SHA256 do runner `36b06f310a20402d27cb5b262a4a97726dca4606ad12ec11b0d2623f2c27fe15`. O runner aguarda o lock existente, audita PEX e identidade física, prepara/valida TT, SS e FF linha 7 em série, com auditoria independente de recibos e margens. Interrompe a sequência se houver reprovação ou erro; nenhum resultado futuro presumido. Os cinco documentos são atualizados após resultados comprovados. `py_compile` e `git diff --check` no container passaram. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.


## Checkpoint — 04/12/2026, 03h28 (Manaus)

- PEX do ECO 8×8 cinco estágios aprovada por auditoria independente `check_pex`, manifesto SHA256 `37be47c73358f050febf8c127a472a2649a826511bb8b9782e2f7bd191bad4ce`, identidade GDS `a733bc7964e2873d00c495f1ce06bcc9960de7e1bb8023583b2d3d3da37570e2`, MOS 2255, zero divergências capacitivas residuais e conectividade de alimentação verificada. Fila serial `build/phase6_public_sense_delay5_eco_20261204/8x8/diagnostic_queue`. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.


## Checkpoint — 04/12/2026, 03h40 (Manaus)

- ECO 8×8 cinco estágios, piloto TT linha 7, wrapper exit 0, ngspice exit 0, 4/4 ciclos, 8/8 bits, 8/8 válidos na captura, WL→SCLK [0.9636250921330856, 1.025791141235338] ns. Recibo `e30b014f26c9e8d36dc5708c7fe7b6c3c8d56b68a56ea43ae20864cd71c562e9`, audit `86fdbd597c59bd5f7f47e204558d3b7a100ce9385e59fb664b6af1b627f4b289`, margin `db53fb112a5f5df4a82ac220003c34b2faf4a70c15148c88b83e40de4e796888`, read path `dd57dcb89495d102db5580c259a346d08b89f9023516d289f0d1883ff3843361`. Gate diagnóstico PASS, evidências em `build/phase6_public_sense_delay5_eco_20261204/8x8/TT_read_path_r7`. Necessária cobertura completa para caracterização. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.


## Checkpoint — 04/12/2026, 03h52 (Manaus)

- ECO 8×8 cinco estágios, piloto SS linha 7, wrapper exit 1, ngspice exit 0, 2/4 ciclos, 3/8 bits, 3/8 válidos na captura, WL→SCLK [1.4151286716630764, 1.476081817541413] ns. Recibo `3219deebe7cdf1fba7d02784bf9c68f1c8175e2200501ecbea1d2036257167b1`, audit `a9b02db936e0cb5ed69f63a740303bd547c2904a293a0ada67794175cf477d2f`, margin `49f5aeef64be3280b304c606406a25ace6dda251f54d8dd89fa6fca1c08aa8e0`, read path `7689abf6ae73431e02919f5d592020f61f1a7b621a836c3658eb73788b1d7386`. Gate diagnóstico FAIL, evidências em `build/phase6_public_sense_delay5_eco_20261204/8x8/SS_read_path_r7`. Necessária cobertura completa para caracterização. `NOT_CHARACTERIZED`, `signoff_achieved=false`, Marco 3 aberto.

## Checkpoint — 03/12/2026, 23h29 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `83d19301`. Piloto TT READ_SELECT drive4 concluído, sessão 77370 exit 0, ngspice exit 0 em 880,493 s. Validação independente de hashes dos inputs, modelos, simulador, runner, log, waveform, checkpoints e artefatos internos concluída exit 0. Recibo SHA256 `36828ecf95de05a36d1965c86c8c6aadc1416380f36484e85d0a7d75064b369f`, audit `eb9b6dc493da85ba48e7409b0c0aaf088eac5f28b2092bfe8f100819e3fd0020`, internal audit `d7a2cd46cea29e580df324c62b1a9706d1c274688ea0e7674adb546d01ae8934`. Evidência `build/phase6_public_capture_eco_20261203/8x8/TT_read_select_drive4`.

- D do FF de leitura cruzou 0,9 V em 48,155862/48,156034 ns, CLK em 50,557057/50,557238 ns (D antecede CLK em 2,401–2,401 ns), Q em 52,143022/52,191193 ns. READ_SELECT simultâneo 1,753511 V antes da borda; após captura (51–59 ns), READ_Q 1,796532 V, PCLK 1,775512 V e SCLK 1,798403 V. WL7 selecionada e exclusiva, gate/ownership aprovados, zero overlap. Falha anterior de captura recuperada no modelo de sensibilidade.
- Resultado elétrico completo ainda `FAIL_PUBLIC_RC_SENSITIVITY_DIAGNOSTIC`: 3/4 ciclos, leitura 4/8 bits, esperado 0xA4, observado 0x37 na janela 62–65 ns. Bits incorretos 0, 1, 4, 7. A escrita passou os critérios de seleção/ownership existentes, que não comprovam armazenamento individual. É necessário localizar armazenamento, diferencial BL/BLB, decisão do sense e captura de saída. Piloto `DIAGNOSTIC_ONLY`, sem equivalência física.
- Com a recuperação comprovada da captura, fluxo físico isolado do sucessor `nor3b_4` iniciado sessão 7731, destino `build/phase6_public_read_select_eco_20261203/8x8/physical`. A troca física precisa de DRC/LVS/PEX próprios e nova validação com dados internos para investigar os bits restantes. Não iniciar EDA concorrente. Não considerar o ECO eletricamente aprovado. Caracterização P5/P8, Liberty e aceite M3 continuam pendentes.

## Checkpoint — 03/12/2026, 23h13 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `83d19301`. Retomada após leitura integral dos cinco documentos e consulta à memória Codex. Preservados os artefatos e arquivos de lock históricos. PEX e recibos do diagnóstico TT anterior revalidados por SHA256.

- Diagnóstico físico do FF de leitura `Xmapped12725`: terminais CLK MOS X318/X2148 cruzam 0,9 V em 50,556896403/50,557073792 ns; terminais D MOS X996/X1476 cruzam em 50,562512262/50,562974191 ns. D chega 5,438–6,078 ps após CLK, confirmando a perda de captura observada. O driver READ_SELECT `Xmapped12675` é `nor3b_1` (8 MOS associados por geometria e conectividade); WRITE_SELECT `Xmapped12685` é `nor3b_4`. O piloto modifica exclusivamente o drive READ_SELECT, adicionando 24 cópias MOS em paralelo ao RC existente, com estímulos, vetores e checkpoints preservados. Não representa equivalência física nem caracteriza setup/hold.
- Preparação exit 0, sessão 90085. Novo runner `tools/phase6_public_read_select_sensitivity.py` SHA256 `fb1409a3dcc4e03dc38a26b7bd93373dea3c1b14778aeb5476ef1d686a84fe88`. Pasta `build/phase6_public_capture_eco_20261203/8x8/TT_read_select_drive4`; `sensitivity.json` SHA256 `417ce1f9b294077b05599b8b8452cb499d22e1e9b2f08ec8251e05e0e9ae7945`, `manifest.json` SHA256 `fa4bc0eb6fb0092ec942f37d4edf45069afcbe6bafda9d93728f261c42e22365`. Cadeia de proveniência e entradas revalidadas antes da preparação. Os cruzamentos e terminais estão registrados no relatório de sensibilidade.
- Piloto TT iniciado às 23h13:15 (sessão 77370), ngspice PID 709758 e runner PID 709731 observados ativos, lock EDA exclusivo ocupado. Resultado elétrico pendente. Após conclusão, auditar saída, recibo, hashes, critérios públicos e grupos internos; se a captura recuperar, avaliar dimensionamento físico `nor3b_4`, gerar novo GDS e repetir DRC/LVS/PEX e TT/SS/FF. Não duplicar job. P5 ADDR v2 permanece preparada; caracterização, Liberty definitiva e aceite M3/M4 ainda pendentes.


- 2026-12-03T23:16:46-04:00 — Preparação estrutural do sucessor do ECO público 8×8, sem iniciar EDA concorrente. `build/phase6_public_read_select_eco_20261203/8x8/core` passou `STRUCTURAL_PASS_CAPTURE_ECO` (sessão 90320 exit 0). Diff do core anterior confirma uma única substituição, `Xmapped12675` de `nor3b_1` para `nor3b_4` (definição PDK pinada já presente devido ao WRITE_SELECT). Core SHA256 `b0c58ef9e475823d742806beaacc41745c0064a5214efb9d06372376b22c5b66`, manifesto `aab705222eaf8ead977dc2e4f120a35b0b59b6cf7d94ceb6b6742c850884f9b7`; gerador `tools/phase6_public_read_select_candidate.py` SHA256 `47107a4a47e5dfe24fed8936f32ceb5ddb9aa8439b0b74173121f9e1dc9e32d8`. Fluxo físico sucessor `tools/phase6_public_read_select_flow.py` SHA256 `27c296189d0431a508829bb42468fd94f3ff36897b309013056212f3851036df`: preflight exit 0 (sessão 91361), 13 entradas e regeneração do core conferidas. Os geradores e fluxos originais permanecem com seus hashes históricos. Célula PDK física nor3b_4 tem 26 MOS (nor3b_1 tem 8); o piloto de 24 clones tem valor diagnóstico e não substitui o novo PEX. A execução do fluxo físico depende da avaliação do piloto TT ainda ativo. NOT_CHARACTERIZED; signoff_achieved=false.

## Checkpoint — 03/12/2026, 12h44 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`. Lock EDA livre, sem processo EDA ativo na inspeção.

- Diagnóstico TT linha 7, sessão 70577, concluído em 652.535 s com ngspice exit 0. Fixture `build/phase6_public_capture_eco_20261203/8x8/TT_control_probe_r7`, 307 vetores adicionais em 15 grupos, estímulos e demais entradas idênticos ao diagnóstico original. `FAIL_PUBLIC_RC`, 3/4 ciclos, 8/8 bits. `DIAGNOSTIC_ONLY`. Hashes de todas as entradas, checkpoints públicos, ondas internas e recibos conferidos. Manifest `3934f047f7c877b5260460722d0c640e99a6b37d9f7d74480c8bcfcdefc49767`, recibo `6da9c3ae3787ca2a7e678b854491b3bc955a64695dc71983d342e24e0c4e5e72`, audit `98d9e268121629b619f9d4ba67ee2ef24ff4988093156f0fa394fcf93df02381`, internal audit `e8a57966777787b0c134e85ca15aeb2e9a1980d36143344b58aefceeefccbd1f`.
- Na leitura (47–50 ns), READ_SELECT máximo simultâneo do mínimo de todos os terminais 0,728837 V; em 50–51 ns, apenas 1,026496 V, enquanto CAPTURE_CLK atinge 1,690214 V. Em 51–59 ns READ_SELECT alcança 1,793881 V, porém READ_Q permanece baixo (máximo simultâneo do mínimo 1,526 mV), PCLK 0,348 mV e SCLK 1,211 mV. Escrita tem WRITE_SELECT 1,76685 V já antes da borda e WRITE_Q/PCLK ativos após a captura. Evidência aponta atraso do seletor de leitura sob RC e perda de captura. Verificar cruzamentos por terminal D/CLK do FF, separar carga capacitiva e resistência e dimensionar seletor/driver de leitura em piloto. Repetir DRC/LVS/PEX e TT/SS/FF após ECO físico, com mesmos critérios; depois validar todas as linhas e macros públicas. Nenhuma correção elétrica comprovada ainda.
- P5 ADDR v2 permanece preparada; setup/hold, controles, timing, Fmax, potência, energia, SNM, Liberty e aceitação coletiva seguem abertos. Preservar histórico dos pilotos interrompidos e reauditorias; não confundir medidas de piloto com caracterização final. Retomar EDA serial após decisão técnica sustentada pelas medições.

## Checkpoint — 03/12/2026, 12h13 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`. Preflight: 13 GiB RAM, 7,7 GiB disponíveis, swap 4 GiB livre, lock EDA livre, sem EDA ativa, `git diff --check` limpo.

- ECO público 8×8 DRC 0, LVS único, 2213 MOS, 17 portas. PEX `build/phase6_public_capture_eco_20261203/8x8/pex` concluída `PASS_PUBLIC_RC_STRUCTURE`: 23941 R, 15180 C, 6634 pares capacitivos sem divergência final (9 brutas), 1906/1899 terminais MOS VDD/VSS, sem curto. Manifest SHA `4c1f8b1e592145e5d789aa53ab05985ff9741d8af4feae8ba437cb838999ba44`; RC bruto `c22a1fe9001d55152f4e7181c01e73c6cc875dd2bf2994b4bec81c975d681d7d`; RC restaurado `e2f46748ec51f6e1117de41650ae17bc558b598b06300f95c02491c0570f485f`; GDS `99cc65564e5c0c9469daf1bd99e8a165f2554480f651d9b2b6854466273677cd`. Replay independente sessão 9831 exit 0 validou 12 artefatos PEX, hashes e terminais LVS. Código original da sessão PEX ainda a recuperar.
- `TT_diag_r7/attempt_1`: prepare exit 0, wrapper exit 1, ngspice exit 0 (662,1 s); `FAIL_PUBLIC_RC`, 3/4 ciclos, 8/8 bits, sem overlap, ownership true, `gate_ok=false`, `selected_row_ok=false`. Replay independente confirmou a auditoria nativa. SHA audit `cc29c1452e1e8d7169e74aa39f777164056278bf7ddcff42ef018320c45b1997`, receipt `449de68dfb8c37db0e2ae82f617c51df00264e7112dc9a763c2ad98617eb156a`, waveform `b590ad5ce379bd176e436e9e3a1e0625c8d3ddde069a95ee0c9d5e5de5bff5c2`, fixture manifest `27537b4da4f3cb47c534f59f6e980d8e11ce9947245f427f69a48ed2f7abed3e`.
- WL7 (16 terminais MOS) na janela 31–39 ns da escrita: máximo do mínimo 1,80106457 V. Na leitura 51–59 ns: máximo do mínimo 18,9259624 µV, máximo de qualquer terminal 19,0012064 µV. Todos os oito grupos TE_B (10 terminais por bit) permanecem entre 1,7999321 e 1,80001119 V em 62–65 ns. Bits observados podem ser carga residual. Próximo diagnóstico: observar seleção de leitura, clock de captura, READ_Q, WRITE_Q, PCLK e sense no RC distribuído com estímulo original e critérios preservados.
- Decoders pullup2 8/16/32: 18/18 verificações físicas/PEX, 9/9 elétricas isoladas 10 fF; margem SS32 5,0237 mV sobre 1,44 V. Integração pendente. Piloto captura 57/57 (33 carga real), complementar 12/12; nor3b_4 + dois dlygate4sd3_1 selecionados. P5 ADDR v2 36 âncoras, 18 arcos, ainda sem execução; manifesto `960bb3968f5bb206ddd62c11f4e5ef7f9e6a5a2e71315aad10765950cf19e6e4`. Priorizar falha pública e serializar EDA. P5/P6/D1 e aceitação coletiva continuam abertas; Liberty qualificada 0/4.

## Checkpoint — 03/12/2026, 10h45 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`.

- PEX do ECO público 8×8, sessão 13936, continua em extração resistiva. Às 10h44min58s runner PID 144622 detinha lock EDA; Magic PID 144649, elapsed 11m04s, CPU 95,1%, RSS 244.956 KiB. Sem resultado elétrico novo.
- Rotina `tools/phase6_public_capture_diagnostic_queue.py` SHA `124d405486929bb7b835191ff427e1a1a2d033bc869618d3982cf1256f9100de` reforçada com verificação dos terminais de alimentação contra a referência LVS, marcador de conclusão ngspice, ausência de erros e recomputação das contagens de ciclos/bits. `py_compile` e sete verificações sintéticas passaram (uma positiva e seis negativas). Reauditoria histórica recusou corretamente a identidade divergente do runner. Aliases físicos TE_B e WL7 presentes no arquivo .ext; contagem de terminais RC ainda depende da PEX concluída.
- Fila de diagnóstico TT linha 7 iniciada, sessão 35421, PID 146884 aguardando o lock, `build/phase6_public_capture_eco_20261203/8x8/TT_diag_r7/status.json` em `WAITING_FOR_PEX`. Após aquisição, confere a PEX e os hashes, prepara fixture com checkpoints e medições públicas, executa sob lock, reaudita amostras nativas e repete uma vez em caso de timeout. Falha elétrica ou proveniência inválida exige diagnóstico; nenhuma aprovação elétrica presumida. P5 ADDR v2 preparada, ainda sem execução. Não iniciar EDA concorrente.

## Checkpoint — 03/12/2026, 10h37 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`.

- Decoders ECO isolados 8/16/32×8: 18/18 etapas físicas e elétricas aprovadas; margem SS 32×8 de 5,0237 mV acima de 1,44 V exige verificação integrada. LEF e pilotos de captura validados no checkpoint anterior.
- ECO público 8×8 `PASS_CAPTURE_PHYSICAL_FLOW` (sessão 47444 exit 0). Roteamento sem violações, GDS final DRC 0, LVS único, 2.213 MOS, 17 portas, 32 hashes de artefatos de placement/route/stream conferidos. Recibos em `build/phase6_public_capture_eco_20261203/8x8/physical/flow.json` SHA `39027d0e25e76bc0f0d3f9a8e9baddf8f7edb21a0b878cce53a8c86d92da9440`.
- PEX 8×8 em execução, sessão 13936, runner PID 144622 detém lock EDA, Magic PID 144649 em extração resistiva; destino `build/phase6_public_capture_eco_20261203/8x8/pex`. Após saída 0 e auditoria estrutural, preparar `phase6_public_rc_fixture.py` TT linha 7 com `--diagnostic --checkpoints --measure-public`, verificar função e ownership por amostras nativas; ampliar cobertura e dimensões apenas mediante resultados elétricos.
- P5 ADDR v2 preparada, 36 âncoras revalidadas, isolamento de falhas de proveniência testado sem EDA. Campanha `build/phase3/p5_addr_matrix_20261203_v2/campaign.json` SHA `960bb3968f5bb206ddd62c11f4e5ef7f9e6a5a2e71315aad10765950cf19e6e4`. Simulação pendente. Priorizar lock único e preservar a v1. Permanecem setup/hold, controles, Fmax, energia, potência, SNM, Liberty e aceites M3/M4.

## Checkpoint histórico — 03/12/2026, 10h24 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`.

- Piloto segmentado original: 57 simulações exit 0, 33 carga regenerativa real e 24 carga estática diagnóstica; todos os valores esperados presentes. O verificador antigo exigia marcador textual ngspice- ausente no formato batch desta versão. Corrigido para conferir linhas positivas, seção de medições, tempos totais finitos, ausência de erros e código de saída. Runner SHA `8b4e5af3d766eb3c68d31234d74cb4aec8c345ff639a807e7610e438244f6b2d`.
- Reauditoria independente sessão 67047 exit 0, 57/57 PASS_PILOT_MEASUREMENTS, 33/33 com carga real. Preservados os recibos e logs originais. Manifesto original SHA `cc84b79a8e04ef9810c16fb7e3cd00dbe27ce21c71d961f8066a4d4ea7922e70`; manifesto derivado `build/phase6_capture_cells_reaudit_20261203/manifest.json` SHA `375af232a32bf593e3ce9d725ce9086a2b7c77648f724c526ceb2b67c6f8dacd`; verificador `tools/phase6_capture_pilot_reaudit.py` SHA `f21f0b647dd755c38cdea013eb1feb2a08fd132b019386d834a020f61437c43b`. Identidade de deck, modelos, binário, hashes e medições conferida. Escopo isolado esquemático.
- Driver nor3b_4 apresentou menores atrasos de subida/descida nos três corners (subida TT/SS/FF 180,36/249,83/138,38 ps). Avaliar cadeias de dois e três estágios dlygate4sd3_1 e clkdlybuf4s50_1 para aproximar o atraso diagnóstico e selecionar candidato físico. Próximos gates: LEF do decoder ECO, integração física 8×8, função RC integrada, expansão 16/32×8, matriz P5 e demais critérios. Sem commits/push.
- LEF dos três decoders ECO aprovado, sessões 74551 e 38897 exit 0, OpenROAD leu os abstracts e hashes conferidos: 8×8 166.50×434.28 µm, 14 pinos, SHA `450eda3879c67d50dbde56af2170ad7c269844c71fe1d89cfa98d69dbaca4f7d`; 16×8 172.90×709.28 µm, 23 pinos, SHA `26eaa98fbec1eaa3f68e32af35951f26448c396f65b77a4827d671dae48bd2ab`; 32×8 182.50×1234.28 µm, 40 pinos, SHA `b07586258678b63c517d3f88021cdf061e708dfd0ac35d948d20bde5049ed4c4`. Pasta `build/phase6_decoder_pullup2_abstract_20261203`. Regressão do verificador de captura: log real PASS, seis casos negativos corretamente FAIL. Campanha complementar de atraso sessão 70157 iniciada, 12 casos reais (s8/s9/s20/s21 em TT/SS/FF), sob lock EDA.
- Campanha complementar de captura sessão 70157 exit 0, 12/12 casos reais aprovados; manifesto SHA `d5e6a8880bc5aadbdfdf3653f6f566bd744d5fc58f580ca6270322ed45e3e4b1`. Selecionado candidato exploratório nor3b_4 + dois dlygate4sd3_1 (s8), TT/SS/FF subida 951,52/1295,33/766,63 ps e descida 905,82/1285,44/698,17 ps. Incremento TT sobre s0 ~728/735 ps, próximo de 693 ps ideal de RC 1 ns a 50%, sem equivalência integrada presumida. Core 8×8 sessão 25683 exit 0 STRUCTURAL_PASS_CAPTURE_ECO, SHA `31f8806ae6270fb8bf6c4068e3271175b92b6603bbec0aede74068f58b9c179f`, manifesto `df450635f4de7c1f60bd7ae44afa89a460cf287a7d89ee1e553b6102c3960c38`. Fluxo físico 8×8 sessão 47444 iniciado, verificar recibos e lock antes de PEX ou outro EDA.

## Checkpoint histórico — 03/12/2026, 10h03 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`.

- Fila ECO decoder pullup 2 concluída `PASS_ISOLATED_DECODERS`, 18/18 etapas aprovadas (native/stream/PEX e TT/SS/FF nos três tamanhos 8/16/32×8). Reauditoria da fila sessão 95597 exit 0. SHA queue `20b3119853b0ecb392880dc1f32b93b872431f60337e0c2390dc28656b0defb9`. 9/9 verificações elétricas isoladas, carga de 10 fF por saída.
- 32×8 TT retry1 aprovado, exit 0, motivo `WAVEFORM_EXPORT_PRECISION`, 32/32 endereços, 13083 amostras, 2944 platôs por fase, mínimo selecionado 1.799512133 V, máximo incorreto 0.000336278 V. Audit SHA `17260ccf2f00a703c99ed0d31ced27b4b27992ef705d23813585abbbc2579206`, waveform `7ab5cedea4454446c56b51d85d0991a33223a148bb1a509cc880954e8c993900`, manifest `92bc54e90bf975b8f69f2ed8fde68991d8bc77294919fcbc207f56fb776c0424`. Tentativa original preservada. SS 32×8 permanece com margem isolada de 5,0237 mV acima do critério de 1,44 V; validar carga integrada.
- Às 10h03, nenhum processo EDA ou lock ativo. Piloto segmentado de captura 33 casos reais e matriz nominal P5 36 âncoras ainda `PREPARED`. Prioridade: captura segmentada, integração física e RC das macros públicas, matriz P5 e demais arcos, potência/energia/Fmax/SNM, Liberty e aceites M3. Sem commits/push.

## Checkpoint histórico — 03/12/2026, 02h20 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`.

- Fila física pullup 2: 8×8 e 16×8 completos em TT/SS/FF isolados, 32×8 SS/FF aprovados. Native/stream/PEX dos três tamanhos aprovados. Recibos auditados pela fila: 32/native PASS exit 0, SHA `5d4db1067f7388b8b07f549ada4ba31c7cb7a51deee62f6513762029fb1c8e91`; 32/stream PASS exit 0, SHA `67fef9f4316e697ad8918a7a0eead1310c0b66670aff620d708d3b20d4e4cb2a`; 32/pex PASS exit 0, SHA `ab3f17719fde5cd79fe3fcb0ea29cad17bed9a8efc6e5fbeab43b59491d09784`; 32/SS PASS exit 0, SHA `ff83b9c79b1e4388983430b86cb46d3910e46d977248c763149eeba665269ba8`; 32/TT RUNNING; 32/FF PASS exit 0, SHA `5fdde2cb14c6926586488cd9ca7222c90f1e1cbb89c425037fb0d90e3ead01a5`; 8/native PASS exit 0, SHA `da860e53d25e6b8445b7ec697741bfbd0397634f8c706f9af1a49410e0218e9b`; 8/stream PASS exit 0, SHA `618f559a90dd429cd439dfad162941b8fb7998d777fc4392e7dd1f575e4322da`; 8/pex PASS exit 0, SHA `2cc15c60e19dba6d0c1736ea52047d488c2e1055890c1853cea0432f46ac1090`; 8/SS PASS exit 0, SHA `2b57d49553785ffa3b1fdafd0a466d8d43656b7d97abc4246613f1bfb4ad72a2`; 8/TT PASS exit 0, SHA `fde5e2ea807c084ff8c0f5381a140e35edd601e1b9a82af71a3cc4e9fabd7878`; 8/FF PASS exit 0, SHA `fbd77287ec41de42570e4da4a153336cf62f5da00b0fc90b8bf033cdd6ffb93e`; 16/native PASS exit 0, SHA `3358d10ae05ae73ab3df81562536c66eec82e44ac7a9f9d919a700b2b954dea4`; 16/stream PASS exit 0, SHA `0c6aeb59954a84f970bb153c80288107fbf4be33860967a18ca86db52151795e`; 16/pex PASS exit 0, SHA `9f5ce5dd30c3198f129cf645b1fc0a3a8f79854e3462019888c44c5cc276ec2f`; 16/SS PASS exit 0, SHA `8099e0a594b6dcc618a3b1cb0e13ca50a7b538eb0cf98d7f1966dbf7783d3b32`; 16/TT PASS exit 0, SHA `1e56abef9b347d58f1fbba4a42d37da9147bdd3c5b994c52cff9c9a38800af76`; 16/FF PASS exit 0, SHA `7871531f46ea6491e9c4d1349fddc723846e25359b5f64982f0c17733d3f3ab5`. Escopo elétrico isolado com carga 10 fF por saída.
- TT 32×8 original completou 257 ns (13083 linhas), mas exportou dois timestamps idênticos consecutivos com tensões distintas. Corrigido `tools/phase6_decoder_rc_timing.py` com `set numdgt=17`, SHA `b90b26c2d7e68095c3d4903b0fa74429c4deefb92f7ed988ab672be2a38a7d73`. Retry limitado verifica hashes, saída, manifesto, modelo, waveform e a assinatura de precisão; preserva original. Fila anterior terminou às 02h18; nova sessão 65558 iniciou 32/TT_retry1. Verificar seu estado antes de outro EDA.
- Preparada matriz P5 nominal de 18 arcos/corners, 36 âncoras para os seis arcos faltantes de ADDR0/ADDR1 em leitura. `build/phase3/p5_addr_matrix_20261203/campaign.json` SHA `b1740049e32372eaf69d2e839614baa9cd7df59f3ab66b40d56f06da69ac59a4`; runners `tools/phase3_p5_addr_matrix.py` e `tools/phase3_p5_addr_matrix_queue.py`, replay e refinamento de bracket até 250 ps. Preparação exit 0, simulação pendente. ADDR0 original 42/42 executados, 24 PASS e 18 FAIL com brackets provisórios.
- Piloto de captura segmentado preparado em `build/phase6_capture_cells_split_20261203`, exit 0 de preparação. Executar após decoder, avaliar células físicas e função integrada, depois P5 e gates restantes. Aceites M3, Liberty qualificada e caracterização integral pendentes. Sem commits/push.

## Checkpoint histórico — 03/12/2026, 02h11 (Manaus)

Fase 3 aberta, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`.

- ECO físico do decoder 32×8 pullup fator 2: SS RC isolado `PASS_EXPLORATORY`, exit 0, 32/32 endereços, 12853 amostras, 2944/2947 platôs, mínimo selecionado 1,4450237 V (margem de apenas 5,0237 mV sobre 1,44 V), máximo incorreto 0,00286884384 V; rise 1,2376–1,41493 ns e fall 0,36859–0,39664 ns. Carga 10 fF por saída. Fila verificou replay, hashes e proveniência. Wave SHA `50c57660f1b83075c4c0efccdf3540f474595a691b8ad31d985c03b40bc043c1`, manifest `c13cba2c84c89e975b481b60f5c92ea684cb89a715e03439a7c1b7d889078801`, audit `ff83b9c79b1e4388983430b86cb46d3910e46d977248c763149eeba665269ba8`.
- Às 02h10: fila sessão 81414 em 32/TT, PID ngspice 90385, lock EDA PID 90384, 32/FF e 8×8/16×8 pendentes. Não iniciar EDA concorrente. A margem SS requer avaliação na carga integrada e domínio final.
- Pendências: TT/FF e demais decoders, captura pública segmentada, função RC integrada, setup/hold dos demais arcos, controles, Fmax, energia/potência, SNM, Liberty e aceites M3. Sem commits/push.

## Checkpoint histórico — 03/12/2026, 02h07 (Manaus)

Fase 3 / Marco 3 abertos. `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`. P0 fechado; P1 reprodução local concluída/distribuição externa pendente; P2/P4 técnico v6 fechado; P3 aceite coletivo pendente; P5/P6/D1 abertos.

- Probe SS original concluído e reauditado: 32 caminhos, 396 vetores únicos, 12860 amostras, 18 hashes de modelos, status `DIAGNOSTIC_ONLY`. Manifesto SHA `eef8464b882c5776b58d2268728cee9fee6ef31f71872fa64a03e8b3075fd112`, diagnóstico SHA `6e965fac34982c17bc7d58d1fb53aecdd887c189d23918a215a93a399d5d1ba8`. Lanes 2/3 atrasam a passagem a 80% da saída para 5,549–5,552 ns, além do limite de 5,5 ns; redução de resistências anterior insuficiente.
- Diagnóstico SS com 32 pMOS de saída em paralelo (fator 2, RC original fixo) concluído, sessão 96801 exit 0. `DIAGNOSTIC_ONLY` / `PASS_EXPLORATORY`, 32/32 endereços, 12899 amostras, 2944 platôs por fase, mínimo do platô ativo 1,57497616 V, máximo incorreto 0,00217086198 V. Manifesto SHA `9199d486754d029b950b3736ea801dc38499e7fa31541a00a712c826fbc9cbf4`, recibo `154dd68d2c0ff5af43517b7a387a73756a85f8544e3cc81b2b1751a6c9601a5d`, audit `4934a124f358543b4e1547dddf84ff2c707546d5136b1ec13af87e0f75cde66c`. Repetição independente dos critérios a partir da onda, hashes de entrada/saída, runner e 18 modelos conferidos.
- ECO físico versionado `--output-pullup-factor 2` em diretório novo `build/phase6_decoder_clock_gate_physical_20261203_pullup2`. Referência original fator 1 regenerada byte a byte; contagens 8/16/32: 171/293/543 MOS (original 163/277/511). Native 32×8 sessão 37452 exit 0, DRC 0/LVS único, 11 hashes conferidos, SHA `5d4db1067f7388b8b07f549ada4ba31c7cb7a51deee62f6513762029fb1c8e91`. Stream exit 0, DRC 0/LVS único, 7 hashes, SHA `67fef9f4316e697ad8918a7a0eead1310c0b66670aff620d708d3b20d4e4cb2a`. PEX exit 0, 543 MOS, 3809 R, 3289 C, 40 portas, 1312 pares e 0 divergências, 8 hashes, SHA `ab3f17719fde5cd79fe3fcb0ea29cad17bed9a8efc6e5fbeab43b59491d09784`. A validação elétrica RC física do ECO permanece pendente.
- Nova rotina `tools/phase6_decoder_recovery_queue.py`, fila serial `build/phase6_decoder_clock_gate_physical_20261203_pullup2/queue.json`, sessão 81414. Estado observado: 32/native=PASS, 32/stream=PASS, 32/pex=PASS, 32/SS=RUNNING, 32/TT=BLOCKED_DEPENDENCY, 32/FF=BLOCKED_DEPENDENCY. Verifica saídas, hashes, identidades de dependências, DRC/LVS/PEX, modelos e replay elétrico; preserva tentativas, continua casos independentes, prevê retry limitado de timeout com nova pasta e timeout ampliado. A fila não promove signoff. Piloto de captura `tools/phase6_capture_cells_pilot.py --split` passou compilação Python e geração de casos isolados, com recibos por tentativa, fallback de carga estática dos MOS SCLK explicitamente diagnóstico, continuidade após timeout e preflight; execução ainda pendente. Pinagem das células HD e dos amplificadores conferida nos subcircuitos instalados.
- Próximos gates: confirmar TT/SS/FF dos decoders extraídos, executar piloto segmentado e ECO de captura pública, função RC integrada, caracterização P5, Liberty e critérios/aceites M3. Manter serialização EDA, sem commits/push.

## Checkpoint histórico — 03/12/2026, 01h49 (Manaus)

Fase 3 / Marco 3 abertos. `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`. P0 fechado; P1 reprodução local concluída/distribuição externa pendente; P2/P4 técnico v6 fechado; P3 aceite coletivo pendente; P5/P6/D1 abertos.

- Fila RC física do decoder 32×8 concluída: SS exit 1, TT exit 0, FF exit 0 às 01h18. FF `PASS_EXPLORATORY` 32/32 endereços, 13230 amostras, platôs 2944/2944, mínimo selecionado 1.799847870 V, máximo incorreto 0.0000966064 V; subida 0,790945–0,899018 ns e descida 0,205760–0,231584 ns. Audit SHA `513ec882e436910f4a18764a99839a5ffd88a271751c0045a97054b6efd31c84`. TT e FF aprovados no escopo isolado; SS falha no platô de 16 endereços.
- Sensibilidade SS N2/N3: ngspice exit 0, audit `DIAGNOSTIC_ONLY` / critério isolado FAIL, 18 hashes de modelos conferidos na execução. Manifesto `0dc5c9ddc6d5b698dd4bf5ba5506a3a50610b8b44ff959cec23cde6fae227e6e`, receipt `19f01ff6b7b96034bbb6c85ecd2269101205974bedc2158418eae62daa7f6984`, audit `d26f4f166cb9ae502985ecd0623c73530881f40df18f37a335110ba067f50d21`. Redução 0,25× das 30 resistências N2/N3 preservando os demais elementos. Mínimo do platô selecionado 1.16858179 → 1.22153817 V, 16/32 endereços continuam abaixo do limite de 1,44 V (2/3 módulo 4), zero overlap em ambos. Comparação por endereço `build/phase6_decoder_clock_gate_physical_20261202/32x8/ss_n23_resistance_diagnostic_20261203/comparison_20261203.json`, SHA `523f427e2e04e9a5323f068749fd1660e2779684e9f08a3c7a53bf6905085bc7`. A resistência contribui, mas a redução isolada não resolve a falha.
- Próxima ação: instrumentar a PEX original SS (sem alteração elétrica), observar os terminais de lane, grupo, clock e NAND final no novo decoder e identificar a origem do atraso. Selecionar ECO físico após evidência; repetir native/stream DRC/LVS/PEX e TT/SS/FF, então dimensões 8/16, captura pública, P5, Liberty e aceites. Manter critérios e execução serial EDA. Nenhum commit/push.

- Atualização 01h50: probe SS da PEX original preparado e verificado, 32 caminhos e 396 vetores únicos. Ferramenta `tools/phase6_decoder_internal_probe.py` adaptada para NAND final com dois pMOS PCLK e inversores de lane/grupo com quatro pares, preservando a topologia legada. Manifesto `build/phase6_decoder_clock_gate_physical_20261202/32x8/ss_internal_probe_20261203/manifest.json` SHA `eef8464b882c5776b58d2268728cee9fee6ef31f71872fa64a03e8b3075fd112`, runner SHA `8df7ab733401579a96432e66fdfd71dfb352bf0d1ac73157f67947997690630d`; RC idêntica à original, bancada apenas com observações adicionais, hashes dos inputs e vínculo ao parent conferidos. Sessão 58990 em execução (PID Python 85189 detentor do lock, ngspice 85197 observado), OMP_NUM_THREADS=1. Aguardar recibo e reauditar antes de decidir ECO.

## Checkpoint histórico — 03/12/2026, 01h16 (Manaus)

Fase 3 / Marco 3 abertos. `NOT_CHARACTERIZED`, `signoff_achieved=false`. Mantidos os gates e a sequência de fechamento do checkpoint 01h10, com os seguintes avanços.

- Timing RC físico 32×8, fila `build/phase6_decoder_clock_gate_physical_20261202/32x8/rc_timing_20261203`: SS exit 1 (01h12), TT exit 0 (01h15). Recibos e hashes de ambos conferidos; SS audit SHA `36b312e948b1963240707f04296be04ab346486fee25253d894d06c0bab3710c`, TT SHA `1462d9a0327dd4e71ff12a02d8002fc6efbc83e5b79bda8be5c62ab708ca89f5`. SS ngspice concluiu normalmente, falha de critério de plateau de avaliação em 16/32 endereços (2 e 3 módulo 4). Diagnóstico completo por endereço `build/phase6_decoder_clock_gate_physical_20261202/32x8/rc_timing_20261203/SS_diagnostic_20261203.json` SHA `b07c93dcdfad84c53fe1873172177cb67b0a3d041665b788835102d9d4ce9626`: subida 1,261105–1,437553 ns, descida máxima 0,359519 ns, zero descidas tardias; tensão selecionada mínima a 7 ns da janela 1,799972 V, mas mínimos durante o plateau exigido chegam a 1,169 V (<1,44 V). TT PASS_EXPLORATORY, 32/32 endereços, subida 0,984401–1,121045 ns, descida 0,255302–0,282566 ns. FF em execução às 01h16, sessão 48913, Python PID 78856 sob lock, ngspice PID 78864.
- Hipótese SS: atraso localizado nas lanes 2/3, associado aos nós N2/N3 do leaf. Resistências máximas das componentes N0/N1/N2/N3: 18,94/21,29/23,92/26,27 kΩ. Mapeamento RC para C-only conferido; preparado diagnóstico exclusivamente de sensibilidade com fator 0,25 nas 30 resistências das redes `row_decoder_0.N2`/`row_decoder_0.N3` (15 por rede), mantendo todos os MOS, capacitores e demais resistores, mesma bancada e critérios, PEX original preservada. Diretório `build/phase6_decoder_clock_gate_physical_20261202/32x8/ss_n23_resistance_diagnostic_20261203`, manifesto SHA `0dc5c9ddc6d5b698dd4bf5ba5506a3a50610b8b44ff959cec23cde6fae227e6e`. Sessão 93611, PID 79398 aguardando lock enquanto FF executa. O runner existente `tools/phase6_decoder_drive_sensitivity.py run` valida modelo e inputs e grava audit/receipt. Este ensaio é diagnóstico, sem geometria correspondente e sem valor de qualificação. Se melhorar o plateau, elaborar ECO de roteamento/taps com nova DRC/LVS/PEX e repetir TT/SS/FF; caso contrário investigar os nós de lane e caminho de pull-down/pull-up por probes e sensibilidade. Nenhuma redução de critério autorizada.
- Próximos passos: fechar FF, auditar o diagnóstico e selecionar correção física sustentada, revalidar decoder 32×8 e depois 8/16, retomar piloto segmentado de captura, função RC pública, P5 e Liberty. Sem duplicidade EDA; sem alterações nos artefatos validados ou commits/push.

## Checkpoint histórico — 03/12/2026, 01h10 (Manaus)

Fase 3 / Marco 3 em aberto. `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`. P0 fechado; P1 reprodução local concluída e distribuição externa pendente; P2/P4 técnico v6 fechado; P3 aceite coletivo pendente; P5/P6/D1 abertos. Preservar artefatos anteriores e alterações locais; nenhuma alteração de branch, commit ou push.

### Evidências verificadas

- P5 ADDR0: fila `build/phase3/p5_addr_queue_20261202.json` COMPLETE, SHA `110c3fd132b4fd44399c3d64ed1b9b652d39d839eb77ea26eb5da87e4c3b5850`. Reauditoria integral 42/42 exit 0, hashes de preflight, tentativa, onda, log, audit e exit, runner, simulador e fechamento de modelos; critérios elétricos recalculados diretamente das ondas e idênticos aos recibos originais. 24 PASS / 18 FAIL (8/6 por TT, SS, FF). Recibo `build/phase3/p5_addr_queue_reaudit_20261203.json` SHA `9f308bd60f6044b42d8102e8e7c945ecf6d1c6d8c3dd442b1bb11d8e255ec7e9`. Em cada corner, setup -1000 ps FAIL, -250/0/100/250/1000/3000 ps PASS; hold -1000/-250/0/100/250 ps FAIL, 1000/3000 ps PASS. Fronteiras provisórias setup entre -1000 e -250 ps, hold entre +250 e +1000 ps; falta refinar, cobrir demais pinos, transições, slew/carga/PVT e validar o contrato de caracterização.
- Decoder ECO 32×8 isolado: native e stream DRC 0, LVS UNIQUE_MATCH_W_L_TERMINALS, 511 MOS, 40 portas. 11 hashes native e 7 stream conferidos, recibos SHA `0c7bbfbc170eb1f990eee1530adae86d647216ad2b5999545c916672c6e3c630` e `6a31a4b37868d8ed5e1d7be427caae4ea212558ae5160793369d83c4620851bd`. GDS SHA `dd3e228273c4dc7de68e85868fbf126b2fe50a4518a6d7bda7ed89606e2a1de5`. PEX com Magic 8.3.703 portcache, sessão 98583 exit 0, `PASS_DECODER_RC_STRUCTURE`, 511 MOS, 3619 R, 3161 C, 40 portas, 1312 pares de capacitância, 1 divergência bruta corrigida pelo procedimento de precisão/restauração, zero divergências finais. 510/416 terminais MOS alcançáveis VDD/VSS, sem curto resistivo entre rails. Manifesto `build/phase6_decoder_clock_gate_physical_20261202/32x8/pex/manifest.json` SHA `e5b358cfc5c647bafe400de418c13fc587cddd286907fafaba98ea47bba404a5`, 12 hashes conferidos e recibo wrapper `build/phase6_decoder_clock_gate_physical_20261202/32x8/pex_execution_20261203/sha256sums.txt` validado. Netlist RC SHA `9c1342831692c00f04eb50253f4abc68976caacca265b46d23dd99572dbd6f79`.
- Campanha elétrica isolada iniciada: `build/phase6_decoder_clock_gate_physical_20261202/32x8/rc_timing_20261203`, sessão 48913, SS primeiro (Python PID 77658 detém lock EDA, ngspice PID 77666 observados às 01h10), TT e FF sequenciais. Contrato de 40 portas e modelo de cada corner conferidos; 10 fF por saída, todos os 32 endereços, avaliar one-hot e subida/descida. O wrapper registra exit, hashes e logs por corner. Nenhuma conclusão elétrica antes do audit. Revalidar processos, lock e recibos ao retomar. Comando por corner: `./tools/sram-eda env OMP_NUM_THREADS=1 python3 tools/phase6_decoder_rc_timing.py build/phase6_decoder_clock_gate_physical_20261202/32x8/pex <SS|TT|FF> build/phase6_decoder_clock_gate_physical_20261202/32x8/rc_timing_20261203/<corner>`.
- Piloto de captura/driver anterior: sessão histórica 10453 exit 1 por timeout de 1800 s em TT; manifesto RUNNING obsoleto, onda/medições completas ausentes. Recibo de reauditoria `build/phase6_capture_cells_pilot_20261202/failure_reaudit_20261203.json` SHA `7f87b0168b2d7731a54a2364b1d8aac2d1426b8d583ec008cbb9257329c4184f`; preservar dados, dividir circuitos e reduzir custo do piloto, validar cruzamentos antes de usar no ECO. O fluxo de candidato físico foi preparado, ainda sem evidência EDA de candidato de captura.

### Ordem de execução e critérios restantes

1. Auditar a fila RC SS/TT/FF do decoder 32×8, exits, hashes, exclusividade e margens. Se falhar, diagnosticar RC e corrigir o ECO em diretório novo. Se passar, gerar/verificar ECOs 8×8 e 16×8 (native/stream/PEX/timing) e integrar apenas candidatos eletricamente sustentados.
2. Resolver driver/sense e captura pública: refazer piloto reduzido, escolher candidato real, gerar layout e verificar DRC/LVS/PEX, comparar contra baseline público e regressão funcional em todas as linhas e corners. PEX baseline 8/16/32 já validada estruturalmente; função RC pública TT 8/32 apresentou falha. Preservar PEX baseline e pacotes anteriores.
3. P5: refinar fronteiras ADDR0, demais entradas e polaridades, tEN nominal SS, setup/hold, timing por slew/carga/PVT, período mínimo/Fmax, potência estática/dinâmica e energia, domínio e aceite SNM. 50 MHz é ponto testado, Fmax permanece pendente. Fixar matriz e critérios do contrato antes da caracterização final.
4. Liberty: 4×8 v2 nominal experimental validada por parser/OpenSTA em TT/SS/FF; 0/4 bibliotecas qualificadas. Gerar tabelas a partir de medições aceitas, checar completude, unidades, arcos e coerência SPICE/STA por dimensão/corner.
5. Fechar Marco 3 com matriz de aceitação, regressões, hashes, reprodução e aceite coletivo. Revisar custo e cronograma da proposta com resultados medidos. Marco 4 depende do fechamento comprovado; manter os estados de qualificação até todos os gates obrigatórios.

Ambiente verificado antes da extração: 13 GiB RAM, 8,1 GiB disponível, swap 4 GiB sem uso, lock livre. Uma execução EDA pesada por vez. A campanha atual é seriada; evitar jobs duplicados.

## Checkpoint histórico — 02/12/2026, 18h45 (Manaus)

Fase 3 e Marco 3 abertos. `NOT_CHARACTERIZED`, `signoff_achieved=false`. Mantidos os critérios e pendências do checkpoint anterior.

- ADDR0 FF setup +3000 ps: exit 0, PASS elétrico provisório, palavras anterior 0xAA e alvo 0x55 estáveis, exclusividade, host quiet e controles válidos. Offset medido 2999.999675 ps. Audit `67174da9470ef11bd82e0822d52a88dbc51ab9b568fdfcc978bcea0276f56db2`, tentativa `d09edb5ca45dba3826487f210000c8cf079cad177f421615764dc5f1454561fd`, hashes de preflight, onda e log conferidos. Fila snapshot {'AUDITED': 22, 'WAITING_FOR_EDA': 1, 'PENDING': 19}, ativo [('SS', 'hold', 0.0)], SHA `f8d43bc2b46127fcd4b434588a012dcf8c9e19a7ac690130ac9d39a2e0ad42ec`; 22/42 auditados no mínimo. Continua PID 10541 sob lock.
- ECO físico isolado decoder 32×8, sessão 36666 exit 0: `PASS_NATIVE_DECODER`, DRC full 0, LVS `UNIQUE_MATCH_W_L_TERMINALS`, 511 MOS expandidos, 40 portas e 479 instâncias físicas. Gerador `tools/phase6_decoder_clock_gate_physical.py` SHA `1e855577ec9c94c7cf8cb9a97c4530f2c32a9139ce87cf763298fcb9a0e8f06d`, verificador stream `tools/phase6_decoder_clock_gate_stream.py` SHA `522ef3d5cea0c216b1a3bd8e307450cee66048c5751aac24177b79be61080c30`. Recibo `build/phase6_decoder_clock_gate_physical_20261202/32x8/native/results.json` SHA `0c7bbfbc170eb1f990eee1530adae86d647216ad2b5999545c916672c6e3c630`; todos os 11 hashes dos artefatos conferidos. GDS `dd3e228273c4dc7de68e85868fbf126b2fe50a4518a6d7bda7ed89606e2a1de5`. Topologia offline 8/16/32: 163/277/511 MOS, quatro dispositivos clock por linha e três pares adicionais por inversor de lane/grupo. Stream independente sessão 6031 aguardando lock EDA. Ainda necessários stream DRC/LVS, PEX e timing RC TT/SS/FF, depois integração e ensaio público. Candidatos 8/16 ainda sem layout gerado.
- Próximos passos: auditar stream, extrair RC do novo GDS, validar todos endereços TT/SS/FF; implementar ECO físico de driver/sense e validar macro pública; continuar ADDR0, demais pinos, tEN nominal SS, timing, Fmax, potência/energia, domínio SNM, Liberty final e aceites. Manter uma execução pesada por vez.

## Checkpoint histórico — 02/12/2026, 18h33 (Manaus)

Fase 3 em andamento, Marco 3 aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Branch `integration/phase3-danilo-ss`, HEAD `a5b8b175fe8836d7f7621be10fc1407c23816989`. P0 fechado; P1 reprodução local concluída, distribuição externa pendente; P2/P4 técnico v6 fechado; P3 seleção v6 com aceite coletivo pendente. P5/P6/D1 abertos.

- Recuperação após reinício: ambiente EDA verificado, container reiniciado; host 16 CPUs, 13 GiB RAM e 4 GiB swap. Fila de controles anterior concluída; followup original com estado histórico obsoleto, recuperação PEX16 concluída, exit 0, `PASS_PUBLIC_RC_STRUCTURE`, 8599 pares sem divergência, manifesto `b7976bb6e73b1e0c9d0fca092a6a9d1bf040f3eebc7d9eddc957d866456c15a6`. Sem duplicar jobs históricos.
- ADDR0: 42 preflights e fechamento de modelos conferidos, 21 casos auditados antes da retomada. Snapshot reauditoria `build/phase3/p5_addr_queue_reaudit_20261202.json`, SHA `7a5b2a784d9a7457293748ae5387e00f2083265ceb190cd9a381b958096f39e8`. FF setup +3000 ps interrompido antes de exitcode/onda; tentativa e log preservados e verificados em `build/phase3/p5_addr_recovery_20261202_1824`, recibo `5b1617a2eb8f040a407c3b5a41909ea38e71a7935844cf52ef0e6a37fc58fcb7`. A fila selada foi retomada, PID 10541 com ambos locks, um ngspice PID 10594 observado. Snapshot atual {'AUDITED': 21, 'WAITING_FOR_EDA': 1, 'PENDING': 20}, ativo [('FF', 'setup', 3000.0)], SHA `0229c701f28d6529f7477c9ace89f3a98d122e65fdb31ba5fd87aa390a72bbf3`. TT setup -1000 FAIL, -250/0/100/250/1000/3000 PASS; hold -1000/-250/0/100/250 FAIL, +1000/+3000 PASS. Brackets provisórios TT setup [-1000,-250] ps e hold [+250,+1000] ps; SS/FF intermediários e demais pinos pendentes.
- Liberty experimental 4×8: OpenSTA 2.7.0 inicialmente rejeitou ausência dos oito thresholds; gerador corrigido para referência 50% e slew 20/80%, coerentes com observador. Novo piloto `build/phase3/p5_read_liberty_pilot_20261202_v2`, manifesto `c4f64ac08088150ad36c904bc50d7f1797b96a180981cc2bdb46d56294996b4d`. OpenSTA TT/SS/FF exit 0, uma célula e 16 pinos por canto, sem warnings/errors no log; 48 polaridades, 96 tabelas conferidas independentemente contra CSV e relatório de origem, sem lacunas no escopo nominal. Recibo `build/phase3/p5_read_liberty_sta_20261202_v2/receipt.json`, SHA `887391d0319fa9e62384e2ebe676d7e6c05016b265ed40f33101a62ae681e733`, status `PASS_EXPERIMENTAL_PARSER_AND_TABLES`. Teste do gerador 2/2 PASS. Somente CLK fall→DATA, 30 ps slew medido e 10 fF, médias exploratórias. Liberty qualificada 0/4; setup/hold, enable, potência, domínio slew/load/PVT e macros maiores pendentes.
- Captura 8×8 TT linha 7: análise interna adicional `build/phase6_public_capture_sensitivity_20261202/8x8/TT_write4_sense200k5f/comparison_20261202.json`, SHA `b5dbc0c441d9868c8907bb92edd24e5581561fd5e5755f24f003607c2198e64e`, 8/8 bits OBSERVED_CORRECT, 0xA4. Replay instrumentado com 5319 amostras vs 5323 no original, sem identidade de timebase/valores; manter escopo diagnóstico. Reforço driver e atraso sense precisam ECO roteado, DRC/LVS/PEX e validação funcional.
- Decoder 32×8 SS: reauditoria independente verificou manifesto, recibo exit 0, log, onda, 18 modelos, 32 endereços e ausência de overlap, platôs e deadlines. 0/32 quedas tardias contra 29/32 no diagnóstico release2 anterior; PCLK→ROW subida 0.982692–1.096432 ns, descida 0.269366–0.280921 ns. `build/phase6_decoder_clock_gate_sensitivity_20261202/32x8/SS_upstream4_clock4/independent_reaudit_20261202.json`, SHA `e66bba6f51299c452a899d11f05a8738064d38a747b7a5866a10ad0c21507583`. `DIAGNOSTIC_ONLY` / `PASS_EXPLORATORY`, ECO físico ainda pendente.

Próximos passos: 1) continuar fila ADDR0 sem duplicação, auditar tentativas e refinar limites; 2) implementar candidatos físicos isolados do decoder e driver/sense, DRC/LVS/PEX e validação funcional pública todos os endereços/cantos; 3) concluir tEN nominal SS, restrições de todos os pinos, timing, Fmax (50 MHz é ponto ensaiado), energia/potência, domínio e aceite SNM; 4) Liberty final com arcos e condições medidos, reprodução independente e aceites P1/P3/P8/Marco 3. Respeitar `build/phase3/.eco_simulator.lock` e uma execução pesada por vez. Resultados anteriores permanecem como checkpoints históricos.

## Checkpoint histórico — 02/12/2026, 14h33 (Manaus)

### Checkpoint de evidências — 02/12/2026, 14h33 (Manaus)

Checkout `integration/phase3-danilo-ss`, HEAD `18ca1e25014ebd35b8df5e9e7f752dca27baddbe`. Estado oficial: Fase 3 em andamento, Marco 3 aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`. P0 fechado; P1 reprodução local concluída e distribuição externa pendente; P2/P4 fechamento técnico v6; P3 seleção técnica v6 com aceite coletivo pendente. P5/P6/D1 abertos.

#### Resultados revalidados após 11h45

- Captura pública 8×8 TT linha 7: `PASS_PUBLIC_RC_SENSITIVITY_DIAGNOSTIC`, ngspice exit 0, 634.986 s, 4/4 ciclos, 8/8 bits, zero overlap, palavra 0xA4. Baseline 3/4 ciclos e 4/8 bits. Driver n44 reforçado 4× (+24 MOS) e atraso diagnóstico do sense por 200 kΩ/5 fF. Entradas, recibo, onda, log, quatro checkpoints públicos e cinco arquivos de onda interna revalidados por hash; quatro prefixos aprovados. Pasta `build/phase6_public_capture_sensitivity_20261202/8x8/TT_write4_sense200k5f`; manifesto `b4cec750bc46516a7dea5f09707872390767e9de94a0612435262e589fc46d76`, recibo `fefcc22d2f81fdf4023da9143829f4fc6c354488808c76cb6c612b1fdf74bcad`, audit `d32521670ab00ff72377e9b29b8a8a066e3e9496465cfc7b49ad08568a6c226e`, audit interno `3795b2b0155766542d47c363ea774d49fc4373602d541eca18ddfc4c78337dd1`. A intervenção ainda exige implementação física e equivalência.
- Decoder 32×8 SS: `PASS_EXPLORATORY` em `DIAGNOSTIC_ONLY`, ngspice exit 0, recibo registra 18 modelos verificados, 32 endereços e 12786 amostras. V selecionada mínima 1.799982766 V, V não selecionada máxima 9.713 µV; platôs 2944/2944 amostras, selecionada mínima 1.79719598 V, incorreta máxima 0.000248865 V. PCLK→ROW subida 0.982692–1.096432 ns, descida 0.269366–0.280921 ns. Topologia upstream 4× (+72 MOS) e NAND final qualificada por PCLK (+128 MOS), conexões novas ainda sem RC roteado. Pasta `build/phase6_decoder_clock_gate_sensitivity_20261202/32x8/SS_upstream4_clock4`; manifesto `f978097299dab0015a1d74a5ff501d9a596bc0258ec3e8267e1b345b933349ee`, recibo `1377c045ea275a3e6ca75b4c42a1cb16e5269a5f44a2266d876d3a3a1b8142be`, audit `eb3d070146724c99547bd26cead57eec7025ad0ea4f106de36beed949a080ada`. Reauditoria independente dos crossings/deadlines e comparação quantitativa ainda pendentes.
- P5 controles SS: WEb/CSb extensão concluída, fila 2/2 AUDITED. OEb estendido anterior também revalidado. Todos exit 0, entradas/recibos/ondas/logs conferidos; cobertura 16/16 por arco e controle. Valores conservadores em janela estendida, provisórios; tEN nominal SS permanece sem testemunho.

| Controle | tDIS máx. (ps) | tEN máx. (ps) | Auditoria SHA256 |
|---|---:|---:|---|
| OEb | 896.173 | 2963.943 | `d5b3e9f58f86f582b63021f7d4da98f7c2e583b8581212313e3c064dfe9ad991` |
| WEb | 1074.202 | 2935.001 | `0d40ae60ada0b89708a489fabba578d6d7b59a9f1fc06032be5b91a67a1316e4` |
| CSb | 893.282 | 2934.013 | `9e4b5c4fa1132894d7b1c7ee0105da2ff31f0c9024b95bef96efaff7a6a2bd04` |

- Fila ADDR0 `build/phase3/p5_addr_queue_20261202.json`: 12/42 auditados (28.6%), 29 pendentes, 1 em `WAITING_FOR_EDA` (TT hold +1000 ps). SHA256 do snapshot lido `f95ed986f58dbbbf240933fcdce2f4c3f056ba4a56cdf57b0c311ce0a9a92282`. Os casos AUDITED tiveram exit 0, hashes de entradas, preflight, attempt, audit, onda e log conferidos. Lock EDA observado: `214123 python3         WRITE /work/build/phase3/.eco_simulator.lock`. Processos EDA observados (PID, PPID, elapsed, CPU%, RSS KiB, estado, comando): `247293  214123       12:12 96.6 1642224 R  ngspice`. O estado da fila pode avançar após este checkpoint; conferir processo e lock antes de qualquer retomada.

| Offset (ps) | Setup TT | Hold TT |
|---:|---|---|
| -1000 | FAIL | FAIL |
| -250 | PASS | FAIL |
| +0 | PASS | FAIL |
| +100 | PASS | FAIL |
| +250 | PASS | FAIL |
| +1000 | Pendente | Pendente |
| +3000 | PASS | PASS |

Brackets provisórios TT: setup entre −1000 ps (FAIL) e −250 ps (PASS); hold entre +250 ps (FAIL) e +3000 ps (PASS), a refinar com +1000 ps. Confirmar monotonicidade e demais pinos/corners antes de exportar constraints. Hashes dos audits ADDR0 conferidos: TT/hold/+0: `6df67973dd93546848daad0ea8d954e2f5635e8df055a9c6150acce407db1c3c`, TT/setup/+0: `824c27de973f6db71e348d228365d9dd61ea16353c926dc59205b4edaaab0d1b`, TT/hold/+100: `765dd3ffc358b332593b5bd0d23c2ffd85f7f108d8b7a764c14e7e7154dd0b96`, TT/setup/+100: `36e51bb00a475f1463c78914c61977822207c177e016c4e80b78d4064ffa3598`, TT/hold/-250: `008a8a02b3c801d65f5ce85b14abdd010907a7c766176fa47fad2634cf54ed15`, TT/hold/+250: `425b67430eff40ebad013dbebacb70568ddf24e8081bad43056af52624147f50`, TT/setup/-250: `fe2a47736ff67bf14052ccb237a68901d56462b971079e05956e056812635513`, TT/setup/+250: `7bb38afa53fca8b62cb0f30cde5d93628e4917359fcc20f11876ebf9de49e4a0`, TT/hold/-1000: `99a74abfb8c801394fd2a367e888653eeca4995f4fe9da9127222d801624e98a`, TT/setup/-1000: `9c8547a9dc686cc2e95942baec35e80239a93a54d39370bfd1495b565eea0a4f`, TT/hold/+3000: `4c163d433e3bdcec39194851ad38b08c6ab60babdfb6e070ab3e6bd947a2b0ff`, TT/setup/+3000: `24a71b1ac53749ae911f3e484ccffab8c9dd50cbd7c65bf5419b4aba312c98f0`.

Revalidação documental: 229 comparações SHA256 de artefatos e vínculos locais sem divergências. A checagem usa os recibos de modelos existentes; não executa novamente os simuladores nem substitui a auditoria elétrica independente.

#### Ordem operacional vigente

1. Manter a fila ADDR0 serial em andamento, sem duplicar jobs; auditar cada novo resultado, refinar brackets em TT/SS/FF e ampliar a matriz de constraints conforme o contrato.
2. Comparar a captura modificada com o baseline por `phase6_public_internal_analysis.py` e reauditar os 32 crossings, platôs e deadlines do decoder PCLK. Preparar ECOs físicos isolados enquanto a fila executa: driver de escrita dimensionado, temporização de sense fisicamente realizável e NAND final qualificada por PCLK, avaliando carga e roteamento.
3. Validar variantes com DRC/LVS/PEX e identidade de vistas, timing isolado TT/SS/FF e função pública de todas as linhas e operações das macros 8/16/32×8. Preservar baseline v6 e PEX estrutural aprovadas. Os diagnósticos atuais não qualificam as macros.
4. Concluir tEN nominal dos três controles SS e lacunas CSb integrado; exportar medições estendidas em condição separada. Completar setup/hold, timing, frequência, energia/potência, domínio e homologação SNM. Os 972 casos SNM reauditaram a célula central; aprovação P8 permanece pendente.
5. Validar piloto Liberty 4×8 no OpenSTA, depois gerar bibliotecas finais somente de dados completos, funcionalmente aprovados e com identidade física coerente. Liberty qualificada 0/4; 50 MHz é ponto ensaiado, Fmax pendente.
6. Consolidar requisitos e evidências do Marco 3, reprodução independente, distribuição P1 e aceites coletivos P3/P8. Preparar Marco 4 (14/12) e manual/relatório/demo (19/12), sem promover signoff antes dos critérios obrigatórios.

Preservar todos os resultados e alterações locais. Usar uma simulação pesada por vez com `build/phase3/.eco_simulator.lock`. Não repetir execuções validadas.

## Roteiro histórico — 02/12/2026, 11h45 (Manaus)

### Checkpoint de evidências — 02/12/2026, 11h45 (Manaus)

- SNM 8×8/32×8: reauditoria offline integral concluída, sessão 13863 exit 0, `tools/phase6_array_snm_audit.py` SHA256 `9087063a50ce65fb7eef92da3544f9d62ed5fee3b9e5af4ff8bed4ef4a3b75b1`, relatório `build/phase6_array_snm_audit_20261202/report.json` SHA256 `b8ecfc70d3562cc87e4fc1c23f3a47b7aeb25e74ba49d7d18d44c628efcd7dbf`. `PASS_OFFLINE_SNM_REAUDIT`: 972 recibos (12 nominais e 960 mismatch), todos BISTABLE, ngspice exit 0, seeds 20001–20240 por modo/dimensão e 1001/1002/1003 para TT/SS/FF, 2.916 hashes de arquivos no total (três por caso), VTCs com 1.801 amostras, decks regenerados, extração das seis MOS da célula central e cadeia nativa/stream, modelos e ferramentas conferidos; estatísticas reproduzidas exatamente, zero inválidos. TT/SS/FF nominais em ambas: Hold 690,561/708,021/670,959 mV, Read 414,349/432,427/389,089 mV. Mismatch 8×8 Hold/Read médias 682,294/403,263 mV, desvios 8,598/11,369, mínimos 655,367/364,359; 32×8 médias 682,062/402,489, desvios 8,726/11,356, mínimos 649,719/372,709. 240 por modo/dimensão, 1,8 V/27 °C, tt_mm local, processo global desativado. Evidência de célula central extraída de array com clamps ideais; não inclui RC distribuído, periferia, estabilidade macro ou yield. Homologação do método P8 pendente. `NOT_CHARACTERIZED`; `signoff_achieved=false`.

- P5 extensões WEb/CSb SS preparadas em diretórios novos `build/phase3/p5_control_long_probe_20261202/{WEb,CSb}/SS` (sessão 96529, exit 0; revalidação no contêiner exit 0). Recibos originais v2 ngspice exit 0, hashes de preflight/onda/log e bench de origem conferidos, tDIS 16/16 por controle (máx. 1074,202/893,282 ps), tEN 0/16 por controle. Extensão de CLK baixo 5 ns, probe fraco +3 ns, stop 174,95 ns, 319 hashes de modelos conferidos por deck. Preflight WEb `f1e232631b307e4f758fc8231e2d52a376a28ef068393ddeed367418f3d3969c`, bench `5599b65083d1d63a28acb11540caac0e9d62e487cf36ecdc298fad8ab3c83621`; preflight CSb `9b2ab94b02d5e0f4cb5a65ce8fb21090c2eb99b17e38a89333dac30d9c22b386`, bench `94b6dc4183bad3f009df41269d11301fa7fa07c40417f263835b7da7e96a3c00`. Fila serial exclusiva sessão 11822, status `build/phase3/p5_control_long_probe_20261202/status.json`, WEb aguardando lock e CSb pendente, reutiliza runner original e valida recibos/exit/hashes; timeout 14400 s por deck, pausa 15 s entre casos. Às 11h42, ADDR0 TT setup 0 ainda em execução (ngspice PID 219386, holder 214123), dois waiters bloqueantes 219756 e 221461; fila de controles tenta lock não bloqueante a cada 15 s sem iniciar ngspice concorrente. ADDR0 5 auditados, 36 pendentes e 1 ativo. Extensões provisórias, auditar tEN/tDIS sem substituir condições nominais. `NOT_CHARACTERIZED`; `signoff_achieved=false`.

- Decoder 32×8 SS upstream 4× + release 2× concluído (sessão 38711, runner exit 1, ngspice exit 0, 18 hashes de modelo). Reauditoria de todos os 32 endereços e 12.950 amostras até 257 ns (exit 0): zero sobreposições, zero platôs inválidos, zero subidas ausentes, 29/32 descidas fora do deadline, todas observadas na janela estendida, máximo atraso excedente 0,146629 ns. Linha 0 sobe em 5,095372 ns e cruza na descida em 8,858750 ns. Comparativo upstream 4× isolado: 30/32 descidas fora, máximo 0,180273 ns, uma não observada. Reforço final melhora parcialmente o release, sem satisfazer o critério de 0,8 ns após o ciclo. Recibo `cb11cb4bd51e5b2de13ae51144e47ae4070c0a7ef24243fa543b1e86de44cf76`, audit `162b48cd7de2503e0a24c851ce045a1fdf3bef1c5ee5bb45ec8236877e3502e6`, `build/phase6_decoder_release_sensitivity_20261202/32x8/SS_upstream4_release2/comparison.json` SHA256 `e077d69e0bee76b1fcdec879d19e3382b8eb2f2d6761215a6aee6bba0c6729b7`. Manifesto e entradas/recibo/onda/log, hashes de gerador, runner e cadeia física anterior conferidos. DIAGNOSTIC_ONLY; investigar repartição de fanout/qualificação de release via PCLK na topologia física.
- P5 ADDR0 TT hold 0 ps concluído às 11h26, ngspice exit 0, audit FAIL. Palavra anterior AA estável, WL exclusiva, host quiet, controles válidos; alvo 55 instável, sem WL selecionada, host quiet e controles válidos. CLK50 150,025000407911 ns, ADDR50 150,025000407815 ns. Audit `build/phase3/p5_addr_constraint_20261129/TT/hold/0/audit.json` SHA256 `6df67973dd93546848daad0ea8d954e2f5635e8df055a9c6150acce407db1c3c`, attempt `ef92d65a3b2981dcd4031e2ec0a440d6d7f23eb4013fa5e7367566a05985d0dc`, onda `4a8cd37ff6578e2004136896ba4ea85b3580b2213750f7fb8121123000129cf7`, log `789f4baa867804fa9ea0f8104ea15e4ea2d20e7ef7e94406dc54756683cf2e23`. Fila ADDR0 sessão 66475: cinco auditados, 36 pendentes, TT setup 0 ps em execução (PID ngspice 219386, holder 214123 às 11h32).
- Sensibilidade captura 8×8 TT linha 7 preparada (sessão 95607 exit 0). `tools/phase6_public_capture_sensitivity.py` SHA256 `2b6ab61fb1ab558cd53fb4eb800a381689b3522226b0a7395084fffe182bb8ae`; `build/phase6_public_capture_sensitivity_20261202/8x8/TT_write4_sense200k5f/manifest.json` SHA256 `b4cec750bc46516a7dea5f09707872390767e9de94a0612435262e589fc46d76`, sensitivity.json `328650e9feaba7c8c8be43669c2379849bd9caf1a4aff36dcdb0424ddb19a043`. Driver nor3b_1 n44: 24 MOS em paralelo (4×); dois gates do and2_4 SCLK n100 recebem RC separados 200 kΩ/5 fF (1 ns nominal), n179 de precharge original preservado. Passivos preexistentes, plano, estímulos e probes preservados. Perturbação combinada exclusivamente diagnóstica. Runner `tools/phase6_public_fixture.py` SHA256 `4eae474050c324c160aa9bef40543dac3acfc5fff383c4c21e1db03f80369771` valida identidade e bloqueia redução combinada, status explícito de sensibilidade, auditoria interna inclusive em falha. Teste de regressão de provenance adicionado; 11 testes focalizados passaram (sessão 55464 exit 0), py_compile e git diff --check OK. Sessão 59881 PID 219756 aguardava lock às 11h32. Auditar via internal_analysis com baseline original; replay modificado intencionalmente.
- Checkout HEAD `18ca1e25014ebd35b8df5e9e7f752dca27baddbe`; RAM 13 GiB, disponível 6,3 GiB, swap usado 103 MiB/4 GiB às 11h32. Uma simulação pesada e um waiter no lock compartilhado; artefatos anteriores preservados.
- Decoder 32×8 SS: preparado experimento alternativo de qualificação direta por PCLK no NAND final, mantendo reforço upstream 4× (72 MOS). Os 32 NAND de duas entradas passam a três entradas com um ramo pull-up e um ramo pull-down em série, cada qual com dois MOS de 2 µm em paralelo (128 MOS adicionais). Cada ramo usa o tap de PCLK do grupo correspondente; 32 conexões de fonte do stack inferior alteradas e passivos anteriores preservados, com comparação exata dos cards. Novas conexões sem RC roteado, DIAGNOSTIC_ONLY. Gerador `tools/phase6_decoder_clock_gate_sensitivity.py` SHA256 `d01a2055b790f70bd7456656f475dcc8ac66a246935a11f204914cd0a7602cec`, sessão 91181 exit 0, py_compile OK; manifesto `build/phase6_decoder_clock_gate_sensitivity_20261202/32x8/SS_upstream4_clock4/manifest.json` SHA256 `f978097299dab0015a1d74a5ff501d9a596bc0258ec3e8267e1b345b933349ee`, netlist `aa81980d8c3791842eb4b18b8455760777b11a95bde39007ac7e0d496d83d6f9`, bench `6b884e374b3fb1455ea6e1286fc421641e6a158a5468fd5add03f4f7c0807065`. Sessão 57092 PID 221461 aguardando lock, junto à captura 8×8 PID 219756. Às 11h36, holder único 214123 (ADDR0 TT setup 0, ngspice 219386). Critérios de platô, overlap, subida e descida originais mantidos. Auditar recibo e todos os endereços quando concluído, considerar custo de carga PCLK e validar layout/PEX se o diagnóstico justificar. `NOT_CHARACTERIZED`; `signoff_achieved=false`.

Próximos passos: auditar o diagnóstico de captura e a fila ADDR0 após recibos, testar ECO físico isolado para captura/sense e repartição/qualificação de release do decoder com PEX e critérios originais. Completar controles, setup/hold, timing, frequência, potência, SNM, Liberty e aceitação. Marco 3 aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Roteiro histórico — 02/12/2026, 11h23 (Manaus)

### Checkpoint de evidências — 02/12/2026, 11h23 (Manaus)

- Localização de captura por célula concluída, sessão 74288 exit 0 no ambiente EDA. `tools/phase6_public_capture_terminals.py` SHA256 `a9e194dcab420faa541970209505639735e3b06ece6ff37e54d9bf1a9056201e`, relatório `build/phase6_public_capture_probe_20261202/8x8/TT_row7/capture_terminals.json` SHA256 `7113fc5c3b1aa18afd2615b83af24ae76429866ab159c56ee077f356e3cd0dc8`. 160 terminais identificados por conectividade, modelo, dimensões, geometria DEF/LEF e correspondência RC/C-only; 32 têm posições equivalentes dentro da mesma célula, com contagem de cards e posições idêntica. Nenhuma posição única é alegada nesses casos. Validação integral dos hashes de PEX/stream/onda/recibos/checkpoints. Clock FF de escrita dos bits 4/6 em 30,3280/30,3277 ns; DATA no mux <0,7 mV, select 0,961 V, D dos FF respectivamente 1,471–1,475 V e 1,423–1,425 V; Q ainda alto. Bits 0/1/3 capturam D baixo com CLK ~30,619 ns. D dos FF de leitura 0/1 alto em 60,069/60,076 ns e durante guarda ±0,25 ns; estado armazenado 0. Confirma falha do mux de escrita e dados incorretos antes da captura de leitura, em conjunto com diferencial BL/BLB incorreto no SCLK do probe anterior. Interpolação em envelopes instantâneos inclui amostras nativas e extremos dentro da cobertura. `DIAGNOSTIC_ONLY`. Primeira tentativa de localização exit 1 por posições equivalentes; corrigida sem perda de exigência de identidade de célula. Execução Python host exit 1 por gdstk ausente, resolvida no contêiner EDA.
- Decoder: path budget dos probes anteriores: referências de avaliação lane/group 8SS 8/0, 16SS 14/2, 32TT/SS 32/0; release 8SS 0/8, 16SS 12/4, 32TT/SS 28/4. Em 32SS clock PCLK local mediano ~3,5 ps, grupo máx 0,987/1,003 ns, lane máx 1,214/0,824 ns (eval/release); row_n→DEC release mediano 0,131 ns; atraso tardio observado mediano 0,342 ns/máximo 0,406 ns. Preparado `tools/phase6_decoder_release_sensitivity.py` SHA256 `5517993b9d2f988893f9e8f7f4765f6992319118e8267a5cb298ca98f737f78d`, sessão 63897 exit 0, manifesto `build/phase6_decoder_release_sensitivity_20261202/32x8/SS_upstream4_release2/manifest.json` SHA256 `ebcbac9c117fe99227ecc9594fe81ae38b187d77b14ce00dbc4ce8d07cdc750a`. 72 clones upstream 4× e 96 clones de PFET NAND/NFET inverter de saída 2×; passivos fixos, cards originais verificados. Sessão 38711 PID 216130 em espera pelo lock, sem duplicação. Diagnóstico sem equivalência física.
- Checkout `integration/phase3-danilo-ss` HEAD `18ca1e25014ebd35b8df5e9e7f752dca27baddbe`, alterações locais preservadas. Às 11h21, 13 GiB RAM/6,1 GiB disponíveis, swap 103 MiB de 4 GiB. Fila ADDR0 PID 214123 mantém lock exclusivo, ngspice PID 214360 TT hold 0 ps ativo, quatro auditados e 37 pendentes. O experimento de release aguarda o mesmo lock.

Próximos passos: sensibilizar driver n44 e temporização SCLK com fonte diagnóstica explícita, testar correção física isolada e reauditar resultados. Auditar as filas atuais quando houver recibos; manter critérios anteriores. Marco 3 aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`.


### Checkpoint de evidências — 02/12/2026, 11h10 (Manaus)

- Probe de captura pública 8×8 TT linha 7 concluído, sessão 29772 exit 0, ngspice exit 0 (758,38 s), 5.323 amostras e quatro checkpoints. Analisador sessão 6073 exit 0, replay público exatamente idêntico à referência. Recibo `61848d4125e8dbd73d084f9811fbcbb5811c1134ad407292a6beeb8641fc7b42`, auditoria interna `61569ab6f53204e5a9ecc0949f77dd1204a9027f105be63804701f9b8370db02`, localização `472ea335a4cced5346fad12a18bd0ec68cabae72128ee45b359c1999cdff3012`, relatório `build/phase6_public_capture_probe_20261202/8x8/TT_row7/capture_analysis.json` SHA256 `05ce11e183086b646585c5c5a3b70301c23cb85c5bfc0925e2efc2654b4ed8b8`. Controle externo de escrita muda em 27 ns; CLK sobe em 30 ns. Envelope físico CLK bits 0–3 30,544707–30,620781 ns; bits 4–7 30,309210–30,328203 ns. Na guarda diagnóstica ±0,25 ns, seletor do mux de escrita n44 ainda em transição (0,889–1,062 V no grupo 4–7), entrada pública dos bits 4/6 abaixo de 1,5 mV, D do FF transita entre níveis e Q permanece 1 após escrita. Bits 0/1 armazenam 0 mas SCLK cruza 55,229524–55,298178 ns com diferencial BL–BLB positivo incorreto durante todo o envelope; leitura captura D alto por volta de 60,07 ns, Q final alto. Evidência de competição temporal no mux e sense; investigar redimensionamento/rota do driver n44 e fase de SCLK, com candidato físico isolado. Guarda e envelopes de redes compartilhadas são diagnósticos; não constituem setup/hold caracterizado.
- Sensibilidade R decoder 32×8 SS concluída, sessão 63990 runner exit 1, ngspice exit 0, 18 modelos verificados, 12.761 amostras, zero sobreposições, 32/32 platôs inválidos e 32/32 descidas fora do deadline, zero precharge inválido, zero subidas ausentes, última descida não observada até 257 ns, atraso tardio máximo observado 0,397575 ns. Escalar R de lane/group a 0,25 não resolve o problema; drive adicional mostrou maior efeito nos platôs. Recibo `186f3900f0648313e08425259d8cf51a95b41b665ba333b9e168309665f5d21f`, auditoria `cc4db8d55a35993e338f4108dade9b5023ca5b8bcbbe25bc3a3a94da0175662f`, comparação `build/phase6_decoder_resistance_sensitivity_20261202/32x8/SS_both_quarter/comparison.json` SHA256 `1ec8425743b50d0b00fda00d92cb40bf62525001c3274e126bfc7bdc8177d72d`. `DIAGNOSTIC_ONLY`.
- Fila P5 ADDR0 retomada. Novo `tools/phase3_p5_addr_queue.py` SHA256 `a8f53974f561aba3da91287c3294a6377a9f727274d39bbeae4f18ab77995716`, py_compile e plan-only exit 0. Validou 42 preflights, modelos, runner selado e quatro auditorias existentes (TT setup/hold −1000 FAIL, +3000 PASS), 38 restantes. Ordem: intermediários TT, extremos SS/FF, demais offsets. Sessão 66475, fila `build/phase3/p5_addr_queue_20261202.json` (estado observado SHA256 `c712d2230f272224ca2b784b1f114d8e3091f93b2e1620d9bc5753344e699652`), holder PID 214123, ngspice PID 214360 executa TT hold 0; 37 pendentes e quatro auditados. O campo WAITING_FOR_EDA permanece enquanto o runner está em execução; verificar attempt.json, processo e lock para distinguir espera de execução. Fila possui lock próprio, runner mantém lock EDA exclusivo, verifica hashes e não refaz tentativas existentes. Pausa entre casos permite outros jobs EDA adquirirem lock. Sem novos resultados elétricos promovidos.

Próximos passos: localizar terminais de FF/mux e sense, avaliar ECO físico de captura e sense, reforçar/reparticionar driver do decoder e reduzir atraso de release, revalidar DRC/LVS/PEX/função. Auditar fila P5, demais controles, timing/potência/SNM, Liberty/STA e aceites. Marco 3 aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Roteiro histórico — 02/12/2026, 11h01 (Manaus)

### Checkpoint de evidências — 02/12/2026, 11h01 (Manaus)

- Decoder 32×8 SS, drive paralelo 4× lane+group concluído (sessão 79597, runner exit 1; ngspice exit 0; 18 hashes de modelos verificados). Reauditoria de manifesto, entradas, recibo, log e onda: 12.777 amostras, ausência de sobreposição, zero platôs de avaliação/precharge inválidos, zero subidas ausentes, 30/32 descidas fora do deadline, máximo atraso tardio observado 0,180273 ns. Última linha sem crossing observado até o término de 257 ns. Resultado 2× tinha 32/32 descidas fora do deadline e atraso máximo observado 0,227378 ns; baseline 32/32 e 0,4059 ns. Portanto drive adicional melhora o comportamento, mas não fecha o critério. Recibo `95b470945fa29c043eb850dcd0550a63df37f81d8e485effd40d4299556479ae`, auditoria `6a0fa305d7ac6eed99b5534892bb5b0cba8671a23c967a4e9a3c8d16402fec91`, comparação `build/phase6_decoder_drive_sensitivity_20261202/32x8/SS_both_4x_verified/comparison.json` SHA256 `41de5dbf96c10247b704f810841ba35f13cfcb453bf6c493808c0bd953bbcead`. Evidência `DIAGNOSTIC_ONLY`, sem equivalência física.
- Novo diagnóstico de sensibilidade à resistência: `tools/phase6_decoder_resistance_sensitivity.py` SHA256 `af823d0d4e42c0ee3425c2be976cba43b82bd699861ecec3ad2aed4f4e8bd6a4` (py_compile e prepare exit 0). Em `build/phase6_decoder_resistance_sensitivity_20261202/32x8/SS_both_quarter`, 276 resistores de 12 redes lane/group com R×0,25, todos os MOS/capacitâncias e estímulo originais preservados e verificados por comparação de cards. Manifesto `69ec012f1593ae258ba0a88b5104197a72bb33332df1b0b6604b6ff64433a8f0`. Sessão 63990, PID 212203 aguarda o lock EDA; objetivo isolar contribuição da resistência distribuída antes de ECO físico.
- Probe de captura 8×8 TT linha 7 em execução exclusiva (sessão 29772, holder PID 210386, ngspice PID 210697). Às 11h01, 6m33s de ngspice, RSS 1,91 GB e avanço observado 21,9613 ns/90 ns. Nenhum outro simulador ativo. Novo `tools/phase6_public_capture_analysis.py` SHA256 `953e185cc2afec1d0ca4e33125a93b2411f019685c694ce2c31ec166e9ea6fab`, py_compile e teste sintético de crossing PASS. Reutiliza auditoria integral de hashes/recibos/checkpoints/replay e extrai crossings por endpoint, envelope de CLK, D/select/Q e diferencial no SCLK. Envelope cobre os terminais físicos da rede, incluindo FFs compartilhados, e guarda ±0,25 ns apenas diagnóstica. Executar após recibo do probe: `tools/sram-eda python3 tools/phase6_public_capture_analysis.py build/phase3/public_rc_metrics_20261201/8x8/TT_row7 build/phase6_public_capture_probe_20261202/8x8/TT_row7 build/phase6_public_capture_probe_20261202/8x8/TT_row7/capture_analysis.json`.

Próximos passos: aguardar e auditar captura e sensibilidade R, localizar causa física de captura/sense e decoder, validar ECO em candidato isolado. Prosseguir nas pendências P5 e caracterização pública, Liberty/STA, reprodução e aceites. Marco 3 segue aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`.


## Roteiro histórico — 02/12/2026, 10h53 (Manaus)

### Checkpoint de evidências — 02/12/2026, 10h53 (Manaus)

- Diagnóstico interno 8×8 TT linha 7 concluído (sessão 50097, exit 0; ngspice exit 0), `DIAGNOSTIC_ONLY`, falha pública reproduzida: 5.323 amostras, timebase e valores públicos idênticos ao ensaio original, quatro checkpoints auditados, erro máximo 0 V. Recibo SHA256 `d3316272c5f1339f943ae649332bf9d3c72710ef380aada6591a7c304d156dde`; auditoria interna `ebeff9343607730257278fe8dd47e808a16481798d14e013a163fc86d01e7c35`; `build/phase6_public_internal_probe_20261202/8x8/TT_row7/failure_localization.json` SHA256 `db791477b26c936adc96ece092d46e5881eff9d6e053d8a3b96badb32805c219` (analisador exit 0). Estado interno observado 0xF4 após escrita (42–45 ns), antes da leitura (49–49,75 ns) e após leitura (62–65 ns), esperado 0xA4; DATA público 0xF7. Bits 4/6 permanecem 1 desde a escrita, apesar de esperado 0; bits 0/1 armazenam 0 corretamente e DATA retorna 1; bits 2/3/5/7 corretos. Aos 36–40 ns, WRITE_DATA de 4/6 está aproximadamente 1,8 V, WRITE_DATA_B aproximadamente 0 V, com WE ativo e BL/BLB seguindo esses valores. Investigar captura de entrada e caminho de sense/captura de saída. Primeira travessia SCLK 55,2295 ns antes de diferencial de leitura correto nos bits 0/1, que aparece por 56 ns. Causa física precisa ainda não demonstrada.
- Carga distribuída do decoder: relatório `build/phase6_decoder_wire_diagnostics_20261129/pdn.json` SHA256 `29db4c4d8d48404fe993684e51ef0ca665c7878a0b8033f3ad4136a6eff5564a` revalidado, 12/8/8 hashes de artefatos PEX. Lane 66–82/125–144/248–272 fF para 8/16/32, 32 lane R efetiva máxima 810–924 ohm; group 96–174 fF, 723–895 ohm. Diagnóstico de drive paralelo 32SS 2× lane+group (24 MOS adicionais, RC passivo fixo), `build/phase6_decoder_drive_sensitivity_20261202/32x8/SS_both_2x_verified`: 18 hashes de modelos confirmados, ngspice exit 0, runner exit 1 por deadline de descida. Platôs inválidos 32→0, descidas ausentes no deadline 32→32, atraso residual máximo 0,2274 ns (anterior 0,4059 ns). 12.735 amostras, recibo SHA256 `dcb145a232e6d68339645c8ae0dc2bd125a8872bf848d321c249982967422db7`; comparação SHA256 `f65b055ab5b6d02ce3e9a41353380144cde141919627414b8018ca0660aa4424`. Experimento 4× preparado e ativo, sessão 79597, lock holder PID 210215, ngspice PID 210238, manifesto `1a9565cd79b1dfce06cabb1e49bf8690e6e77ecd512c5dfa760ec3b50f4c4e1b`. Sensibilidade sem equivalência de layout; preservar o PEX original e exigir nova implementação física com DRC/LVS/PEX antes de aceitar ECO.
- Probe complementar de captura 8×8 preparado com `tools/phase6_public_internal_probe.py --capture` (py_compile e preparação exit 0): valida conexões reais de FF/mux/buffer por aliases do layout e MOS, 946 vetores adicionais incluindo D/CLK/select dos FF de escrita e leitura e entrada do buffer. Pasta `build/phase6_public_capture_probe_20261202/8x8/TT_row7`, manifesto SHA256 `f3b31a2c08eae40ecb7d00fb35656895bb9c812bbcb435edf65a61ff25557267`, probes `1c87741106e111cfa19f275ec08a8166cf4fae70976090031652225ccbe5d3c8`, sessão 29772 PID 210386 aguardando lock. Comparar D e Q com captura local, DATA no mux e seleção; avaliar diferencial BL/BLB, sense e captura de saída. Apenas um ngspice ativo. Sem duplicar execuções.

Próximos passos: auditar diagnóstico 4×, distinguir carga dos grupos/lanes se necessário, localizar falhas de captura e sense, validar correção em candidato isolado e reexecutar função TT/SS/FF, depois P5 controles/ADDR, caracterização e Liberty/STA, reprodução e aceites. Critérios de M3 continuam abertos; `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Roteiro histórico — 02/12/2026, 10h39 (Manaus)

### Checkpoint de evidências — 02/12/2026, 10h39 (Manaus)

Branch `integration/phase3-danilo-ss`, HEAD `18ca1e25014ebd35b8df5e9e7f752dca27baddbe`. Alterações locais preservadas. Marco 3 aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

- PEX pública estrutural concluída para 8/16/32×8: 6.381/8.599/12.016 pares sem divergências. PEX16 recuperação exit 0, 12 hashes conferidos, manifesto `build/phase6_public_pex_20261202/16x8_portcache_v1/manifest.json` SHA-256 `b7976bb6e73b1e0c9d0fca092a6a9d1bf040f3eebc7d9eddc957d866456c15a6`.
- 8×8 TT original linha 7 `FAIL_PUBLIC_RC`, ngspice exit 0, runner exit 1, 3/4 ciclos e 4/8 bits, esperado 0xA4, observado 0xF7. Auditoria `build/phase3/public_rc_metrics_20261201/8x8/TT_row7/audit.json` SHA-256 `7cff1757f9f3cf291ffce0029ed5d04fc11e50d6489e44a8e3f48c5093c58eb3`. Reduzida confirmou a mesma divergência. 32×8 TT linha 31 `FAIL_PUBLIC_RC`, ngspice exit 0, 3/4 ciclos, 2/8 bits, esperado 0xDC, observado 0x37. Reauditoria de 353 hashes e quatro checkpoints `build/phase3/phase3_followup_recovery_20261202/public_32tt_reaudit.json` SHA-256 `40416ae3f24d759249bed239532c0e9003edf4ecdb9aa05a47448b43817f7c9c`. Seleção e ownership válidos, estado interno ainda por diagnosticar.
- Decoder PDN isolado 5/9 PASS exploratório. Falhas de descida 8SS/16SS/32TT/32SS: 1/16/30/32; 32SS também 32 platôs de avaliação inválidos. Probe 8SS anterior falhou no runner devido a `xdut.PCLK` inexistente. Correção do mapeamento de portas reais em `tools/phase6_decoder_internal_probe.py`, três testes unitários PASS, retry exit 0. 16SS/32TT exit 0; evidências de quatro diagnósticos conferidas. Resultado `build/phase6_decoder_path_budget_20261202/summary.json` SHA-256 `407d97e0196619ba7913430f4a50979e4219b4e8c373a32ccdea37435b99910d`; `events.csv` SHA-256 `755a3acf78c5afb250b7bcb929c5b7f96e36d0f2c14732a0adf7547e111fb244`.
- 8×8 SS: auditoria repetida FAIL, onda externa idêntica, diagnóstico SHA-256 `47fdc88f04eb3c799bf7d2e775fa9cfbfcecd7004474da5314511059f9cc9723`; port→DEC máximo subida/descida 0.8911/0.8251 ns.
- 16×8 SS: auditoria repetida FAIL, onda externa idêntica, diagnóstico SHA-256 `b3666cca09b492fe5b33508e1a43a2a40000e54f72413f85e3de5b221a380461`; port→DEC máximo subida/descida 1.1891/0.9951 ns.
- 32×8 TT: auditoria repetida FAIL, onda externa idêntica, diagnóstico SHA-256 `2f03fe559b541795b6ac59f2291d54eab85e12aaa3ddb976e73f0514e1f022d0`; port→DEC máximo subida/descida 1.2578/0.9358 ns.
- 32×8 SS: auditoria repetida FAIL, onda externa idêntica, diagnóstico SHA-256 `0998054d99fcded4dc03d9bc81eb186775103d83fe0424b244a94915c65dae17`; port→DEC máximo subida/descida 1.6845/1.2309 ns.
- 32SS: mediana PCLK→entrada de referência 1,1536 ns na avaliação e 0,7699 ns na liberação; entrada→row_n 0,2528/0,2749 ns; row_n→DEC 0,1963/0,1313 ns. Skew lane inferior a 3,34 ps. Investigar carga distribuída e capacidade de drive antes de ECO; diagnósticos sem aceite elétrico.
- Em execução exclusiva o diagnóstico interno 8×8 TT linha 7, sessão 50097, runner PID 205601 (holder do lock), ngspice PID 205624. Às 10h39, elapsed 2m46s, RSS 1,83 GB, 13 GiB RAM total, 6,0 GiB disponíveis, swap usado 103 MiB de 4 GiB. `tools/phase6_public_internal_probe.py` adiciona 395 vetores internos com vínculo de topologia e hashes dos pais; mantém estímulos originais. Pasta `build/phase6_public_internal_probe_20261202/8x8/TT_row7`, manifesto SHA-256 `07ab17bf3110cb290ebd962860621b166cdb7d578cb07287e138caab1b7ce391`, probes SHA-256 `156668468407166f0ddb1715879ae3055d541fbcb9b1fd06d53269a4bb7944ac`. Aguardar recibo e comparar escrita, retenção, BL/BLB, SCLK, sense e DATA com onda original.
- Filas: controles COMPLETE, sucessora e retry COMPLETE_WITH_FAILURES, complementar original RUNNING obsoleto, recuperação complementar COMPLETE. Preservar históricos. P5 979/1.315 medidas provisórias, 336 ausências; ADDR0 quatro extremos TT auditados, 10 intermediários TT e 28 SS/FF pendentes; WEb/CSb SS tEN 0/16, OEb SS estendido 16/16 (confirmar nominal). 4×8 v6 50 MHz ensaiados, faixa operacional ainda não qualificada. 12 casos SNM nominais + 960 mismatch; aceite do método pendente. Quatro candidatos físicos/digitais, Liberty 0/4.

Ordem de continuidade: auditar diagnóstico 8×8, localizar falha elétrica e corrigir com identidade isolada, avaliar decoder sob carga RC, retomar ADDR0 e tEN SS, qualificar função pública TT/SS/FF, timing/frequência/potência/SNM, Liberty e STA, reprodução/aceites. Serializar EDA e preservar artefatos validados. P0/P2/P4 tecnicamente fechados; P1 distribuição, P3 aceite, P5/P6/D1 abertos.


## Roteiro histórico — 01/12/2026, 22h39 (Manaus)

Branch `integration/phase3-danilo-ss`, HEAD `18ca1e25014ebd35b8df5e9e7f752dca27baddbe`. Marco 3 (prazo original 23/11) aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Este roteiro atualiza a ordem de execução das seções históricas abaixo; os resultados e critérios anteriores permanecem registrados. Marco 4 previsto para 14/12 e manual, relatório e demonstração para 19/12, conforme proposta.

### Estado auditado e critérios de saída

| Frente | Estado em 01/12 | Critério de fechamento |
|---|---|---|
| Atividade 14 — PEX e funcionalidade | 4×8 v6 funcional TT/SS/FF, 18/18 operações e 72/72 bits por corner. PEX pública 8×8 e 32×8 com `PASS_PUBLIC_RC_STRUCTURE`, respectivamente 6.381 e 12.016 pares de capacitância sem divergências. PEX 16×8 anterior com uma divergência VDD–VSS (23.612,99361 versus 23.613,3 fF). | Auditar PEX16 com precisão corrigida; demonstrar função, seleção, escrita, leitura, idle e Hi-Z nas PEX públicas originais, TT/SS/FF, para 8×8 e 32×8; estender à 16×8 para Marco 4. |
| Atividade 15 — timing | Acesso máximo 4×8 TT/SS/FF: 10,627/10,926/10,465 ns, 1,8 V, 27 °C, 10 fF/bit, período de 20 ns (50 MHz ensaiados). Controles P5 concluídos; exportação `PROVISIONAL`, 979 valores de 1.315 observações. ADDR0 TT: quatro extremos auditados de 42 decks. | Refinar setup/hold, confirmar tEN nominal e medir acesso/constraints nas macros por identidade, corner, slew e carga. Determinar faixa de frequência somente com ensaios e restrições completos. |
| Atividade 15 — potência | 27 energias de leitura, 18 de escrita e seis medidas quietas na 4×8. | Revisar janelas e unidades; medir potência dinâmica e estática em 8×8 e 32×8 TT/SS/FF, com condições publicadas. |
| Atividade 16 — SNM | 12 casos nominais e 960 amostras de mismatch auditadas na 8×8/32×8, 240 por modo e dimensão. Célula central extraída com terminais ideais. | Registrar aceite do método, curvas, sementes e distribuição; complementar se a especificação exigir condições da macro. |
| Atividade 17 — relatório e Liberty | Quatro pacotes candidatos GDS/LEF/Verilog com DRC zero, LVS único e 138.588 verificações digitais; Liberty ausente e equivalência elétrica pendente. | Gerar Liberty simplificada por Python com dados revisados, por identidade e corner; carregar em STA, comparar com SPICE, publicar limites e reprodução independente. |

### Resultados novos e rastreabilidade

- PEX32 v5: 3.759 MOS, 45.430 R, 27.981 C, 19 portas; VDD/VSS alcançam 3.058/3.383 terminais MOS, sem curto. Conversão exit 0 (13,175 s), reauditoria exit 0, 17 artefatos conferidos. Otimização Magic: regressão 8×8 de 103,010 s para 7,703 s (13,37×), SPICE RC/C-only byte a byte idênticos. Auditoria v4 falhou por interpretação de comentário FLOATING; v5 corrigiu a leitura mantendo a tolerância. Manifesto `build/phase6_public_pex_20261201/32x8_portcache_v5/manifest.json`, SHA-256 `546bdd6dc8407a096c082262879b929ca93d67f7c8fb69f9e1ff92f9dadbed0f`.
- Fixture reduzida 8×8 TT linha 7: simulador exit 0, runner exit 1, 1.238,916 s, `FAIL_PUBLIC_RC_REDUCED_DIAGNOSTIC`, 3/4 ciclos e 4/8 bits de leitura. Bits 0, 1, 4 e 6 divergiram de 0xA4; seleção, ownership, gate, escrita e idle passaram, sem sobreposição. Quatro checkpoints registrados, 16 artefatos e stdout conferidos. Auditoria `build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7_floating_reduced_retry_20261201/audit.json`, SHA-256 `667d637fcc145123daa4d9b079a1d21675f2f43178724c2721bdcfe768d2a89f`.
- ADDR0 TT: setup e hold em −1.000 ps deram FAIL; em +3.000 ps deram PASS. Simulador e runner exit 0 nos quatro casos, 11 hashes e stdout por caso conferidos. Auditorias em `build/phase3/p5_addr_constraint_20261129/TT/{setup,hold}/{-1000,3000}/audit.json`; hashes e vereditos registrados nos run states. Os intervalos provisórios [−1.000,+3.000] ps orientam investigação; a monotonicidade e os limites finais ainda precisam de comprovação. Restam dez offsets intermediários TT e 28 decks SS/FF.
- Fixture pública 32×8 TT linha 31 preparada, 4 ciclos, 90 ns, 608 vetores, checkpoints 26/46/66/86 ns, cinco entradas auditadas. Manifesto `build/phase6_public_rc_fixture_20261129/32x8/TT_diag_r31_portcache_20261201/manifest.json`, SHA-256 `424793e2626cd4d74228a00dd8772ca0e2cfeb66be3100bc5dece7a3a5635722`.
- Controles: 336 campos sem medida (144 atraso/slew sem transição, 144 tEN CSb integrado TT/SS, 48 tEN dos pilotos SS nominais). OEb SS estendido observou 16/16 tEN, máximo 2.963,943 ps; WEb/SS e CSb/SS permanecem 0/16. Decoder PDN isolado exploratório: 5/9 PASS; 8×8/16×8 SS e 32×8 TT/SS pendentes de diagnóstico.

### Ordem operacional vigente

1. Concluir e auditar a execução pública original 8×8 TT linha 7. Às 22h39, fila `build/phase3/p5_successor_retry_20261201/status.json` estava `RUNNING`, job 7/8 `public_8tt_original`, ngspice PID 45081, lock PID 45058, log em 43,7095/90 ns. O job 8 de métricas depende de `PASS_PUBLIC_RC`. Se houver falha, confrontar BL/BLB, SCLK, sense, DATA e estado retido nos checkpoints com o diagnóstico reduzido e corrigir a causa antes de repetir.
2. Preservar a fila complementar `build/phase3/phase3_followup_20261201/status.json`, `WAITING_FOR_PREDECESSOR`: executar diagnóstico 32×8 TT e depois retry PEX16 com precisão de rnodes, portcache e CAD_ROOT explícito. Se a divergência de capacitância persistir, verificar precisão do escritor .ext nativo (valor arredondado 2,36133e7 aF), conservando a tolerância.
3. Após liberação do lock, completar ADDR0 TT/SS/FF, investigar tEN SS nominal e probes do decoder. Refinar fronteiras e expandir para os pinos, slews e cargas do domínio; aplicar ECO somente se a evidência indicar necessidade e repetir DRC/LVS/PEX para a identidade alterada.
4. Completar regressão funcional e caracterização TT/SS/FF das macros públicas originais, medir timing e potência e fechar o método SNM. Consolidar resultados por configuração e evidência; validar a faixa de frequência de operação.
5. Gerar e validar Liberty, consolidar relatório das atividades 14–17, distribuir/reproduzir o pacote P1, obter aceite P3 e fechar P5/P6/D1. Completar as quatro profundidades para Marco 4 e preparar manual, relatório e demo. P0 fechado, P1 local verificado (distribuição pendente), P2/P4 tecnicamente fechados; P3, P5 e P6/D1 ainda abertos.

A fila de controles `build/phase3/p5_remaining_controls_queue_20261201.json` está `COMPLETE`; a fila sucessora original `build/phase3/p5_successor_jobs_20261201/status.json` encerrou `COMPLETE_WITH_FAILURES` e é histórica. A recuperação e a fila complementar existentes devem permanecer serializadas pelo lock EDA. Conferir código de saída, recibo, hashes e critério elétrico de cada resultado antes de atualizar o estado. Não duplicar jobs. Preservar alterações locais e artefatos. A posição dos processos é uma fotografia de 22h39 e deve ser revalidada na próxima retomada.

## Checkpoint histórico de 01/12/2026, 18h23 (Manaus)

HEAD `18ca1e25014ebd35b8df5e9e7f752dca27baddbe`, branch `integration/phase3-danilo-ss`. Antes das edições, somente os diretórios PEX de 30/11 e 01/12 estavam não rastreados. A fila de cinco controles encerrou `COMPLETE`; os seis casos abaixo (incluindo OEb/SS estendido) têm retorno 0, seis hashes de entrada e 319 modelos por caso conferidos, vínculo tentativa/preflight/onda/log válido e eventos reproduzidos diretamente das ondas.

| Controle | Corner | tDIS máximo (ps), 16/16 | tEN máximo (ps) | Cobertura tEN |
|---|---|---:|---:|---:|
| OEb (janela estendida) | SS | 896,173 | 2963,943 | 16/16 |
| WEb | TT | 769,985 | 1868,697 | 16/16 |
| WEb | SS | 1074,202 | — | 0/16 |
| WEb | FF | 621,913 | 1265,484 | 16/16 |
| CSb | TT | 670,505 | 1855,369 | 16/16 |
| CSb | SS | 893,282 | — | 0/16 |

Exportação pós-controles `build/phase3/p5_metrics_pos_controles_20261201/`: `PROVISIONAL`, 1.315 observações, 979 valores, 336 ausências (144 atraso/slew sem transição, 144 tEN do CSb integrado TT/SS e 48 tEN dos pilotos SS nominais). 46 hashes de fontes e SHA-256 do CSV `1336add72bcac593a19b47b7d6a71f0010ff5836f753352d855695e4d21b6def` conferidos. O tEN estendido OEb/SS exige confirmação nominal; CSb/SS e WEb/SS requerem diagnóstico de janela.

Fila sucessora `build/phase3/p5_successor_jobs_20261201/status.json` terminou `COMPLETE_WITH_FAILURES`: reexportação exit 0; PEX32 v2 exit 1 (Magic 8.3.703 recebeu −15 antes de concluir resistência, sem SPICE); reduzida 8×8 exit 255 com log vazio e sem recibo; quatro extremos ADDR0, fixture original e métricas exit 1 com mensagem de contêiner inexistente. Os nove hashes dos logs e os vínculos a manifestos foram conferidos. PEX32 v2 manifesto SHA-256 `b415a6e336439966e0ed10d35ac71efdcef817a57547a2f65844bdc6fd458f3b`, cinco artefatos conferidos. PEX8 estrutural preservada (12 hashes); PEX16 anterior continua ERROR de conservação de capacitância (12 hashes). O journal confirma desligamento do Docker às 18h06m58 e novo boot às 18h11; causa específica do SIGTERM anterior permanece indeterminada. Contêiner existente reiniciado via `tools/sram-eda --check`, ambiente aprovado (ngspice 44.2), 8,3 GiB RAM disponível e swap livre na inspeção inicial. Nenhum processo EDA ou holder do lock observado antes da recuperação.

Retomar exclusivamente os oito jobs malsucedidos, na ordem anterior, com fila de recuperação `build/phase3/p5_successor_retry_20261201/status.json`. Usar PEX32 em pasta nova `build/phase6_public_pex_20261201/32x8_v3`; fixture reduzida em cópia dos seis inputs selados e manifesto original, preservando o log vazio da tentativa anterior. ADDR0 e fixture original conservam seus diretórios preparados sem tentativa. Os runners mantêm o lock compartilhado. Nenhuma nova evidência elétrica ou Liberty foi aprovada. Marco 3 permanece aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`.


## Plano anterior de 01/12/2026 · histórico do Marco 3

Base conferida em `integration/phase3-danilo-ss`, HEAD `ebf51d94ad3a`, com alterações locais. O prazo original de 23/11 passou. As atividades 14–17 pedem extração, varreduras SPICE de acesso, setup/hold e potência dinâmica/estática em TT/SS/FF, Monte Carlo de SNM, relatório e Liberty simplificada gerada por Python. A especificação pede acesso, potência e SNM para pelo menos 8×8 e 32×8, com N≥200 para SNM. O Marco 4 acrescenta as quatro profundidades com todas as views e DRC/LVS até 14/12. Este plano mantém os três corners e as quatro configurações do projeto. [Proposta, pp. 4–6](../../Proposta_Adaptada_Memory_Compiler_OpenSource_09092026.pdf)

| Atividade | Evidência conferida | Trabalho restante e critério de saída |
|---|---|---|
| 14 · PEX do bloco | 4×8 v6 com DRC zero, LVS único e PEX funcional em TT/SS/FF. Em cada corner passaram 18/18 operações e 72/72 bits de leitura. Na 8×8 a PEX pública passou na auditoria estrutural de 6.381 pares RC. O teste público TT da linha 7 expirou em 33,51 de 90 ns. Na 32×8 há extração resistiva intermediária, SPICE RC vazio e nenhum manifesto final. | Danilo/Leonardo: recuperar ou repetir a extração 32×8 em pasta nova vinculada ao GDS. Exigir netlists RC e C-only auditados. Na 8×8, diagnosticar o timeout, então demonstrar escrita, leitura, seleção, idle e Hi-Z na PEX pública original. Repetir nos corners e na 32×8. Registrar nova identidade e repetir verificações físicas caso um ECO seja necessário. |
| 15 · Acesso e constraints | Replay das ondas da 4×8 reproduziu byte a byte o relatório de leitura e o CSV CLK50. Acesso máximo TT/SS/FF de 10,627/10,926/10,465 ns em 1,8 V, 27 °C, período 20 ns e 10 fF/bit. Há 42 decks ADDR0 preparados. O baseline funcional passou nos três corners. | Danilo/André: completar tEN/tDIS dos controles, rodar primeiro os extremos de setup e hold ADDR0 em TT e procurar um par PASS/FAIL para cada limite. Refinar a fronteira, expandir a outros pinos, corners e pontos de slew/carga acordados. Registrar separadamente a ausência de transição e a ausência de evidência de drive. Medir acesso e constraints por identidade física. |
| 15 · Potência | O CSV 4×8 contém 27 energias de leitura, 18 de escrita e seis medições de potência quieta (idle com clock e estática com clock parado em TT/SS/FF). | Danilo/André: revisar janelas, estado retido, contribuição do clock e unidade de energia por operação. Medir nas macros públicas 8×8 e 32×8 e definir a conversão para o modelo Liberty, evitando dupla contagem de leakage. |
| 16 · SNM | Nos arrays 8×8 e 32×8 foram conferidos os recibos de 12 casos nominais e 960 casos TT com mismatch, com 240 seeds válidas por modo e dimensão. Conferência de 2.920 hashes de artefatos. As médias hold/read foram 682,29/403,26 mV na 8×8 e 682,06/402,49 mV na 32×8. | Ícaro/equipe: registrar se a célula central extraída com terminais ideais representa o escopo do relatório e publicar curvas, dispersão, seeds e limitações. Se o orientador exigir condições de bitline/wordline da macro, derivar essas condições da PEX pública antes da campanha complementar. |
| 17 · Relatório e Liberty | O coletor 4×8 emite CSV provisório. Os manifestos dos quatro candidatos declaram Liberty pendente. | Leonardo/Ícaro: implementar a emissão Python das tabelas e condições a partir das medições revisadas por configuração/corner. Conferir pinos, unidades e polaridades, carregar em STA, comparar com SPICE dentro da tolerância registrada. Anexar relatório com identidade GDS/PEX, condições, cobertura, limites e comando de regeneração. |

### Ordem das execuções

1. **Controles da 4×8.** Diagnóstico OEb/SS de janela estendida primeiro, seguido dos pilotos isolados WEb TT/SS/FF e CSb TT/SS. O ensaio OEb/SS estende a fase baixa do CLK em 5 ns. Um tEN observado nessa condição explica a janela curta e exige confirmação no período nominal para publicação. No CSV de referência há 819 valores em 1.123 observações. Dos 304 campos vazios, 144 correspondem a atraso/slew sem transição e 160 a tEN sem evidência suficiente (144 CSb TT/SS e 16 OEb SS). WEb e os 42 decks de constraints ficam fora dessa contagem.
2. **Em paralelo à revisão dos dados**, fechar com a equipe arquitetura v6, domínio de caracterização, método SNM e tolerância de comparação. O pacote P1 passou na restauração local (295 arquivos). Distribuição e reprodução por outro integrante continuam pendentes. P2 e P4 têm fechamento técnico local. P3 aguarda aceite coletivo. Os vereditos brutos de ownership TT c2 e FF c2/c10 permanecem inconclusivos, com suplementos por evento na decisão de P4.
3. **Próxima janela de EDA pesada.** Priorizar as dependências dimensionais 8×8 e 32×8 da tabela. Comparar os probes de decoder nas janelas originais antes de decidir ECO. A divergência de conservação VDD/VSS na 16×8 continua no plano de M4. O seu retry e os PIDs registrados em 30/11 não constituem recibos de execução. Intercalar os extremos de ADDR0 conforme disponibilidade do lock.
4. **Fechamento.** Consolidar os pontos aceitos, gerar a Liberty e reproduzir o relatório do Marco 3. Manter M3 aberto enquanto faltar medição requerida ou o par relatório + biblioteca regenerável. Escopo e prazos de eventual contingência dependem de decisão registrada da equipe.

### Execuções de 01/12 e retomada

Três agentes `gpt-6-luna` dividiram a revisão da PEX e da proposta, a verificação de pacotes e testes e a execução dos controles. O replay local reproduziu os arquivos CLK50 e os 14 testes unitários P5 passaram. O snapshot P0 conferiu em 2.717 arquivos. A reprodução local dos quatro pacotes confirma os hashes das views e os recibos de 138.588 verificações comportamentais.

Às 15h28 de Manaus, o ngspice 44.2 executava OEb/SS até o alvo de 174,95 ns, com a tentativa registrada e o lock do simulador adquirido. A fila serial aguardava essa auditoria para executar os outros cinco controles. Ela roda no host e chama o contêiner EDA. O JSON registra o caso atual e o log registra cada encerramento. A fila para em erro de infraestrutura. A conclusão de um processo habilita a leitura dos resultados por bit e polaridade. Na raiz de `projeto-sram`, consulte:

```bash
cat build/phase3/p5_remaining_controls_queue_20261201.json
tail -n 8 build/phase3/p5_remaining_controls_queue_20261201.log
```

Após as auditorias, reexportar com `python3 tools/phase3_p5_collect_metrics.py --public-clk50 build/phase3/p5_metrics_pos_controles_20261201` em destino novo. O coletor preserva o escopo e as condições de cada fixture. Confrontar a execução estendida com a nominal e registrar os limites observados por controle/corner.

A tentativa 32×8 de 30/11 registrou `PHASE3_EXTRESIST_COMPLETE=1` e terminou sem marcador final nem recibo. A causa permanece indeterminada. O runner verifica o GDS e exige saída nova. Na próxima janela de EDA destinada à 32×8, o comando abaixo repete a extração com o build de precisão ampliada; a versão 8.3.703 foi conferida no contêiner. A auditoria de conservação e as tolerâncias do runner continuam aplicáveis. Execução planejada, fora da fila de controles.

```bash
tools/sram-eda python3 tools/phase6_public_pex.py \
  build/phase6_public_stream_20261129/32x8_v1 \
  build/phase6_public_pex_20261201/32x8_v2 \
  --magic /work/build/phase3/precision_703/install/bin/magic --timeout 14400
```

[Evidência funcional 4×8](../build/phase3/phase3_p4_v6_status_20261125.json) · [Replay CLK50 de 01/12](../build/phase3/m3_replay_20261201/export/manifest.json) · [SNM 8×8](../build/phase6_array_snm_20261129/8x8/mismatch/summary.json) · [SNM 32×8](../build/phase6_array_snm_20261129/32x8/mismatch/summary.json) · [Reprodução local dos quatro candidatos](../build/phase6_candidate_reproduction_20261130/manifest.json)

## Checkpoint histórico de 29/11/2026, 09:36 (Manaus)

A execução OEb/FF v2 foi concluída com retorno 0, 10.299 amostras nativas até 166,95 ns, hashes de entradas, preflight, onda e log conferidos e 319 hashes de modelos revalidados no contêiner. A [auditoria OEb/FF](../build/phase3/p5_control_isolated_20261128_v2/OEb/FF/audit.json) tem SHA-256 `36ae6928183ad0259193924eda02f48cab684e7422ba49884c7feae770087ff6`. O coletor consolidado [metrics.csv](../build/phase3/p5_metrics_export_20261129_v3/metrics.csv) e [manifesto](../build/phase3/p5_metrics_export_20261129_v3/manifest.json) contém 907 observações, 675 com valor e 232 sem valor, vinculadas a 35 arquivos de evidência. A versão anterior de 875 observações foi preservada. Os 47 testes Phase 3 passaram no host. Todos os resultados P5 permanecem `PROVISIONAL`.

### Cobertura dos controles públicos no piloto nominal

| Controle | Corner | tDIS medido / total | tDIS máximo (ps) | tEN medido / total | tEN máximo (ps) |
|---|---|---:|---:|---:|---:|
| CSb | TT | 72/72 | 671,999 | 0/72 | — |
| CSb | SS | 72/72 | 895,994 | 0/72 | — |
| CSb | FF | 72/72 | 546,192 | 72/72 | 1.258,458 |
| OEb | TT | 16/16 | 668,450 | 16/16 | 1.865,632 |
| OEb | SS | 16/16 | 894,440 | 0/16 | — |
| OEb | FF | 16/16 | 545,128 | 16/16 | 1.265,193 |
| WEb | TT/SS/FF | Pendente | — | Pendente | — |

Limites superiores conservadores observados sob sonda oposta de 1 kΩ. CSb usa o fixture integrado original; OEb usa dois eventos isolados por corner. Os 232 registros sem valor no CSV incluem 72 lanes estáveis de tCLK_TO_DATA, 144 observações tEN de CSb TT/SS e 16 de OEb SS. WEb e os pontos de constraint ainda sem execução são lacunas adicionais, registradas separadamente. Nenhum percentual do CSV representa cobertura de todo o domínio de caracterização.

### Próxima sequência operacional

1. Executar OEb/SS com sonda pós-restore de 5,8 ns e extensão de 5 ns no intervalo baixo do clock, em `build/phase3/p5_control_long_probe_20261129/OEb/SS`. Auditar o término em 174,95 ns e o witness de drive. Manter esse diagnóstico separado dos resultados de período constante.
2. Executar WEb isolado TT/SS/FF; preparar diagnósticos estendidos de CSb TT/SS e, conforme os resultados, WEb. Registrar separadamente cada fixture e suas condições.
3. Executar pontos de margem da campanha ADDR0 (42 decks preparados), localizar intervalos de passe/falha e refinar setup/hold. Expandir a outros endereços, controles, DATA e escrita conforme o domínio aprovado.
4. Em paralelo com o trabalho de análise, obter aceite de arquitetura, domínio/limites, método SNM e decisão dimensional. Revisar potência de ciclo e quieta para o uso em Liberty.
5. Completar a matriz aprovada, exportar as tabelas e evidências, gerar Liberty, validar STA contra SPICE e obter reprodução independente. Atualizar P1 e P6/D1 conforme as entregas e decisões formais.

Na verificação de 29/11 às 09:36 não havia ngspice ativo; memória disponível de aproximadamente 958 MiB e swap ocupada de 1,3 GiB. Manter uma simulação PEX por vez, uma thread, lock compartilhado e diretórios exclusivos. A próxima execução deve reavaliar recursos e confirmar o lock livre. O diagnóstico OEb/SS estendido permanece preparado, assim como os decks WEb v2 e a campanha ADDR0.

## Checkpoints anteriores (histórico)

**Atualização de 29/11/2026, OEb:** a recuperação SS concluiu 166,95 ns com retorno 0. tDIS medido em 16/16 combinações bit/polaridade, máximo de 894,440 ps; tEN sem witness sustentado em 0/16. Em 14/16 casos, o enable interno cruza 0,36 V somente entre 2,739 e 2,768 ns após a restauração, muito próximo do fim da janela de 2,8 ns. Nos dois casos do bit 6 o cruzamento ainda não ocorre na janela. [Auditoria SS](../build/phase3/p5_control_isolated_20261129_recovery/OEb/SS/audit.json). Foi preparado um diagnóstico separado com janela de 5,8 ns após restore, extensão de 5 ns no intervalo baixo de CLK entre c6 e c7 e término em 174,95 ns. Os 319 modelos e hashes de entrada conferem; o deck ainda não foi simulado. [Preflight](../build/phase3/p5_control_long_probe_20261129/OEb/SS/preflight.json). OEb/FF v2 está em execução no contêiner EDA. A memória disponível caiu para 339 MiB, com swap praticamente esgotada; manter uma simulação PEX por vez. Testes Phase 3: 43/43 PASS. Resultados `PROVISIONAL`.

**Atualização de 29/11/2026:** o piloto de constraints públicas de ADDR0 tem 42 decks preparados e revalidados (TT/SS/FF, setup com subida e hold com descida, offsets −1000/−250/0/100/250/1000/3000 ps). O [controle de referência](../build/phase3/p5_addr_constraint_baseline_20261129.json) passou nos três corners: c6 lê 0xAA e c7 lê 0x55, com wordline exclusiva e barramento válido na janela de amostragem, host e sonda desligados. Os [decks e manifesto](../build/phase3/p5_addr_constraint_20261129/campaign.json) preservam os demais PWLs e as entradas seladas. As perturbações ainda não foram simuladas; iniciar pelos pontos de margem e validar a fronteira de passe/falha antes de refinar. Este piloto cobre apenas ADDR0 na leitura. Outros pinos, sentidos, operações, slews e cargas permanecem pendentes. Testes Phase 3: 41/41 PASS.

**SNM nominal:** concluídas as quatro simulações adicionais SS/FF com o mesmo método de terminais fixados e os MOS extraídos da v6. Hold/Read em mV: TT 690,561/414,349; SS 708,021/432,427; FF 670,959/389,089. VTCs reavaliadas e hashes conferidos. [Consolidação SS/FF](../build/phase3/p5_extracted_snm_nominal_corners_20261129/summary.json). Pontos determinísticos a 1,8 V e 27 °C, `PROVISIONAL`.

**P6/D1:** os ensaios diagnósticos 32×8 TT limitados às linhas 0/31 também terminaram por timeout (124): sparse em 192,31 s, com log vazio; KLU em 637,36 s, com apenas cabeçalho do circuito. Ambos sem onda e `INCONCLUSIVE`. [Sparse](../build/phase6_functional_subset_20261128/32x8/TT/) · [KLU](../build/phase6_functional_subset_klu_20261128/32x8/TT/). A causa da lentidão ainda precisa ser isolada.

**Checkpoint de 29/11/2026, 01:49:** a extração das 32 bitcells da v6 confirmou 192 MOS únicos e topologia 6T. O piloto DC da célula linha 0/bit 0 preserva os parâmetros geométricos extraídos, com terminais locais idealmente fixados e realimentação aberta para as VTCs. Em TT, 1,8 V e 27 °C, Hold = 690,561 mV e Read = 414,349 mV. A campanha `tt_mm`, com mismatch local, completou 240 amostras válidas por modo após recuperar separadamente 58 timeouts e uma tentativa Hold interrompida. Hold: média 682,929 mV, desvio-padrão 8,253 mV. Read: média 403,044 mV, desvio-padrão 11,047 mV. As curvas, seeds, decks e hashes foram revalidados. [Consolidação SNM](../build/phase3/p5_extracted_snm_recovery_20261129/summary.json). Exportação auditada: [480 amostras](../build/phase3/p5_extracted_snm_export_20261129/samples.csv), [539 tentativas](../build/phase3/p5_extracted_snm_export_20261129/attempts.csv) e [manifesto SHA-256](../build/phase3/p5_extracted_snm_export_20261129/manifest.json). O método exclui RC distribuído e periféricos e permanece `PROVISIONAL`, sujeito à aceitação do domínio e do método pós-layout. OEb/SS v2 parou em 87,2019/166,95 ns sem onda ou retorno; o host reiniciou, com causa indeterminada. A nova execução, com deck de hash idêntico, foi observada em andamento em [diretório separado](../build/phase3/p5_control_isolated_20261129_recovery/OEb/SS/). A qualificação elétrica continua `NOT_CHARACTERIZED` e P6/D1 segue aberto.

**Atualização de 28/11/2026, 22:57:** OEb/TT concluiu a recuperação com 16/16 combinações bit/polaridade para tDIS (máximo 668,450 ps) e tEN (máximo 1865,632 ps). [Auditoria](../build/phase3/p5_control_isolated_20261128_recovery/OEb/TT/audit.json). OEb/SS está em execução. A [auditoria de timing interno](../build/phase3/p5_internal_timing_20261128.json) mediu máximos de leitura da palavra de 5,135/7,760/3,729 ns em TT/SS/FF e limites observados de setup/hold interno, sem sweep de constraints públicas. Resultados `PROVISIONAL`.

**Checkpoint de 28/11/2026:** P5 potência quieta revalidada em TT/SS/FF (6/6 recibos e ondas, médias reproduzidas). No piloto isolado de CSb, tDIS tem 72/72 lanes por corner; tEN tem 72/72 em FF e 0/72 em TT/SS, por ausência de witness sustentado na janela original. A tentativa OEb/TT v2 ficou incompleta, sem retorno ou onda; após confirmar ausência do processo original, foi iniciada nova execução em `build/phase3/p5_control_isolated_20261128_recovery/OEb/TT`, com uma thread e entradas idênticas. O estado segue `IN_PROGRESS` e `NOT_CHARACTERIZED`. Testes Phase 3 no host: 39/39 PASS. A qualificação depende ainda da matriz de domínio, timing/constraints, SNM pós-layout, Liberty e revisão independente. P6/D1 permanece aberto.

**Checkpoint de 27/11/2026:** o [decoder hierárquico 8×8/32×8](phase6_decoder_checkpoint_20261127.md) passou a prova lógica e o ensaio transistor-level isolado TT/SS/FF após correção de uma sobreposição de linhas detectada na v2. Harnesses estruturais de 64 e 256 bitcells passaram auditoria; o fixture funcional ideal de 8×8 TT passou 128/128 bits de leitura. O 32×8 TT parou em 214/1970 ns, sem onda ou veredito, e segue `INCONCLUSIVE`. Ainda faltam controle público, layout, DRC/LVS/PEX e caracterização da macro em cada dimensão; P6/D1 permanece aberto. A [retomada P5](phase3_p5_recovery_20261127.md) completou a matriz piloto P_IDLE/P_STATIC TT/SS/FF, inclusive SS P_STATIC 0,233701 µW, FF P_IDLE 138,792085 µW e FF P_STATIC 0,450985 µW; todos continuam `PROVISIONAL`. Os gates e limites de qualificação abaixo continuam vigentes.

**Estado vigente em 29/11/2026, 09:36 (Manaus).** P0 concluído; P1 verificado localmente, com distribuição e reprodução externa pendentes. P2 e P4 fechados tecnicamente; P3 selecionou a geometria física v6 e aguarda aceite da equipe. P5 está em caracterização exploratória: potência quieta 6/6, SNM extraída 240/240 por modo, OEb TT/SS/FF executados, CSb parcial, WEb e constraints públicas pendentes. P6/D1 permanece aberto: decoder e harnesses estruturais disponíveis, 8×8 TT ideal aprovado, 32×8 TT inconclusivo e vistas físicas próprias pendentes. Estado global `IN_PROGRESS`, qualificação `NOT_CHARACTERIZED`, `signoff_achieved=false`.

**Convenção de numeração nesta revisão:** o P6 da frase seguinte e da seção 7 designa a frente dimensional 8×8/32×8; a tabela histórica P0–P10 abaixo usa “P6” para a qualificação física que foi tecnicamente concluída e registrada como P4 na ordem atual. Para evitar colisão, a tabela histórica deve ser lida como rastreabilidade, não como novo status. A otimização de área é um estudo opcional e independente, não um critério que substitua vistas e caracterização por dimensão.

Este plano adota as prioridades da equipe de P0 a P5. **P5 termina com timing, potência, SNM Hold/Read e Liberty da geometria 4×8 selecionada.** A frente dimensional 8×8 e 32×8 prossegue como P6/D1; a otimização de área é exploratória e opcional. A exigência dimensional da especificação continua aberta no encerramento desta rodada. O registro anterior, ao fim do documento, conserva a numeração utilizada pelos recibos e pelo `run_state.md`. [Especificação, §§20–21](../specs/technical_specification.md) · [Estado da execução](../memory/memory-ip/run_state.md)

## Situação e ordem de execução

Base histórica da campanha em `integration/phase3-danilo-ss`, HEAD `e159052`; o checkpoint vigente usa os recibos e arquivos locais verificados em 29/11. Os responsáveis abaixo são encaminhamentos propostos no plano de 13/11. [Distribuição de trabalho](phase3_plan_to_20261123.md)

| Prioridade | Estado verificado até 29/11 | Trabalho restante e critério de conclusão | Responsável proposto |
|---|---|---|---|
| **P0 · Analisador de payload estático** | Correções presentes no checkout, **23/23 testes passaram**. O replay TT reproduziu o suplemento para c2 bits 4/7, com veredito bruto inconclusivo e entradas intactas. FF c2 também tem suplemento diagnóstico, mas FF c10 permanece fora da regra de escrita após idle. | Registrar a revisão exata do código testado no pacote P1. O suplemento cobre escrita após idle com isolamento e ausência de transição comprovados. A aceitação elétrica desse método pertence a P2. | Leonardo e André |
| **P1 · Publicar evidências de 24/11** | Snapshot histórico local verificado. Pacote incremental criado com 295 membros, manifesto SHA-256 e links relativos, extraído e rehashado sem divergências em outro diretório local. | Registrar distribuição à equipe e restauração por outro integrante. A extração local é verificada, mas a publicação externa continua pendente. | Leonardo e Danilo |
| **P2 · Resolver eventos de barramento — FECHADO TECNICAMENTE** | Replays virtuais TT/SS/FF de 370 ns passam função 18/18 e c12. Doze lanes nos eventos TT c2 e FF c2/c10 têm veredito bruto `INCONCLUSIVO`. A decisão técnica aceita suplementos delimitados por evento e preserva os vereditos brutos. Sete controles negativos são rejeitados. | Aceite da metodologia registrado em [decisão técnica P2](phase3_p2_decisao_tecnica_20261125.md). Não transfere o resultado virtual para uma geometria física. | Revisão técnica local concluída |
| **P3 · Selecionar e fechar a arquitetura física** | Decisão técnica local pela v6 híbrida. GDS 540 × 380 µm, DRC=0, LVS `UNIQUE_MATCH`, LEF e PEX identificados por hash. A variante virtual de oito StrongARM não tem geometria física correspondente. | Registrar aceite da equipe e manter v6 como geometria de referência 4×8. Qualquer mudança de geometria reabre P3 e exige novo DRC/LVS/PEX. Evidência em [decisão P3](phase3_p3_decisao_arquitetura_20261125.md). | Revisão técnica local; aceite da equipe pendente |
| **P4 · Validar TT, SS e FF no PEX selecionado — FECHADO TECNICAMENTE** | C250 físico TT/SS/FF e replay integrado v6 de 370 ns passam em função, cobertura, topologia e recibos nos três corners. Os witnesses de ownership foram analisados por evento sob o método P2, preservando as classificações raw. | Registro técnico e hashes em [P4](phase3_p4_validacao_pex_v6_20261125.md). Uma alteração na geometria/binding reabre P3/P4. | Revisão técnica local concluída; aceite da arquitetura permanece em P3 |
| **P5 · Caracterizar e gerar Liberty — EM ANDAMENTO** | Pilotos nominais v6 TT/SS/FF: tACCESS, tCLK_TO_DATA (48 transições/corner, 16 arcos bit × polaridade), liberação combinada, energia e potência quieta 6/6. CSb tDIS completo no fixture original, tEN apenas FF; OEb tDIS 48/48 e tEN 32/48. SNM extraída com terminais fixados: seis pontos nominais e 240/240 amostras por modo em mismatch local. ADDR0: baseline PASS e 42 decks preparados. Consolidação v3: 907 observações, 232 sem valor. | Completar tEN/tDIS, constraints públicas, domínio PVT/slew/carga e limites; aprovar método de potência e SNM; gerar e validar Liberty de tabelas aceitas; reprodução independente. | Danilo, André, Ícaro e Leonardo |
| **P6/D1 · 8×8 e 32×8** | Decoder v3 isolado passou TT/SS/FF; harnesses 8×8/32×8 passaram auditoria estrutural. Fixture ideal 8×8 TT: 128/128 bits; 32×8 TT: `INCONCLUSIVE` em 214/1970 ns, sem onda. Recortes linhas 0/31 com sparse e KLU também terminaram por timeout 124, sem onda. | Isolar custo de inicialização/convergência do 32×8 em novo diagnóstico; integrar controle público e periferia escolhida; gerar GDS/LEF/PEX por dimensão, DRC/LVS, função/ownership TT/SS/FF e caracterização própria. Registrar aceite da arquitetura e decisão de escopo. | Danilo, André, Leonardo e Ícaro |

### Revalidação executada em 25/11

A [revalidação dos gates P2](phase3_p2_revalidacao_20261125.md) regenerou os fixtures TT/SS/FF, reproduziu os oito hashes de entrada e o preflight de cada corner e reconferiu os 319 modelos por corner no container EDA. O observador foi reexecutado em saídas isoladas e reproduziu os cinco arquivos de cada corner, **15/15 hashes idênticos**. Foram confirmados função 18/18, leitura/recuperação/retenção 72/72 lanes, seis escritas com readback e c12 PASS nos três corners. As precondições dos suplementos rejeitaram os sete controles físicos negativos. A decisão técnica posterior fechou P2 para a candidata virtual. A campanha v6 concluiu TT/SS/FF; o registro P4 distingue esses resultados físicos da regressão virtual de P2.

### Decisões e validação física v6 — 25/11

A [decisão P3](phase3_p3_decisao_arquitetura_20261125.md) seleciona localmente a v6 híbrida como geometria de referência 4×8. DRC/LVS/PEX e vistas foram identificados por hash. O aceite da equipe ainda precisa ser registrado. A [consolidação P4](phase3_p4_validacao_pex_v6_20261125.md) contém hashes dos três replays físicos de 370 ns e do C250 TT/SS/FF, separando a função aprovada dos resultados brutos de ownership. TT c2 tem witness estático aprovado para bits 4/7; FF c2 para bits 1/2/4/7; FF c10 passa a regra de turnaround em todas as oito lanes. Os vereditos brutos inconclusivos continuam anexados. P4 está fechado tecnicamente.

Os pilotos P5 da v6 incluem [tACCESS e liberação read→idle](phase3_p5_piloto_taccess_v6_20261125.md), [tCLK_TO_DATA](phase3_p5_piloto_tclk_to_data_v6_20261125.md), [cobertura nominal por arco](phase3_p5_cobertura_tclk_arcos_v6_20261125.md), [energia](phase3_p5_piloto_energia_v6_20261125.md) e [potência quieta sem sonda](phase3_p5_potencia_quieta_v6_20261125.md), completada na [retomada de 27/11](phase3_p5_recovery_20261127.md). tACCESS usa a validade da palavra completa nas nove leituras por corner. tCLK_TO_DATA registra apenas lanes que transitam após a descida de CLK (48 por corner) e mantém as demais não caracterizadas; os 16 arcos bit × polaridade são exercitados nominalmente em cada corner. A liberação cobre uma troca combinada por corner. Energia integra `−VDD·I(VDD_SRC)` em ciclos completos, sem subtrair leakage ou clock/pré-carga. O ciclo c12 integrado não é amostra válida de P_IDLE, pois a sonda fraca fica habilitada até 266,5 ns. Os decks separados, sem sonda, produziram a matriz abaixo. Os resultados são provisórios e não substituem arcos isolados, setup/hold, potência qualificada nem tabelas Liberty.

| Corner | P_IDLE, CLK ativo · 270–290 ns | P_STATIC, CLK parado · 280–295 ns |
|---|---:|---:|
| TT | 139,866 µW | 0,214460 µW |
| SS | 141,944 µW | 0,233701 µW |
| FF | 138,792 µW | 0,450985 µW |

### P6/D1 e estudo de área — estado em 29/11

A especificação exige vistas e caracterização próprias para pelo menos 8×8 e 32×8. O [checkpoint do decoder e dos harnesses](phase6_decoder_checkpoint_20261127.md) registra um candidato lógico e transistor-level isolado v3 que passou TT/SS/FF, após correção de sobreposição DEC3/DEC7 descoberta na v2. Os harnesses de 64/256 bitcells passaram auditoria estrutural; o 8×8 TT com fases ideais passou 128/128 bits, e o 32×8 TT parou em 214/1970 ns sem onda ou auditoria. Esses resultados não representam macro pública, controle e sense v6 integrados, nem geometria 8×8/32×8. Não há GDS, LEF, PEX ou caracterização próprios dessas dimensões; a macro 4×8 v6 não pode substituí-las por extrapolação.

A baseline v6 de 540 × 380 µm foi copiada para `build/phase6_area_p6_20261125/baseline/manifest.json`. Os hashes de GDS, LEF e PEX conferem com os registros P3/P4; nenhum arquivo congelado foi editado. Não foi gerada variante compactada e não há meta numérica de redução de área aprovada. O checkpoint detalhado está em [P6/D1 — prontidão dimensional e baseline de área](phase6_p6_readiness_20261125.md).

Os recortes 32×8 das linhas 0/31 com sparse e KLU terminaram por timeout após 192,31 s e 637,36 s, respectivamente, sem onda. O próximo diagnóstico deve distinguir inicialização, convergência e custo do transiente por etapas, preservando as três tentativas inconclusivas. Depois, revisar a arquitetura v3 com a equipe, integrar controle público e periferia escolhida, implementar cada dimensão em variante isolada, gerar as vistas, executar DRC/LVS/PEX e validar função e caracterização na geometria própria. O aceite da v6 como referência e a decisão de entregar essas dimensões nesta fase ou na Fase 4 continuam pendentes. Otimização de área segue estudo opcional separado.

### Próximas atividades de fechamento — ordem de execução

| Ordem | Atividade | Saída necessária para avançar |
|---|---|---|
| **A · decisões de entrada** | Registrar aceite da equipe para arquitetura v6 e decidir formalmente onde serão entregues 8×8/32×8: nesta fase ou na Fase 4. Revisar o decoder v3, inclusive mascaramento por PCLK e fanout, e aprovar domínio e limites de caracterização. Usar 1,8 V, 27 °C, 20 ns, slew 50 ps e 10 fF/lane apenas como ponto piloto até aprovação. | Decisão com responsáveis, justificativa, domínio PVT/slew/carga, métricas, tolerâncias e estratégia física de decoder. Sem esse registro, os números continuam exploratórios. |
| **B · potência — piloto concluído** | Os decks separados P_IDLE/P_STATIC na PEX v6 concluíram TT/SS/FF com sondas externas desligadas e janelas estabilizadas. Revisar equivalência do estado armazenado, o método de energia read/write e a separação macro/host; repetir no domínio aprovado se ele diferir do piloto. | Recibos e ondas hash-bound já existem para os seis pontos pilotos. A saída para P5 exige revisão do método, limites aprovados, condições PVT/slew/carga e potência/energia aceitas, sem promover os pilotos automaticamente. |
| **C · timing e barramento — em andamento** | tACCESS/tCLK_TO_DATA nominais disponíveis; CSb tDIS completo e tEN parcial; OEb tDIS completo e tEN TT/FF disponível. Priorizar diagnóstico OEb/SS estendido, WEb TT/SS/FF e lacunas de CSb. Executar campanha ADDR0 preparada e delimitar setup/hold; ampliar a ADDR, controles e DATA de escrita nos sentidos e domínios aprovados. | Matriz por arco/bit/polaridade/PVT/slew/carga, bordas de passe/falha, critérios e formas de onda. Preservar ausências de valor e separar condições de clock estendido. |
| **D · SNM — piloto extraído concluído** | Revisar as 240 Hold/240 Read válidas `tt_mm` e os seis pontos TT/SS/FF da bitcell com MOS extraídos da v6 e terminais idealmente fixados. Conferir aceitação do circuito, das condições Hold/Read, da variação e do escopo pós-layout; ampliar ou repetir conforme domínio aprovado. | VTCs por seed, classificação, hashes e tentativas preservados; N válido ≥200 por modo, estatísticas e escopo físico/estatístico aprovados. O piloto exclui RC distribuído e periféricos; mismatch local não permite inferir yield. |
| **E · Liberty** | Só após C e B aceitos, implementar o gerador para a geometria e domínio aprovados. Incluir arcos condicionais de leitura, tri-state/enable/disable, setup/hold e potência; validar pinos e barramentos contra LEF/Verilog. | Geração determinística, parse em consumidor Liberty/STA e comparação de pontos e pontos intermediários contra SPICE com tolerância definida antes da validação. |
| **P6/D1 · dimensões** | Em diretório novo, medir um recorte 32×8 com limite explícito de recursos e checar escrita/leitura das linhas selecionadas; depois completar as linhas e corners. Integrar o decoder v3 e o controle público em layouts 8×8/32×8 independentes. | Veredito funcional 32×8 completo, seguido de GDS/LEF/PEX, DRC=0, LVS único, função/ownership TT/SS/FF e caracterização própria de cada dimensão. O PASS 8×8 com fases ideais é apenas entrada diagnóstica. |
| **F · fechamento — consolidação parcial** | Reaproveitar a exportação v3 de 907 observações e incorporar os resultados novos por execução; agregar função, ownership, timing, potência, SNM e Liberty sob perfil de caracterização ligado aos hashes de PEX/PDK/modelos. Atualizar matriz de requisitos, checklist, pacote e guia; obter revisão independente. | Todos os gates aprovados, reprodução independente documentada e decisão dimensional resolvida. Se 8×8/32×8 forem transferidas, registrar a mudança e declarar apenas o fechamento parcial 4×8. |

**Dependências atuais:** P2 e P4 têm fechamento técnico registrado; P3 aguarda aceite da equipe. A atividade A desbloqueia a qualificação formal de B–E. B e D concluíram os pilotos descritos, com aprovação do método e domínio pendente. C é o caminho operacional prioritário; o próximo deck é OEb/SS estendido. F já tem exportação provisória e depende da cobertura final, Liberty e reprodução independente. P6/D1 depende do diagnóstico 32×8 e da decisão de escopo. A geometria v6 permanece congelada.

### Histórico controlado — replay SS c12 a 5 ps no estímulo original

O transiente de 370 ns concluiu em ngspice 44.2 com código 0. Passo nativo máximo 5,0000003 ps, 75.038 amostras. Com idle solicitado em **247 ns**, o observador original confirma liberação nas oito lanes até 247,6475 ns. Bit 6 tem 50,33027 ps interpolados, mas apenas 47,5 ps conservadores entre amostras nativas e borda, abaixo do gate de 50 ps. Portanto drive permanece sem witness suficiente **nesse estímulo histórico**. Deck, onda, log, observador e hashes estão em `build/phase3/diagnostics/c12_5ps_candidate_ss_20261124/`. A repetição custou cerca de 1 h 35 min, incluindo o transiente e a exportação da onda.

## Registro do replay SS c12 e da condição 247,5 ns

O contraste preliminar de 267 ns terminou com código 0 e 27.547 amostras a passo máximo de 10 ps. Com CSb/OEb pedindo idle em **247,5 ns**, o witness conservador de DATA6 foi 545,05 ps, acima do piso de 50 ps. Condução e liberação passaram, com todas as lanes liberadas até 248,194623 ns. A regressão integrada de 370 ns confirmou c12 em **TT, SS e FF** com essa nova condição. O fixture original, com pedido em 247 ns, conserva seu resultado histórico inconclusivo. A autorização da nova condição como protocolo final e sua caracterização de setup permanecem pendentes. [Resultado do contraste](../build/phase3/diagnostics/c12_idle_247p5_ss/observer_summary.json)

O gerador aceita `--c12-idle-start-ns` e `--output`, valida o intervalo entre restauração e captura, atualiza as bordas CSb/OEb e o horário em `fixture.json`, e registra a origem nos hashes do preflight. A regeneração isolada para TT/SS/FF reproduziu **8/8 hashes de entrada e os preflights** das fixtures em `build/phase3/integrated_idle_247p5/` para 247,5 ns. O padrão de 247 ns conserva seu comportamento histórico e valores inválidos são rejeitados. As rampas acabam em 247,55 ns, deixando 2,45 ns antes da subida nominal de 250 ns. O setup público continua pendente de caracterização. [Gerador](../tools/phase3_prepare_virtual_eight_integrated.py)

### Replays integrados da condição de 247,5 ns

O executor com PEX física `a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f`, GDS `315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37` e binding virtual `d2151cac96a35a99b200764eec6ebbea517915d413cc1ddb8664a1dc7e247227` validou os **319 hashes de modelos em cada corner**. Cada execução terminou com status `COMPLETED`, retorno 0, onda completa, logs e checks de integridade. O observador histórico foi adaptado à topologia virtual de oito StrongARM e ao fixture identificado, com saídas derivadas isoladas das entradas.

| Corner | Tempo de execução | Amostras nativas | SHA-256 da onda | Função | Barramento bruto |
|---|---:|---:|---|---|---|
| TT | 2452,34 s | 22.789 | `f71bca6f4ed39c315c349bfc59a1e1e4340f4f7f97c8bd7d33534bc83e41d761` | 18/18 PASS | c2 bits 4/7 INCONCLUSIVO |
| SS | 2729,96 s | 20.584 | `8dcaeb125dd91431ee305ca8a54ee5d6da028087474472a0973f0f00de00458f` | 18/18 PASS | PASS, inclusive c12 |
| FF | 1845,79 s | 23.199 | `39347e5db1aee1f49d7b53b204a6e634641d0612eaf2a837d6d3f00c97829ac3` | 18/18 PASS | c2 bits 1/2/4/7, c10 bits 1/2/3/4/5/7 INCONCLUSIVO |

`classification_gate`, `lane_coverage_gate`, `receipt_integrity_gate` e `p1_replay_gate` são **PASS** nos três corners, com nove leituras × oito lanes. Saídas e recibos em `build/phase3/integrated_replay_247p5/{TT,SS,FF}/` e `build/phase3/integrated_observed_247p5/{TT,SS,FF}/`. O comparador e os suplementos derivados estão em `build/phase3/integrated_audits_247p5/`. O comparador detalhado, reproduzido independentemente das mesmas três ondas, tem SHA-256 `3393bedff889f6e4c3fbab65b24840d4686c03e34fbe40bdc46ab5a28474e8f6`. [Executor](../tools/phase3_replay_integrated_idle.py) · [Compatibilidade do observador](../tools/run_phase3_integrated_review_compat.py) · [Comparador](../tools/phase3_compare_write_witness.py)

### Decisão de P2 e caminho crítico até P5

**O impedimento de P2 é demonstrar quem conduz DATA em três escritas.** Em TT c2 e FF c2, após idle, o pad já está no nível da palavra de escrita quando o host forte é ligado. Em FF c10, a macro precisa primeiro liberar a leitura anterior. Nos três eventos há lanes em que o observador não consegue atribuir uma resposta de carga ao host. Uma amostra isolada de correntes opostas na habilitação também não permite concluir contenção sustentada. O readback confirma o valor armazenado. A atribuição elétrica durante a troca de condutor exige a evidência de cada lane. A causa de uma eventual falha do circuito permanece indeterminada. [Comparação por lane](../build/phase3/integrated_audits_247p5/write_witness_comparison_detailed.json)

A matriz identifica **12 ocorrências de lane em três eventos**. SS passa integralmente. Os positivos SS c2 e TT/SS c10 exercitam a regra original. Os sete controles físicos negativos mostram que as precondições dos suplementos rejeitam os defeitos injetados. A matriz offline mantém `PENDING_PROTOCOL_APPROVAL` por projeto e preserva a trilha reproduzível anterior à decisão. A revisão técnica subsequente aceitou o método com os critérios por evento e hashes documentados na [decisão de P2](phase3_p2_decisao_tecnica_20261125.md). A classificação bruta continua preservada. [Matriz v2](../build/phase3/diagnostics/p2_revalidation_20261125T083047/review_matrix_v2.json) · [Controles físicos](../build/phase3/diagnostics/p2_revalidation_20261125T083047/supplement_physical_controls.json)

| Ordem | Ação e responsáveis propostos | Evidência para avançar |
|---|---|---|
| 1 · TT e FF c2 | André e Danilo revisam a regra idle→write nos bits 4/7 de TT e 1/2/4/7 de FF. Confrontar DATA antes e durante a escrita, liberação após idle, gate da macro, habilitação do host e correntes por lane. Leonardo reproduz a classificação. | Registrar a interpretação da amostra de oposição na habilitação e a decisão separada para TT c2 e FF c2. Exigir isolamento, estabilidade e ausência de oposição sustentada com o piso vigente de 50 ps. |
| 2 · FF c10 | Revisar a regra read→write nos bits 1/2/3/4/5/7. Conferir a condução e a liberação da leitura anterior, o intervalo isolado de 14 amostras, o desligamento da sonda fraca e DATA desde a primeira amostra do host forte até a captura e o fim da escrita. | O auditor agora exige DATA no nível esperado continuamente desde a habilitação do host até CLK, além da janela estável durante o restante do drive. Uma regressão de transição tardia falha nessa condição. A reanálise mantém as seis lanes elegíveis para revisão. Decidir se a regra e as 70 amostras antes de CLK são aceitas, vinculando a separação conservadora de 1,029869 ns. |
| 3 · Decisão do protocolo | André e Danilo registram o perfil de idle em 247,5 ns, com revisão de Leonardo. Vincular as três decisões, os resultados brutos, os suplementos e os controles à PEX, ao binding e à versão do observador. | P2 fechado tecnicamente para a candidata virtual com os 18 eventos por corner, checks funcionais, controles, cobertura e integridade aprovados. Preservar o resultado histórico de 247 ns. O setup público será medido em P5. |

**Se a revisão não aceitar um suplemento**, identificar a lane e a condição sem prova antes de simular. Para c2, propor um contraste que imponha uma transição conhecida no pad quando o host assume a escrita. Para c10, manter a leitura anterior e observar a última condução da macro, o intervalo isolado e a primeira condução do host. Fixar o estímulo e o critério antes do ensaio, incluindo o mínimo de três amostras e o piso conservador de 50 ps. Executar primeiro a fatia do corner afetado. Se o contraste indicar alteração do perfil integrado, gerar nova revisão e validá-la nos três corners com recibos próprios. Qualquer oposição sustentada exige diagnóstico da habilitação/liberação antes do aceite.

### Execução após P2

| Etapa | Ação | Critério de conclusão |
|---|---|---|
| P3 · Arquitetura e fechamento físico | A equipe compara v6 e candidata no protocolo aceito. Para v6, reconciliar GDS, LEF, netlist e PEX existentes. Para oito StrongARM, integrar fisicamente os cinco núcleos restantes, buffers, clock, alimentação e rotas. | Decisão de arquitetura justificada, vistas da mesma geometria identificadas por hash, DRC zero, LVS único com propriedades conferidas e PEX distribuída. |
| P4 · Regressão física | Danilo e André executam C250 e integrado de 370 ns em TT/SS/FF na revisão selecionada. Reaproveitar um recibo existente somente após conferir identidade de geometria, binding, corner, estímulo e observador. | Em cada corner, C250 aprovado, 18 operações, 72 bits de leitura, seis escritas com readback, quatro linhas, retenção, controles internos e ownership aceitos. Uma mudança de geometria exige nova verificação física. |
| P5 · Caracterização e entrega | Congelar domínio PVT, slew, carga e tolerâncias. Danilo e André medem timing e potência/energia. Ícaro caracteriza SNM Hold/Read pós-layout. Leonardo gera Liberty das tabelas aceitas. | Mesma revisão de P4 em todas as medições, cobertura dos arcos e domínios declarados, estatísticas SNM, Liberty lida em STA e conferida contra SPICE, pacote reproduzido por outro integrante. Os critérios por medição constam na seção P5 abaixo. |

**Registro intermediário da campanha física v6 em 25/11.** TT e SS tinham completado os transientes de 370 ns com recibos e 319 modelos verificados por corner; FF e as análises ainda estavam pendentes naquele instante. O resultado posterior está nas decisões P3/P4 no início deste plano. [Recibo TT físico](../build/phase3/integrated_v6_idle_247p5/TT/simulation.json)

A distribuição e a restauração independente do pacote P1 podem avançar em paralelo. O fechamento em P5 cobre a geometria 4×8. As dimensões 8×8 e 32×8 continuam em P6, com a pendência da especificação registrada.

## Evidências para a revisão de P1 e P2

P1 pode avançar em paralelo à análise das ondas locais. Os caminhos de evidência abaixo partem de `../phase3_evidence_20261124/`, relativo à raiz de `projeto-sram`. O manifesto do snapshot cobre 1.807.007.816 bytes. Os runs derivados contêm links absolutos para esta máquina, inclusive para `waveform.dat`. Na restauração de P1, verificar os destinos e reproduzir as duas análises com o pacote extraído. [Inventário local](../../phase3_evidence_20261124/README.md)

| Evento | Observação reproduzida ou registrada | Teste discriminante e decisão |
|---|---|---|
| TT c2, escrita após idle | Bits 4/7 sem witness de carga. Nível correto antes e durante o host forte, gate DUT desabilitado, host habilitado e ausência de oposição sustentada. Uma amostra nativa de oposição ocorre exatamente em `48,0281608 ns`, no fechamento da habilitação do host. Suplemento `PASS_WITH_STATIC_PAYLOAD_WITNESS`, bruto inconclusivo. | Homologar interpretação de transiente de fechamento e witness estático. Controlar payload com e sem transição, ausência intencional do host e contenção persistente, conservando os limiares. |
| FF c2, escrita após idle | Bits 1/2/4/7 sem witness de carga, no nível correto desde antes do host. Oposição host/DUT aparece em **uma amostra por bit**, no mesmo fechamento de `48,0281608 ns`, com gate DUT desabilitado e sem oposição sustentada. O suplemento diagnóstico aplica-se apenas a c2, enquanto o bruto segue inconclusivo. | Confrontar controles físicos de TT/SS/FF e homologar a mesma regra de idle→write antes de promover qualquer suplemento a aceite. |
| FF c10, leitura → escrita | Bits 1/2/3/4/5/7 sem witness de carga. Liberação da leitura verificada até cerca de `207,492813 ns`. Janela isolada entre `208,428161` e `208,522682 ns` com 14 amostras. Host conduz a partir de `208,527893 ns`. Há uma amostra de oposição no início do host forte por bit, seguida de DATA estático no nível esperado e sem oposição sustentada. A janela **anterior** não fica no trilho do novo payload. | Definir e validar regra específica de turnaround `read_to_write` com controles que discriminem liberação insuficiente, host desligado e contenção persistente. O witness estático após idle não satisfaz as precondições de c10. |
| SS c12, leitura → idle | **PASS na regressão integrada** com pedido de idle em **247,5 ns** (idem TT e FF). O histórico a 247 ns permanece inconclusivo, mesmo com passo de 5 ps, pois DATA6 tem 47,5 ps conservadores frente a 50 ps mínimos. | Registrar e aprovar o perfil de estímulo de 247,5 ns para o protocolo de P2 e preservar a classificação histórica a 247 ns. Caracterizar o setup público posteriormente. |

Os replays novos usam o perfil explícito da PEX `a1e812…`, com o mesmo GDS e binding verificados. O runner histórico preso a `12c41…` foi mantido e o adaptador de perfil reproduziu a análise com topologia de oito lanes, incluindo seleção de linha, captura, sense e recuperação existentes no histórico. Os controles sintéticos negativos do auditor cobrem gate desabilitado inválido, host ausente, contenção sustentada e ausência de carga, com **23 testes passando**. A campanha concluiu os sete controles físicos negativos descritos abaixo. [Comparação nova por lane](../build/phase3/integrated_audits_247p5/write_witness_comparison_detailed.json) · [Observação SS integrada](../build/phase3/integrated_observed_247p5/SS/analysis.json) · [Observação FF integrada](../build/phase3/integrated_observed_247p5/FF/analysis.json)

### Diagnóstico físico incremental para P2

Dois controles negativos de **FF c2**, simulados em fatias isoladas de 70 ns com ngspice 44.2, terminaram `COMPLETED`, retorno 0 e recibos/ondas/decks com SHA-256 conferidos. O preparador preservou a PEX, o binding e os 319 hashes dos modelos do replay FF de 370 ns e modificou somente a duração diagnóstica e a condição de falha declarada.

| Controle FF c2 | Witness em amostras nativas | SHA-256 da onda | Saída |
|---|---:|---|---|
| Host desligado durante a escrita | 25 amostras, **582,058 ps**, corrente de host abaixo de 50 µA | `6f5fa8059c8233b1de199e36ddb73fe4991a15c196e71c5e349863490e3a29df` | `build/phase3/diagnostics/physical_controls_20261124/FF_c2_no_host_70ns/` |
| Fonte de contenção de 300 Ω conectada ao lado DUT da sonda | 34 amostras, **809,188 ps**, correntes de host e macro opostas, ambas acima de 50 µA | `89e5ba7b4b9f29b017e5a560237f34c7e2f82695ecc0786a7c9a71da8c202d60` | `build/phase3/diagnostics/physical_controls_20261124/FF_c2_contention_dut_70ns/` |

O detector isolado identificou os dois defeitos com piso conservador de 50 ps. Uma verificação independente com `inspect_strong` do observador original, na mesma janela de 48,2–49,05 ns, confirmou que **nenhum desses defeitos recebe PASS**. Ambos recebem `INCONCLUSIVO` no observador original. Com host desligado, o campo `strong_host_on` é falso. Na contenção, a lane 4 registra `opposition_with_gate_off` e perde `quiet_suffix`. A distinção entre a detecção pelo controle especializado e o veredito do observador original está preservada em `observer_crosscheck_c2_20261125.json`. A primeira tentativa de contenção, conectada diretamente ao barramento e não ao lado DUT da sonda, foi **interrompida** com retorno −2 e está preservada em `FF_c2_contention_70ns/` como experimento descartado. [Verificador independente](../tools/phase3_review_physical_controls.py) · [Launcher de controle](../tools/phase3_bus_physical_controls.py)

**FF c10, leitura→escrita, auditoria suplementar de 25/11.** O novo verificador exigiu condução e liberação da sonda anterior, isolamento entre os drivers com 14 amostras, separação positiva conservadora de 1,029869 ns, desligamento da sonda fraca, host forte habilitado, gate da macro desabilitado, ausência de oposição sustentada e quietude em todas as lanes. Para os bits 1/2/3/4/5/7, sem witness de carga, DATA está no trilho esperado desde a primeira amostra de host forte até a subida de CLK, com **70 amostras e 1.472,107 ps** de estabilidade conservadora antes da subida, e permanece estável até o fim da janela de escrita. O resultado é `ELIGIBLE_FOR_PROTOCOL_REVIEW`, condicionado à homologação elétrica da regra específica de `read_to_write` e à conclusão dos controles físicos. O observador original segue `INCONCLUSIVO` em FF c10. O relatório é `build/phase3/integrated_audits_247p5/FF_c10_read_to_write_candidate_20261125.json`, com hashes de entradas e revalidação de imutabilidade. Os quatro testes direcionados às precondições passaram. [Auditor read-to-write](../tools/phase3_audit_read_to_write.py)

**Novos controles físicos de 25/11.** Três simulações de diagnóstico adicionais terminaram com ngspice 44.2, retorno 0, 319 modelos verificados na preparação, recibos SHA-256 e defeitos identificados pelo detector especializado. São fatias da PEX vinculada aos replays de 370 ns, com falha deliberada no estímulo.

| Corner e evento | Defeito injetado | Witness nativo conservador | SHA-256 da onda |
|---|---|---:|---|
| FF c10, 230 ns | Host forte desligado na escrita após leitura | 25 amostras, **597,747 ps**, corrente do host abaixo de 50 µA | `821a4387ebe407471dc2109aafadebd3bb503bf7649b1c558753a15f7cd2e070` |
| TT c2, 70 ns | Host forte desligado na escrita após idle | 24 amostras, **575,000 ps**, corrente do host abaixo de 50 µA | `3a559bc78280c13c464d5d2c038fdc2720fcf169c5a9611cbaa8cedf944ac66c` |
| TT c2, 70 ns | Fonte de contenção de 300 Ω no lado DUT, bit 4 | 34 amostras, **825,000 ps**, correntes opostas acima de 50 µA | `41d31f440390f6d12d36414c970511b84799f333b74b98cad6ef261b62fcb8dd` |

Recibos e ondas em `build/phase3/diagnostics/physical_controls_20261124/{FF_c10_no_host_230ns,TT_c2_no_host_70ns,TT_c2_contention_dut_70ns}/`. O confronto independente de **quatro controles c2** (host desligado e contenção no lado DUT em TT e FF) com `inspect_strong` retornou `INCONCLUSIVO` em todos, e nenhum recebeu `PASS`. Em host desligado, `strong_host_on=false` no bit 4; na contenção, `opposition_with_gate_off=true` e `quiet_suffix=false` no mesmo bit. O relatório `build/phase3/diagnostics/physical_controls_20261124/c2_observer_crosscheck_20261125.json` tem SHA-256 `8d35527a1e294ddd8b02a1a70bfa38538b136d0ca8e17f98eca7d2b7e0c44b55`. A consolidação posterior `p2_review_matrix_20261125_v3.json` também executou o confronto dos três controles FF c10 com o observador original, sem falso `PASS`.

**FF c10, liberação de leitura atrasada — CONCLUÍDO em 25/11.** O ngspice 44.2 terminou a fatia de 211 ns com retorno 0, sem erros. A injeção modificou apenas as fontes `V_OEb` e `V_WEb`, preservando `V_CSb`, o host e os demais estímulos da PEX vinculada ao replay FF. A macro continuou conduzindo na troca leitura→escrita e o detector registrou **26 amostras nativas de correntes opostas**, com **625,000 ps** conservadores, corrente do host de aproximadamente −0,488 mA e da macro de +0,488 mA, acima do limite de 50 µA. Resultado `negative_control_rejected=true`, `fault_detected=true`, `status=COMPLETED`. A verificação independente de hashes no container confirmou a onda SHA-256 `fcdbb41f38a294358e2409f59336549cf90be6d787575f2bcd06da47b6442550`, recibo `a27fdf0d7b992ad0f29f16d88651e78609ff9c491f8e7cd858ba864796133348`, manifesto `b8982bf0ad100367e24e780a665e97ddb7f5f2983a04d7732f7ca310a69f4dfe`, a origem de 370 ns e os **319 modelos**. Evidência em `build/phase3/diagnostics/physical_controls_20261124/FF_c10_delayed_release_211ns/`. O controle identifica a falha física injetada, sem homologar o suplemento do evento natural c10. O gerador e os auditores direcionados passaram **29/29 testes em unittest** após a conclusão.

**FF c10, host fraco indevidamente mantido — CONCLUÍDO em 25/11.** A fatia de 211 ns terminou `COMPLETED`, retorno 0 e sem erros, modificando somente a fonte `V_HOST_WEAK_EN`. O detector identificou **28 amostras** e **675,000 ps** conservadores de habilitação simultânea do host fraco e do host forte durante a transição leitura→escrita (`negative_control_rejected=true`). Esse testemunho verifica a violação da condição de exclusividade de habilitação. A corrente no ramo forte ficou abaixo de 1 µA na janela, portanto **não constitui prova de contenção elétrica por corrente**. O rehash independente no container confirmou os 319 modelos e a origem integral de 370 ns, onda SHA-256 `4712861d00be55bd24e7c62e74fd45b4c64736ca1bc7bc8b763a026ba07332f4`, recibo `8a7aeac0fc33a12f1426b64da8af9ed3dfc3c9f66aae0c46dd27d906c6f0a0cf` e manifesto `68f78d02f77eafb77d7298d67f786aa0619785de6c69d0a84819028d872bc8ff`. Evidência em `build/phase3/diagnostics/physical_controls_20261124/FF_c10_stuck_weak_211ns/`.

**Registro histórico da revisão anterior à decisão P2.** Os parágrafos e tabelas seguintes preservam resultados e pendências registrados antes da decisão técnica de 25/11. Para o estado vigente, usar o resumo no início, as decisões P2/P3/P4 e o `run_state.md` atualizado. A qualificação elétrica global continua `NOT_CHARACTERIZED` até concluir P5.

### Pacote P1 incremental — checkpoint local de 25/11

O empacotador `tools/phase3_package_incremental.py` validou os três recibos, as ondas e a matriz P2. A revisão v2 contém **295 arquivos** e **1.215.865.055 bytes** de conteúdo listado no manifesto. O SHA-256 do manifesto é `7940aea6718df74d074c59a2c89f4d05dba115bf893773cfad559f4905e4376a`. O arquivo local `../phase3_incremental_20261125_v2.tar.gz` tem SHA-256 `575fd9732cdd8aabb70194f34907c4c091fb77c92d4338cd1e9cbf2ebed5fa53`. A extração em `../phase3_verify_20261125_v2/phase3_incremental_20261125` e a verificação independente de todos os membros e links passaram. O pacote é um delta do snapshot preservado `../phase3_evidence_20261124/`, requer o PDK SKY130A e o ambiente EDA para reexecutar simulações. O teste de extração foi local; distribuição e restauração por outro membro ainda precisam ser registradas.

Para reproduzir a verificação offline, executar na raiz de `projeto-sram` com Python e NumPy. Cada execução cria um diretório de saída novo.

```bash
evidencia=../phase3_evidence_20261124
saida=$(mktemp -d)
python3 -m unittest discover -s tools -p 'test_phase3_audit_integrated_no_transition.py'
python3 tools/phase3_audit_integrated_no_transition.py   "$evidencia/derived_integrated/virtual_eight_TT_final" --output "$saida/TT.json"
python3 tools/phase3_compare_write_witness.py "$evidencia" --output "$saida/comparison.json"
python3 tools/phase3_compare_write_witness.py "$evidencia" \
  --replay-root build/phase3/integrated_replay_247p5 \
  --observed-root build/phase3/integrated_observed_247p5 \
  --output "$saida/integrated_247p5_comparison.json"
```

## P5 — quatro entregas e critérios de aceite

**Entrada da campanha.** Preparar bancadas, extratores e gerador durante P1–P4. Antes de medir valores finais, congelar o hash da PEX aprovada em P4 e a matriz de processo, VDD, temperatura, slew, carga, período e duty. Os 1,8 V, 27 °C, 20 ns, 50 ps e 5/10/20 fF do contrato são pontos iniciais propostos. Fixar limiares, tolerâncias e cobertura antes do piloto. Usar o launcher `./tools/sram-eda`, um worker e um diretório por execução. Medir custo e espaço do piloto para dimensionar a matriz. As execuções históricas de 370 ns levaram cerca de 28–30 minutos por corner. [Contrato de caracterização](phase3_characterization_contract.md) · [Protocolo da 4×8](../specs/sram_4x8_timing_contract.md)

1. **Timing — Danilo e André.** Medir `tACCESS` da subida de CLK até a **nova palavra inteira válida** e `tCLK_TO_DATA` da descida até DATA50, por bit e polaridade. Registrar também propagação interna até DOUT_RAW e margens na captura local. Varrer setup e hold de ADDR, CSb/OEb/WEb e DATA de escrita em relação à subida pública. Delimitar sucesso/falha e refinar a fronteira com leitura de retorno e verificação funcional. Para habilitação e desabilitação de DATA, excitar cada controle aplicável com READ_Q e controles vivos conhecidos, medir Z→0/1 e 0/1→Z com sonda de condução/liberação. **Aceite:** tabelas em ns/ps por arco, polaridade, PVT, slew e carga, com formas de onda e cobertura. Gerar transições dirigidas para os arcos obrigatórios que não comutaram. Registrar casos estáveis e fronteiras não delimitadas explicitamente.
2. **Potência — Danilo.** Medir `P_STATIC` com clock parado, estado armazenado conhecido e corrente estabilizada. Medir `P_IDLE` com clock ativo e sem acesso, declarando frequência. Integrar a potência fornecida à macro, `−V(VDD) × I(VDD_SRC)`, em ciclos completos de leitura e escrita após inicialização. Excluir fontes de host/sonda da soma. Declarar padrões, transições, carga, janela, pré-carga, baseline e eventual subtração. **Aceite:** potência estática e idle em W ou submúltiplos, energia em J/leitura e J/escrita, potência média igual a energia/duração na mesma janela, rastreável às correntes e operações válidas. Distinguir energia total de ciclo e a parcela interna usada na Liberty.
3. **SNM Hold e Read — Ícaro, revisão de Danilo.** Além da auditoria histórica esquemática de 200 Hold/206 Read, o piloto com MOS extraídos da v6 já registra **240 Hold e 240 Read válidas** em `tt_mm` a 1,8 V/27 °C, com mismatch local, e seis pontos nominais TT/SS/FF. O recorte linha 0/bit 0 usa terminais locais fixados, sem RC distribuído nem periféricos. Revisar o método, as condições de WL/BL/BLB, o modelo de variação e a representatividade do recorte no domínio pós-layout aprovado. Conferir as duas curvas e os dois lóbulos da butterfly, reportando a menor margem por amostra. Reaproveitar as VTCs no domínio em que foram medidas e completar a cobertura pós-layout conforme aceite do método e do domínio. **Aceite:** Hold e Read identificados por circuito, PVT/modelo e seed, N válido ≥200 por modo na campanha MC declarada, lista de tentativas inválidas, distribuição, mínimo, média e dispersão em mV. [Auditoria das amostras](../../phase3_evidence_20261124/build/phase3/snm_endpoints_final_20261120/audit.json)
4. **Liberty — Leonardo, revisão de Danilo e Ícaro.** Implementar o gerador a partir das tabelas aceitas de timing e potência. Emitir uma vista por condição caracterizada, com pinos e barramentos coerentes com LEF/Verilog, DATA bidirecional, condição de tri-state, arcos de leitura, enable/disable, setup/hold e grupos de potência compatíveis com o método medido. Associar cada entrada ao run, unidades, índices e revisão física. O relatório SNM acompanha a biblioteca. **Aceite:** regeneração determinística, leitura em consumidor Liberty/STA, inspeção dos arcos condicionais e comparação com SPICE em pontos da grade e pontos intermediários independentes, dentro da tolerância definida antes da validação. Um arco obrigatório sem medição mantém a entrega aberta.

**Fechamento de P5.** Implementar o perfil de caracterização no runner com verificação de função, controles, ownership e cobertura das medidas. Consolidar `metrics.csv`, VTCs/estatísticas, tabelas Liberty e relatório com hashes de geometria, PDK/modelos, decks, ferramentas e ondas. Um segundo integrante deve conseguir regenerar as tabelas e a biblioteca e conferir pontos representativos. Registrar o aceite das quatro entregas sobre a mesma revisão, no domínio declarado. O relatório deve identificar separadamente o requisito dimensional de P6.

---

<details>
<summary>Histórico anterior a esta revisão — numeração legada P0–P10/D1</summary>

Data: 24/11/2026. Base auditada nesta retomada: `integration/phase3-danilo-ss`, HEAD `486f689b00a63badf4c4b58518711bec225d1eb9`, worktree inicialmente limpo e alinhado ao ref local `origin/integration/phase3-danilo-ss`. O remoto não foi consultado nesta revisão. Plano proposto; não representa aprovação da equipe nem execução das etapas futuras.

### Registro de execução — atualização 24/11

- **P0 concluído:** snapshot integral em `/home/danilo_cunha/projetos/ueletronica/phase3_evidence_20261124`; manifesto revalidado por SHA-256 em 2.717 arquivos / 1.807.007.816 bytes, zero divergências. O `run_state.md` de Phase 1 foi preservado em `metadata/run_state_phase1_20261007.md`; o registro corrente tem run_id `memory-ip_20261124_130441`, `IN_PROGRESS`, sem signoff.
- **P0, delta de fonte:** além do snapshot `build/phase3`, foram preservados os 126 arquivos modificados/não rastreados do checkout histórico; 126/126 foram comparados por SHA-256. O README e os manifestos estão em `phase3_evidence_20261124/README.md` e `phase3_evidence_20261124/metadata/`.
- **P1, classificação (COMPLETO):** replays finais derivados e imutáveis do candidato virtual TT/SS passaram `classification_gate`, `lane_coverage_gate` (9 leituras × 8 bits), `receipt_integrity_gate` e `p1_replay_gate`. Baseline SS v6 também passou: 27 StrongARM PEX + 45 nativos, oito bits únicos por leitura, recibo íntegro. Recibos finais: `derived_integrated/virtual_eight_TT_final/topology_classification.json`, `derived_integrated/virtual_eight_SS_final/topology_classification.json` e `derived_integrated/v6_baseline_SS_final/topology_classification.json`. Os três observers brutos continuam `INCONCLUSIVO` por ownership.
- **P1, suplemento TT:** o auditor preservou o resultado bruto e produziu `PASS_WITH_STATIC_PAYLOAD_WITNESS` somente para c2 bits 4/7 em `derived_integrated/virtual_eight_TT_final/static_payload_witness.json`, com `qualification=NOT_CHARACTERIZED`. É evidência diagnóstica, não fechamento de ownership. O auditor exige `--output` fora do run de entrada, valida recibos/hashes/cobertura e registra hashes dos artefatos de entrada inalterados. 13 regressões locais passaram.
- **P2, SS (INCONCLUSIVO):** candidato e baseline têm a mesma lacuna c12 `read_to_idle`, bit 6, registrada nos recibos finais SS acima. O gate de condução efetivo é 50 ps; os 100 ps são apenas diagnóstico de estresse. Candidate SS mede 57,6 ps no bit0, 80,8 ps nos bits2/4, ≥227 ps nos bits1/3/5/7; baseline mede 64,7 ps no bit0, 87,8 ps nos bits2/4 e ≥234 ps nos bits1/3/5/7. Só o bit6 não tem janela qualificável em ambos. Na onda candidate SS, DATA6 sobe de 0 para 0,951 V em 241,5–242,5 ns com pico weak-host de 1,717 mA; sobe a 1,799 V em 242,5–244 ns enquanto weak-host e DUT conduzem em sentidos opostos até 0,856 mA; em 244–245,5 ns fica em 1,799 V com ambos os ramos abaixo de ~1,5 µA. Isso é drive/corrente antes de restore e possível contention, não prova de ownership correto após restore nem de que a sobreposição seja permitida. O witness iniciado em 244 ns não encontra 50 ps antes da borda de 247 ns. Release é verificada até 247,653 ns em todas as lanes, mas `drive_verified=false`. A causa exige teste controlado.
- **P2, replay de alta resolução — 24/11 (INCONCLUSIVO):** o mesmo fixture candidato SS de 370 ns foi reexecutado com PEX, modelo, estímulos e guard de 1,5 ns preservados; passo máximo nativo de 10 ps e somente vetores de observação necessários. ngspice 44.2 terminou com código 0; 38.241 amostras, passo máximo observado 10,000 ps. Sete lanes atendem ao witness de 50 ps; o bit6 não. A região contínua interpolada do bit6 é 51,677 ps (246,948323–247 ns), mas o primeiro ponto nativo é 246,954950 ns, deixando apenas 45,050 ps conservadores até a borda de controle. Release passa nas oito lanes até 247,655195 ns. Isso mostra uma janela de drive extremamente curta, sem qualificar o gate; P2 permanece aberto e nenhuma regra foi relaxada. O replay, deck, log e onda estão preservados em `phase3_evidence_20261124/build/phase3/diagnostics/c12_highres_candidate_ss_20261124/`.
- **P3, replay integrado FF — 24/11 (PARCIAL):** o fixture candidato virtual de 18 ciclos completou 370 ns em ngspice 44.2 sobre o envelope RC da PEX v6 `a1e812…`; todas as 18 operações funcionais passam. O observer de ownership continua `INCONCLUSIVO` em c2 (`write`) e c10 (`read_to_write`); c12 `read_to_idle` passa em FF. O runner legado recusou a preparação antes de simular porque está preso a outro PEX (`12c41…`); a execução direta e a análise vinculadas à PEX correta estão documentadas no manifesto. Evidência em `phase3_evidence_20261124/build/phase3/diagnostics/strongarm_eight_integrated_ff_20261124/`. Isso não fecha P3 entre corners nem a qualificação elétrica.
- **Limite do ambiente na auditoria inicial:** a busca direta do executável não encontrou `ngspice` no PATH então configurado. Nesta retomada, o launcher adicionou `/opt/*/bin`, validou o container/PDK e encontrou ngspice 44.2. Os resultados anteriores à recuperação são reanálises; os dois novos transientes SS/FF estão identificados acima.

### Auditoria offline inicial — 24/11

- **Auditoria offline concluída antes da recuperação EDA:** branch confirmada em `integration/phase3-danilo-ss`, HEAD `4395e2ae`, quatro commits locais à frente de `origin/integration/phase3-danilo-ss`, worktree limpo antes destas atualizações de documentação. `memory/memory-ip/knowledge.md` não existe. No host há Python 3.12.3, sem executáveis EDA no PATH.
- **Recuperação do simulador concluída sem reinstalação:** a inspeção encontrou `sram-xschem` parado, imagem `isaiassh/unic-cass-tools:1.1.0` e montagem correta deste checkout em `/work`. `./tools/sram-eda --check` iniciou o container e passou: ngspice 44.2, Magic 8.3.613, Netgen 1.5.293, Icarus 13.0, Yosys 0.44, OpenROAD, Xschem, Python com gdstk 0.9.62/NumPy 1.26.4 e arquivos SKY130A requeridos presentes. O container permanece iniciado. Naquele ponto da auditoria não houve simulação; os replays SS de alta resolução e FF descritos acima foram executados depois. KLayout/OpenSTA não foram incluídos no check e não estão confirmados.
- **Próxima recuperação/uso:** executar comandos EDA pelo `./tools/sram-eda`, que valida o bind mount, configura `PDK_ROOT=/opt/pdks`, `PDK=sky130A` e injeta `/opt/*/bin` no PATH. Não há justificativa para reconstruir a imagem nem instalar ngspice paralelo. Antes de simular, preparar fixture controlada, confirmar probes/estímulos e reservar diretório de saída rastreável.
- **SNM reconciliado nesta revisão:** os `summary.json` históricos contêm Hold 200 válidas/200 tentativas e Read 200 válidas/206 tentativas, com seis erros e plano de 220 seeds. O arquivo posterior `snm_endpoints_final_20261120/audit.json` registra **Hold 200 e Read 206 válidas**, sem novas simulações: corrigiu o tratamento dos extremos das VTCs das seeds Read 30005, 30021, 30053, 30090, 30148 e 30192. O mínimo de 200 já está atendido nesse piloto; 220 é o planejamento da campanha, não o mínimo da especificação. Não repetir 406 seeds nem executar as 34 restantes automaticamente. A auditoria declara `tt_mm`, mismatch local ativo e processo global desativado, a 1,8 V/27 °C, em bitcell esquemática. Persistem homologação de método/domínio e definição da evidência pós-layout exigida. Preservar os resumos originais, a auditoria derivada e a ligação por hashes; ainda não é qualificação final.
- **Liberty existente não é final:** `build/phase3/danilo_ss_ff2_spaced_route/macro_interface.lib` declara `phase2_uncharacterized_interface` e contém interface/pinos sem tabelas de timing/potência. Pode servir para auditoria estática de nomes/unidades; não satisfaz P9 e não deve ser promovida. O contrato `docs/phase3_characterization_contract.md` confirma que falta implementar gerador `.lib`, lookup tables, sweeps de setup/hold, extração de waveform e validação sintática/contra SPICE.
- **Dimensões:** a especificação §§20–21 exige caracterização pelo menos em 8×8 e 32×8 e prevê geração nas profundidades 4/8/16/32. O handoff confirma geração física, DRC/LVS/PEX e caracterização de 8×8/32×8 pendentes. A aceitação de nomes de configuração pelo contrato/infraestrutura não representa existência de circuitos físicos. Para fechar integralmente, gerar as duas dimensões, validar vistas/DRC/LVS/PEX e caracterizar o escopo exigido; alternativa é obter e registrar alteração formal de escopo. Nenhuma exceção foi aprovada.
- **Pode avançar sem simulador:** revisar requisitos e domínio elétrico pendente; auditar manifests/hashes e cobertura dos dados preservados; revisar seeds/invalids SNM e fazer análise estatística offline; auditar interface e preparar/testar estaticamente o gerador Liberty sem publicar valores; preparar o fixture e critérios/controles negativos do teste c12. Essas ações não aprovam ownership, desempenho, SNM final ou Liberty.
- **Dependências não concluídas:** revisar com a equipe se o protocolo/intervalo pode oferecer witness conservador ≥50 ps e executar teste controlado correspondente; não reduzir o piso. Depois, fechar comparação virtual e selecionar formalmente arquitetura; fechar geometria final e PEX; repetir C250/integrado TT/SS/FF no PEX escolhido; caracterizar acesso, tDIS, setup/hold e potência/energia; completar/homologar SNM; gerar e validar Liberty; gerar/qualificar 8×8 e 32×8 ou aprovar formalmente mudança de escopo; revisão cruzada e pacote reproduzível. O container/PDK está validado, mas P2 segue inconclusivo e `signoff_achieved=false`.

## 1. Conclusão da análise

A Fase 3 está em fechamento funcional experimental. A infraestrutura, a recuperação dos checkpoints e uma macro física v6 estão disponíveis. A comparação virtual de oito StrongARM passou C250 nos três corners; em FF, o replay integrado passa funcionalmente nas 18 operações, mas dois eventos de ownership permanecem inconclusivos. Em SS, c12/bit6 ainda não alcança o witness conservador. Ainda faltam aceite integrado completo entre corners, escolha e congelamento da geometria final, caracterização elétrica, SNM homologado, Liberty validada e entrega reproduzível.

Oito StrongARM virtuais não constituem oito células físicas extraídas: cinco núcleos e seus buffers foram acrescentados sobre as rotas RC da v6. Portanto os resultados não autorizam transferir timing, potência ou DRC/LVS da v6 para uma nova geometria.

## 2. Fontes, alcance e inventário

Foram confrontados a especificação técnica (§§19–21), o plano operacional da Fase 3, o contrato de caracterização, o handoff de 22/11, a auditoria de oito StrongARM, os scripts novos e os recibos/análises TT/SS/baseline. A revisão do plano conferiu documentos, código do runner e relatórios persistidos, incluindo o diagnóstico FF e a auditoria final SNM. Os transientes SS/FF são resultados da rodada anterior; nesta revisão não foram executadas simulações, DRC/LVS nem campanhas SNM.

Fontes versionadas:

- [Especificação técnica](../specs/technical_specification.md).
- [Plano original e responsabilidades atualizadas em 13/11](phase3_plan_to_20261123.md).
- [Contrato de caracterização](phase3_characterization_contract.md).
- [Contrato temporal](../specs/sram_4x8_timing_contract.md).
- [Handoff técnico e matriz de 22 requisitos](phase3_handoff_equipe_20261122.md).
- [Guia de recuperação](phase3_transfer_quickstart.md).
- [Auditoria experimental recente](phase3_auditoria_virtual_oito_strongarm_20261123.md).

Os dados originais continuam em `/tmp/phase3-v6-handoff-20261122/historical-checkout/build/phase3/` e sua cópia persistente, validada por manifesto, está em `/home/danilo_cunha/projetos/ueletronica/phase3_evidence_20261124/build/phase3/`. Os diagnósticos novos têm manifestos próprios sob `diagnostics/`; o manifesto P0 descreve o snapshot original e não deve ser tratado como inventário atualizado desses acréscimos. A cópia local persistente não comprova distribuição dos novos artefatos à equipe. Preparar pacote incremental e verificar recuperação independente em P10.

| Frente | Evidência disponível | Limite ou pendência |
|---|---|---|
| Infraestrutura | Runner, contratos, validação nominal histórica e recibos | PASS de infraestrutura não qualifica a SRAM pós-layout |
| Histórico A/B/B′/C | Diagnósticos RC, clock, sense, barramento e SNM documentados | Não combinar métricas de variantes diferentes numa caracterização final |
| v6 física: 3 StrongARM | Handoff registra DRC=0, LVS único, PEX selado e C250 TT/SS/FF PASS | Regressão completa da geometria escolhida ainda necessária |
| Oito StrongARM virtuais, C250 | TT/SS/FF: qualification PASS | TT válido está em `strongarm_eight_virtual_20261123_retry1_analysis/TT`; o `retry1/TT` original contém análise inconclusiva. Preservar a ligação entre onda original e mapa corrigido |
| Integrado virtual TT | Reanálise derivada: topologia 72/72 StrongARM PEX; recibo 370 ns/319 hashes; dados 18/18 | Observer bruto INCONCLUSIVO no write c2, bits 4/7; suplemento externo é diagnóstico, não ownership/signoff |
| Integrado virtual SS | Reanálise derivada: topologia 72/72 StrongARM PEX; recibo 370 ns/319 hashes; dados 18/18 | INCONCLUSIVO no read→idle c12, bit 6; drive witness ausente |
| Controle v6 integrado SS | Topologia derivada passou: 27 StrongARM PEX + 45 nativos; recibo e cobertura PASS | Observer bruto ainda INCONCLUSIVO em c12/bit 6; a classificação de topologia não fecha ownership |
| Integrado virtual FF | Replay diagnóstico concluído em PEX identificado; waveform e manifestos verificados | Funcional 18/18 PASS; ownership inconclusivo em c2 write e c10 read→write; c12 passa apenas em FF; controles internos não avaliados pelo analisador diagnóstico. Não fecha o gate comparável TT/SS/FF nem signoff |
| Timing e potência finais | Medidas exploratórias/históricas em C e margens internas | Setup, hold, acesso, desabilitação, energia, leakage e domínio final não homologados |
| SNM | Auditoria final confere Hold 200/Read 206 válidas; piloto esquemático `tt_mm` | Homologar método, domínio e recorte pós-layout; mismatch local não cobre processo global |
| Liberty | Interface/infraestrutura histórica disponível | Geração a partir de tabelas qualificadas e validação ainda pendentes |
| 8×8 / 32×8 | Requisitos explícitos na especificação | Geração física e caracterização dessas dimensões pendentes; dependência da Fase 4 |

TT/SS/FF dos experimentos recentes usam o ponto nominal de tensão/temperatura e carga da fixture. Três corners de processo nesse ponto não representam toda uma grade PVT, slew e carga.

## 3. Correções necessárias na interpretação dos resultados

1. **Topologia por variante.** TT/SS candidatos passam 72/72 lanes StrongARM PEX. O gate baseline corrigido espera 3 lanes StrongARM PEX e 5 nativas por leitura; o replay derivado passou 27/45 em nove leituras, com recibo e cobertura PASS.
2. **Suplemento estático.** O auditor foi endurecido para comprovar duração/recibo/SHA-256, 18 ciclos únicos, 8 lanes cobertas, condições de isolamento e janela mínima com amostras. A saída é obrigatoriamente externa ao run de entrada. O suplemento aceita somente c2 bits 4/7 sem transição e mantém o raw inconclusivo; seus 13 testes cobrem hash divergente, recibo falho, ciclos incompletos/duplicados, overlap e janelas insuficientes.
3. **Ownership SS não resolvido.** Candidato e baseline repetem c12 bit 6. O gate `drive_verified` usa `WITNESS_NS=50 ps`; 100 ps é apenas diagnóstico. Bits 0/2/4 têm 57,6/80,8/80,8 ps e passam o gate; bits 1/3/5/7 também. Bit 6 não tem condução qualificável. A repetição baseline mostra que o gap não é exclusivo do ECO virtual, mas não identifica se falta estímulo/observabilidade ou drive elétrico.
4. **Rastreabilidade.** Distinguir snapshot original, reanálises derivadas e saída do suplemento. Os runs permanecem ligados aos hashes de waveform/modelos; não alterar os resultados brutos. O container EDA foi verificado e ngspice 44.2 executou o replay candidato SS de alta resolução e o integrado FF. O runner legado SS recusou o PEX FF por divergência de hash; o diagnóstico FF foi executado diretamente com proveniência explícita, sem alterar nem mascarar o PEX.

Esses pontos foram identificados por inspeção de fonte/recibos e devem ser resolvidos antes de promover o suplemento a critério de aceite.

## 4. Sequência de execução e gates

Responsáveis abaixo seguem a distribuição operacional de 13/11; representam encaminhamento proposto, não disponibilidade confirmada. Danilo: RC/timing/potência. André: leitura/sense/barramento. Leonardo: infraestrutura/integração/Liberty. Ícaro: SNM/Monte Carlo.

| Etapa | Ação e entregável | Responsável proposto | Dependência | Critério para avançar |
|---|---|---|---|---|
| P0 — Preservar evidência | **Concluído:** cópia integral, manifesto SHA-256 e proveniência; run_state Phase 1 arquivado e novo run_state Fase 3 iniciado | Danilo | Concluído | 2.717 arquivos / 1.807.007.816 bytes rehashados; zero divergências |
| P1 — Corrigir observadores | **COMPLETO:** topologia parametrizada, três replays finais, suplemento conservador e 13 testes | Leonardo + André; revisão Danilo | P0 | Gates de topologia, cobertura e recibo PASS nos três runs; resultado bruto permanece preservado |
| P2 — Resolver ownership | **INCONCLUSIVO:** SS c12/bit6 permanece em 45,050 ps conservadores; TT c2/bits4/7 depende de witness estático homologado; FF c2/c10 exige diagnóstico por lane | André + Danilo; revisão Leonardo | P1 | Revisar metodologia/intervalo e rodar contraste controlado com critério pré-aprovado; manter piso de 50 ps; não inferir PASS |
| P3 — Completar comparação virtual | **PARCIAL:** FF tem 18/18 operações, mas ownership e controles completos pendentes; integrar perfil por PEX/corner e comparar candidato/v6 no mesmo protocolo | Danilo | P2 | Nove palavras/72 bits, seis escritas com readback, quatro linhas, retenção e ownership aprovados em TT/SS/FF sobre PEX identificada |
| P4 — Escolher arquitetura | Registrar decisão v6 híbrida versus oito StrongARM, custos físicos, carga/clock, margens, risco e fallback | Equipe; André e Danilo apresentam evidências | P3 | Variante escolhida e escopo aprovados; nenhuma seleção automática baseada só no C250 |
| P5 — Fechar geometria | Se oito: gerar cinco novas células/rotas, revisar clock/rails, obter GDS/LEF/netlist, DRC/LVS/PEX. Se v6: validar identidade da geometria já qualificada | Danilo + André; integração Leonardo | P4 | DRC zero, LVS único com parâmetros, PEX distribuído auditado e vistas coerentes por hash |
| P6 — Qualificar candidata física | Repetir C250 e integrado completo com PEX final e grade funcional aprovada; revisar modelo Verilog/protocolo | Danilo + André | P5 | Aceite funcional e ownership completos da mesma geometria em todo domínio declarado |
| P7 — Caracterizar eletricamente | Gerar tabelas de acesso, clock→DATA quando aplicável, tDIS/Hi-Z, setup/hold, energia e potência estática/dinâmica | Danilo; revisão André | P6 + domínio congelado | Matrizes rastreáveis por PVT/slew/carga, limites e unidades claros, nenhuma célula inválida convertida em número |
| P8 — Homologar SNM | Revisar VTCs e extração hold/read; seeds, modelos, N≥200 conforme escopo, estatística e amostras inválidas; complementar se necessário | Ícaro; revisão Danilo | Método pode andar em paralelo; domínio final depende P4–P6 | Método e resultados aprovados; distinguir mismatch, processo, pre-layout e pós-layout; não inferir yield da macro |
| P9 — Gerar e validar Liberty | Consumir tabelas aprovadas, gerar arcos condicionais e tri-state, constraints e potência; validar leitura e comparar pontos com SPICE | Leonardo; revisão Ícaro/Danilo | P7 e domínio aprovado | Biblioteca reproduzível, unidades/pinos/arcos corretos e concordância em tolerância definida antes da comparação |
| D1 — Atender dimensões exigidas | **PENDENTE:** definir decoder maior; gerar 8×8/32×8, DRC/LVS/PEX, validar e caracterizar cada macro; registrar dependência da Fase 4 | Leonardo + Danilo + André; SNM Ícaro | Decisão de escopo e P4; aplicar P5–P9 por configuração | Resultados próprios nas duas dimensões ou alteração formal de escopo; nunca escalar tabelas 4×8 |
| P10 — Entregar e revisar | Relatório final, vistas, dados, release e reprodução independente | Leonardo + equipe | P6–P9 e D1 resolvido | Revisão cruzada registrada, pacote recuperável por outro membro e requisitos completos ou exceções explicitamente aprovadas |

Caminho crítico do 4×8: P0 → P1 → P2 → P3 → P4 → P5 → P6 → P7 → P9 → P10. P8 também condiciona P10. Para o fechamento integral, D1 exige o fluxo físico/elétrico por dimensão e converge em P10; não é apenas uma decisão administrativa ao fim. Definição do domínio, preparação do gerador Liberty e revisão SNM podem avançar em paralelo.

### 4.1 Rastreabilidade dos 22 requisitos do handoff

A numeração abaixo é a da Parte H do handoff de 22/11. O estado é atualizado por esta revisão; o handoff permanece histórico.

| Requisitos do handoff | Etapas deste plano | Entrega que ainda falta |
|---|---|---|
| 1 — Sense definitivo | P3–P4 | Comparação pareada, custos/cargas/margens e decisão de arquitetura |
| 2–5 — Integração, DRC, LVS, PEX | P5, D1 | Identidade da geometria escolhida e provas físicas correspondentes |
| 6–8 — PVT funcional, integrado, barramento | P2–P3, P6 | Todos os checks, inclusive controles internos e ownership, nos três corners |
| 9–12 — Acesso, desabilitação, setup, hold | P7 | Matrizes por arco/pino/transição, busca de fronteiras e limites declarados |
| 13–15 — Potência estática, dinâmica, energia | P7 | Medição na alimentação da macro, estado/atividade/janela e baseline explícitos |
| 16–17 — SNM e Monte Carlo | P8 | Homologação do piloto e complemento físico/domínio conforme requisito aprovado |
| 18 — Slew e carga | P7 | Grade e tolerâncias congeladas; cobertura e pontos-limite auditáveis |
| 19–20 — Geração e validação Liberty | P9 | Gerador automático, tabelas reais, parser consumidor e comparação SPICE |
| 21 — Configurações adicionais | D1 | 8×8/32×8 caracterizadas; rastrear geração 4/8/16/32 ao marco do compilador |
| 22 — Documentação e entrega | P10 | Relatório, fontes, vistas, pacote incremental e reprodução por outro membro |

### 4.2 Decisões necessárias antes das campanhas finais

Registrar responsável, decisão, justificativa, data e documento de aceite para: (a) arquitetura v6/oito StrongARM e prioridade robustez/desempenho/potência/área; (b) temperatura nominal e domínio PVT/slew/carga; (c) método de witness e tratamento de payload estático; (d) recorte SNM esquemático/pós-layout e cobertura de variação; (e) integração de 8×8/32×8 ao calendário e estratégia dos decoders maiores. A especificação deixa temperatura, prioridade de otimização e decoder maior em aberto. Não inventar valores de aprovação nem considerar o plano uma ratificação.

A preparação dos scripts, fixtures, tabelas de cobertura e propostas pode avançar já. Uma aprovação técnica pendente impede a promoção a resultado qualificado, não a investigação documentada dentro do escopo existente.

## 5. Trabalho imediato para o bloqueio de ownership

1. **Concluído:** reprocessar ondas existentes e verificar hashes/cobertura antes do novo transiente.
2. **Concluído:** replay candidato SS completo, com PEX, estímulos e guard preservados e passo máximo de 10 ps. O waveform e os manifests foram verificados e arquivados.
3. **Concluído:** o observer inalterado aplicou 50 ps e três amostras nativas. Sete lanes passam, a release passa em todas e o bit6 permanece inconclusivo.
4. **Resultado:** no bit6 a região elétrica interpolada satisfaz os limiares por 51,677 ps, mas o primeiro ponto nativo deixa 45,050 ps conservadores antes da borda de 247 ns. Em 247 ns, DATA6=1,488 V, TE_B=0,0878 V, corrente do probe weak=+312,3 µA e corrente DUT=−372,9 µA. Há condução concorrente no fim da janela; o observer não a aprova como witness mínimo. A onda não permite concluir se o intervalo prático atende ao protocolo sem revisão da regra/temporização.
5. **Próximo passo de metodologia:** acordar um intervalo de witness/protocolo que preserve o piso conservador de 50 ps, então executar contraste controlado e comparar baseline/candidato se necessário. Não alterar o critério depois de ver o resultado e não usar atraso artificial como prova de conformidade do fixture original.
6. Incluir/confirmar controles negativos: contenção deliberada e driver sem condução devem reprovar; nenhuma redução de limiar deve ser escolhida apenas para obter PASS.
7. Homologar a regra de TT para payload estático, preservando o resultado bruto e justificando todas as condições de aplicação. Repetir o integrado com critérios aprovados antes do aceite final.

### 5.1 Fila executável de diagnóstico e infraestrutura

| Ordem / vínculo | Trabalho concreto | Saída e condição de conclusão |
|---|---|---|
| 1 / P2 | Comparar no FF c2 e c10 as lanes, controles de host, DATA, TE_B e correntes com TT/SS; localizar o primeiro witness ausente | Relatório por evento/bit com tempos e motivo. Não assumir que a regra de payload estático TT se aplica ao FF |
| 2 / P2 | Preparar hipótese discriminante para SS c12: resolução temporal versus estímulo/drive; especificar variável alterada, baseline, observações e limiares antes de rodar | Fixture diagnóstica e critérios versionados; manter 50 ps/três amostras e separar resultado no protocolo original de resultado com estímulo alterado. Refinamento temporal só com hipótese de convergência e orçamento, sem busca cega por PASS |
| 3 / P2 | Demonstrar que contenção deliberada e ausência de drive reprovam; revisar witness de payload estático | Controles negativos e positivos com classificação esperada; supplement não promove automaticamente o raw |
| 4 / P3 | Resolver incompatibilidade entre preparador e runner: PEX preparada `a1e812…`, runner legado `12c41…` | Perfil explícito por variante/corner, identidade GDS/PEX/binding/modelos e topologia; rejeitar troca indevida de PEX. Não remover simplesmente a checagem nem substituir hashes esperados para passar |
| 5 / P3 | Integrar no perfil FF os controles omitidos pelo diagnóstico: WL/pré-carga/escrita/sense, captura local e recuperação | Cobertura esperada por categoria/bit/ciclo, relatório de controles e integridade de recibos. Reanalisar a onda existente se contiver todos os vetores; simular apenas o que faltar |
| 6 / P3 | Consolidar TT/SS/FF do candidato e comparação v6 exigida pela decisão, sob protocolo e ferramentas identificados | Matriz por variante/corner com função, ownership, controles, topologia e recibo; nenhum check ausente ou inconclusivo tratado como PASS |

P1 concluído cobre as correções e replays documentados. Qualquer novo perfil ou observador nos passos acima exige sua própria verificação; o PASS histórico de P1 não cobre automaticamente FF nem os controles negativos futuros.

## 6. Domínio elétrico e critérios de caracterização

Antes das matrizes, registrar valores numéricos aprovados para tensão, temperatura, slew, carga, período/duty, guardas, limiares, estado inicial e tolerâncias. As cargas 5/10/20 fF são propostas históricas; não tratar uma proposta como domínio homologado. Respeitar os limites do PDK e os contratos de pinos.

- Acesso: da borda pública contratada até a palavra nova inteira correta e estável. Releituras sem transição não fornecem atraso zero.
- tDIS: medir liberação sustentada por CSb/OEb/WEb e polaridade, com witness de Hi-Z.
- Setup/hold: buscar fronteiras por entrada capturada e operação; conferir armazenamento/readback e ownership, não só um nó interno. Refinar a fronteira com tolerância definida.
- Potência estática: clock parado, estado conhecido, repouso suficiente e fonte explicitada.
- Energia/dinâmica: integrar V×I em janelas de operação comparáveis, declarar contribuição de clock/pré-carga/carga e tratar leakage separadamente.
- SNM: método e população adequados ao requisito; conservar seeds ruins e falhas de extração, sem seleção das amostras favoráveis.
- Liberty: usar apenas a geometria e o domínio qualificados; validar semântica da memória e barramento bidirecional, condicionamento dos arcos, interpolação e coerência com o modelo funcional.

### 6.1 Implementação necessária para caracterização reproduzível

O contrato é infraestrutura preparada, não implementação completa de P7/P9. `tools/phase3/runner.py` mantém `sram_characterized=False`; `tools/phase3/functional_a.py:characterization_status` agrega `NOT_CHARACTERIZED` por ausência de qualificação B. Essa proteção precisa de uma implementação explícita do novo perfil e critérios aprovados, com compatibilidade dos perfis históricos; não basta trocar um booleano ou aceitar código de saída zero.

| Entrega de software | Responsável proposto | Aceite |
|---|---|---|
| Preparador paramétrico PVT/slew/carga | Leonardo + Danilo | Cada parâmetro aplicado a modelos, fontes, estímulos e cargas; netlist e dependências pinadas; recusar corner/PEX incompatível |
| Extrator de métricas e busca setup/hold | Danilo; revisão André | Arcos e polaridades definidos, waveforms finitas/completas, fronteiras delimitadas, refinamento/tolerância e casos sem transição ou censurados preservados |
| Perfil de qualificação B e agregador | Leonardo; revisão Danilo/André | Função, controles, ownership, cobertura e medidas aprovados independentemente; ausência, FAIL, ERROR e INCONCLUSIVO nunca promovidos; regressões preservam os perfis legados |
| Consolidador de tabelas | Danilo + Leonardo | CSV/JSON e manifestos rastreáveis por configuração, geometria, corner, VDD, temperatura, slew, carga, arco e polaridade; cobertura exigida sem lacunas ocultas |
| Gerador Liberty simplificada | Leonardo; revisão Ícaro/Danilo | Gerar automaticamente apenas a partir de tabelas aprovadas; validar unidades, pinos, índices, semântica de memória, enable/tri-state e condicionamento de arcos |
| Validador consumidor e comparação SPICE | Leonardo + Danilo | Ferramenta/versão consumidoras verificadas, leitura e arcos inspecionados; comparar pontos de tabela e pontos intermediários com tolerância definida previamente |

Para mudanças nesses scripts, incluir regressões de integridade/corner/troca de PEX, medidas ausentes, cobertura insuficiente e interpolação; executar os testes relevantes e o preflight antes de campanhas longas. As 13 regressões anteriores são evidência do auditor estático, não cobertura de todo esse desenvolvimento.

### 6.2 Entrega de SNM e critérios públicos

P8 deve produzir tabela por seed/tentativa com hashes de VTC, classificação original e revisada, método, modelo, estatística e alcance. Revisar as seis reclassificações Read e as hipóteses do extrator. Homologar a população `tt_mm` e definir quais medições adicionais com PEX final atendem ao requisito pós-layout e às dimensões exigidas. Mudança de modelo, temperatura ou circuito exige nova evidência no domínio afetado. Média, dispersão e intervalo de confiança da média não comprovam yield da macro nem cobertura de variação global.

Distinguir os parâmetros obrigatórios de caracterização dos limites ainda não prometidos. Declarar período/duty, rampas e condicionamento usados, margens de BL/SCLK/captura e recuperação observadas. Se a entrega passar a declarar Fmax, pulso mínimo, tSTARTUP ou limites universais de turnaround, esses limites exigem campanhas próprias; os 20 ns e a guarda de 1,5 ns são condições dos ensaios existentes. Definir limites numéricos de aceite/desempenho com a equipe antes das matrizes, ou declarar apenas o domínio medido sem inventar uma especificação de produção.

## 7. Dimensões e definição de encerramento

A especificação exige resultados pelo menos em 8×8 e 32×8, embora o cronograma original coloque sua geração na Fase 4. O inventário de 26/11 não encontrou circuito ou campanha física dessas dimensões. Há duas entregas possíveis, que não devem receber o mesmo status:

- **Fechamento técnico do 4×8:** todos os gates da geometria 4×8, relatório, SNM no escopo aprovado e Liberty. Continua entrega parcial frente ao requisito dimensional integral, salvo revisão formal de escopo.
- **Fechamento integral da Fase 3:** além do 4×8 de referência, disponibilizar e caracterizar as configurações exigidas com vistas e evidências próprias, ou registrar uma alteração formal do requisito pelos responsáveis.

Não extrapolar tabelas do 4×8 para outras profundidades: BL/WL, decoder, RC, potência e margens mudam. A decisão de antecipar essas configurações ou completar a entrega na Fase 4 precisa constar do plano aceito.

Para 16×8, a especificação exige suporte e vistas no compilador; a exigência explícita de resultados de caracterização mínimos cita 8×8 e 32×8. Rastrear a geração 16×8 ao marco acordado sem criar, por inferência, uma nova matriz elétrica obrigatória de Fase 3. O relatório final deve distinguir requisito atendido, pendência da Fase 4 e qualquer mudança de escopo efetivamente aprovada.

Otimização de área não é uma condição extra de fechamento desta rodada. Se escolhida, começar pelo posicionamento periférico conforme handoff; qualquer mudança física retorna a P5/P6 e invalida a transferência direta dos números elétricos anteriores. Preservar os seletores e artefatos congelados das Fases 1/2.

## 8. Orçamento e organização das próximas rodadas

As três execuções integradas recentes levaram aproximadamente 27,8–29,5 minutos por corner neste ambiente, sem contar preparação/análise. Reservar cerca de 1,5 hora de simulação serial para três runs de 370 ns comparáveis; isso não estima setup/hold, Monte Carlo ou nova extração física.

Usar `workers=1` inicialmente e estimar a grade após piloto: número de variantes × corners × tensões × temperaturas × slews × cargas × estímulos × repetições. Registrar timeout e custo por ponto. Não é responsável fixar uma data final antes de resolver ownership, arquitetura e dimensões.

Próxima rodada: itens 1–5 de §5.1, revisão SNM e contrato de domínio em paralelo. Em seguida: fechar P3 e decidir P4, iniciar P5/D1 conforme escopo. Depois: P6, pilotos P7/P8, completar matrizes e P9, culminando em P10. P0/P1 já realizados não são trabalho a repetir por rotina.

Antes de reservar cada campanha, estimar quantidade de pontos, custo medido por ponto, espaço de waveform, memória e timeout. Setup/hold acrescentam iterações de busca; Monte Carlo acrescenta seeds e modos. As durações históricas acima são referência do integrado, sem promessa de prazo para caracterização. Registrar checkpoints por gate e responsáveis; revisar o cronograma após o piloto de cada matriz.

### 8.1 Pacote de entrega e reprodução — P10

- Relatório de caracterização com configuração/arquitetura/domínio, métodos, matrizes, SNM, limitações e matriz dos 22 requisitos preenchida com evidências.
- Fontes e receitas versionadas; GDS, LEF, netlist/PEX, Verilog e Liberty com nomes de pinos, dimensões, alimentação e identidade coerentes. Conferir equivalência do comportamento público: subida para captura, descida para leitura, controles vivos, DATA bidirecional e partida sem reset.
- Manifesto da entrega final e pacote incremental dos diagnósticos/novas campanhas, com checksums, versões/digests efetivamente usados, comandos e dependências. Não confundir Magic disponível no container com a versão registrada na extração histórica; conferir a cadeia da ferramenta ao reproduzir.
- Guia de recuperação atualizado para o conjunto novo, fontes dos analisadores atualmente em diretórios de evidência e paths portáveis. Manter a recuperação histórica separada; verificar que todas as dependências necessárias existem fora de `/tmp`.
- Reprodução por outro membro em checkout limpo e diretório novo: recuperação/hashes, regeneração das tabelas/Liberty e execução de pontos representativos com comparação. Registrar o que foi reproduzido e o que permaneceu apenas arquivado.
- Revisão cruzada conforme responsabilidades, identificação do SHA fonte e aceite do domínio. Publicação da entrega como qualificada depende desses gates; o release experimental anterior não é substituído por um rótulo novo sem evidência.

## 9. Checklist de encerramento

- [ ] Escopo dimensional, domínio elétrico e arquitetura formalizados.
- [x] Snapshot inicial P0 preservado e auditado; correções/replays P1 documentados.
- [ ] Fontes, ferramentas, modelos e todos os artefatos finais preservados com manifesto recuperável, incluindo os acréscimos ao P0.
- [ ] Observadores auditados, cobertura completa e controles negativos aprovados.
- [ ] Geometria final com DRC/LVS/PEX e vistas consistentes.
- [ ] C250 e integrado TT/SS/FF aprovados no domínio declarado, incluindo ownership.
- [ ] Perfil final de caracterização implementado, validado e vinculado à PEX/domínio aprovados.
- [ ] Timing, setup/hold, tDIS, potência/energia medidos e revisados.
- [ ] SNM e Monte Carlo homologados com N e escopo exigidos.
- [ ] Liberty gerada de dados reais e validada contra SPICE/ferramentas consumidoras.
- [ ] 8×8/32×8 atendidos ou alteração formal de requisito registrada.
- [ ] Reprodução independente, revisão cruzada e entrega final aprovada.

Estado registrado em 26/11 (histórico): P2 fechado tecnicamente para a candidata virtual; P3 selecionado tecnicamente para a geometria v6, com aceite da equipe pendente; P4 fechado tecnicamente para a PEX v6; P5 parcial e provisório. P_IDLE TT/SS e P_STATIC TT têm pilotos concluídos; P_STATIC SS conserva recibo `RUNNING` sem processo ativo, e FF idle/static não foram executados. Sweeps de timing, tDIS isolado, setup/hold, SNM pós-layout, Liberty qualificada e domínio aprovado continuam pendentes. P6/D1 está em prontidão, com baseline v6 preservada, mas sem circuitos físicos 8×8/32×8, sem vistas próprias e sem caracterização. A decisão sobre a entrega dimensional nesta fase ou na Fase 4 também está pendente. Nenhum desses marcos promove `electrical_qualification` além de `NOT_CHARACTERIZED`. Consulte o [checkpoint P6/D1](phase6_p6_readiness_20261125.md).

</details>

## Retomada operacional — 01/12/2026, 16h18 (Manaus)

Checkout `integration/phase3-danilo-ss`, HEAD `ebf51d94ad3a565c082b4e1fdc0461f138784fea`, alinhado ao upstream local. A fila P5 serial concluiu OEb/SS e executa WEb/TT (ngspice PID 17599, horizonte 166,95 ns; sem recibo/auditoria final na última checagem). Restam WEb/SS, WEb/FF e CSb/TT/SS depois do caso atual. Não executar EDA concorrente nem duplicar destinos enquanto o lock `build/phase3/.eco_simulator.lock` estiver ocupado.

O worker sucessor existente aguarda a fila terminar e agenda, nessa ordem: reexportação das métricas P5; PEX 32×8 com precisão Magic 8.3.703; diagnóstico 8×8 TT reduzido; quatro decks ADDR0 TT; diagnóstico público 8×8 TT original e métricas de ciclo. Ao retomar, validar estado terminal, códigos de saída, recibos, hashes e auditorias caso a caso. A extração 8×8 criada nesta data é somente `DIAGNOSTIC_ONLY`; fixtures 8×8 TT/SS/FF seguem `PREPARED`. Replay M3 continua `PROVISIONAL` (1.123 observações, 304 ausentes); piloto Liberty segue `EXPERIMENTAL_PILOT_NOT_QUALIFIED`. P5/P6 abertos, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

**Atualização 16h27:** WEb/TT terminou com returncode 0 e 10.192 amostras. A auditoria confirma 319 hashes de modelos e correspondência de SHA-256 do preflight, waveform e log. tDIS e tEN cobrem 16/16 bit-polaridades; máximos de 769,985 ps e 1.868,697 ps. Resultado `PROVISIONAL`, sem mudança de `NOT_CHARACTERIZED`. A fila prosseguiu para WEb/SS; preservar a execução serial existente.

**Atualização 16h52:** WEb/SS terminou com returncode 0; hashes de preflight, waveform e log conferem. tDIS cobre 16/16 (máximo 1.074,202 ps); tEN cobre 0/16, portanto permanece sem medição. Resultado `PROVISIONAL`. A fila avançou para WEb/FF; ngspice está ativo, com ~70 ns registrados no log. P5 segue aberto.

**Atualização 17h24:** a fila de controles terminou (`COMPLETE`): WEb TT/SS/FF e CSb TT/SS. Cada caso tem tDIS em 16/16; tEN também em 16/16, exceto WEb/SS e CSb/SS, que têm 0/16. Todos permanecem `PROVISIONAL`. O reexport das métricas saiu com código 0 e status `PROVISIONAL`. O worker sucessor executa agora a PEX pública 32×8 com precisão Magic 8.3.703; Magic está ativo no lock serial. A auditoria de conservação e o manifesto final ainda estão pendentes.


- 2026-12-01T18:27:45-04:00 — recuperação iniciada na sessão 92344, worker PID 9460, extração PID 9519 com lock EDA exclusivo. Fila RUNNING 1/8, PEX32 v3 Magic 8.3.703, importação concluída e extração em curso. Script build/phase3/p5_successor_retry_20261201.py, SHA256 cd64d2ed758995005d94afa9830469a55f19b946d9512c85d1a40c97655a5a14; status build/phase3/p5_successor_retry_20261201/status.json. Oito jobs pendentes sem repetir exportação P5, métricas públicas condicionadas ao PASS_PUBLIC_RC original. Auditoria de recibos/hashes por job; sem evidência de conclusão nesta inspeção. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T20:54:21-04:00 — pex32_precision: COMMAND_FAILED_CONTINUING; exit=1; evidência=ERROR; 7 hashes conferidos; ausências=[]; erros=[]; recibo=build/phase6_public_pex_20261201/32x8_v3/manifest.json, SHA256=2da74475156d6c201764e1b49f12e0758229496c30783699bf5efe945c34f2be. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T20:55:04-04:00 — PEX pública 32×8 v3: conversão SPICE interrompida deliberadamente após >1 h sem bytes, exit=-15 do Magic, exit=1 do runner. Extração física concluída; SHA256 de .mag/.ext/.res.ext conferidos antes e após SIGTERM, todos os artefatos do manifest validados. Manifest SHA256=2da74475156d6c201764e1b49f12e0758229496c30783699bf5efe945c34f2be. Magic 8.3.703 portcache compilado em instalação isolada; recuperação serial sob lock iniciada pela regressão 8×8 com original e otimizado, condicionando replay 32×8 à igualdade das cartas RC/C-only e auditoria estrutural. Evidências build/phase3/precision_703_portcache_20261201/ (portcache.patch, build_hashes.json, physical_32x8_before_stop.sha256, recover_conversion.py, recovery_status.json). Fila original retomada e aguarda lock. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T20:56:18-04:00 — Regressão 8×8 original/otimizada PASS, cartas SPICE RC e C-only idênticas, recibos e hashes auditados. Evidência: build/phase3/precision_703_portcache_20261201/recovery_status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T20:56:37-04:00 — Reconversão 32×8 encerrada, exit=1; {'returncode': 1, 'status': 'ERROR', 'manifest': 'build/phase6_public_pex_20261201/32x8_portcache_v4/manifest.json', 'manifest_sha256': 'dd6637da845a9e89a93c168f4cf962fe2648bb68fccd5ab28aa01e6395b24c9e', 'capacitance_pairs': 12016, 'capacitance_mismatches': 1, 'error': 'ValueError: RC and C-only capacitance pair totals differ'}. Evidência: build/phase3/precision_703_portcache_20261201/recovery_status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T21:00:26-04:00 — PEX pública 32×8 recuperada e auditada: PASS_PUBLIC_RC_STRUCTURE, 3759 MOS, 45430 resistores, 27981 capacitores, 19 portas; 12016 pares RC/C-only, zero divergências; VDD/VSS 3058/3383 terminais MOS, sem curto. Regressão 8×8: 103,010 s original versus 7,703 s otimizado (13,37×), SPICE RC/C-only idênticos byte a byte, 6381 pares sem divergência. Conversão 32×8 exit=0 em 13,175 s; primeira auditoria v4 exit=1 por arredondamento de decoder_32_inst.PCLK com comentário FLOATING; correção preserva comentário e usa 150518 aF do .ext, sem relaxar tolerância. 7/7 testes de precisão no container; reauditoria v5 exit=0 e 17 hashes conferidos. Recibo build/phase6_public_pex_20261201/32x8_portcache_v5/manifest.json SHA256=546bdd6dc8407a096c082262879b929ca93d67f7c8fb69f9e1ff92f9dadbed0f. Fila existente segue serialmente. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T21:07:38-04:00 — Fixture pública 32×8 TT linha 31 preparada (exit=0), DIAGNOSTIC, 4 ciclos, 90 ns, 608 vetores, checkpoints 26/46/66/86 ns; cinco hashes de entrada e 17 artefatos PEX conferidos. Recibo build/phase6_public_rc_fixture_20261129/32x8/TT_diag_r31_portcache_20261201/manifest.json SHA256=424793e2626cd4d74228a00dd8772ca0e2cfeb66be3100bc5dece7a3a5635722. Simulação reduzida 8×8 TT ativa, log observado até 24.407 ns. Fila serial complementar build/phase3/phase3_followup_20261201/status.json WAITING_FOR_PREDECESSOR, sessão 46270, ordem public_32tt_diagnostic e pex16_precision (novo diretório, Magic otimizado com precisão de rnodes e CAD_ROOT explícito). Nenhum novo EDA iniciado; 16×8 anterior permanece ERROR, sem relaxamento de tolerância. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T21:17:24-04:00 — public_8tt_reduced: COMMAND_FAILED_CONTINUING; exit=1; evidência=FAIL_PUBLIC_RC_REDUCED_DIAGNOSTIC; 16 hashes conferidos; ausências=[]; erros=[]; recibo=build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7_floating_reduced_retry_20261201/audit.json, SHA256=667d637fcc145123daa4d9b079a1d21675f2f43178724c2721bdcfe768d2a89f. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T21:45:39-04:00 — addr0_tt_setup_m1000: COMMAND_EXIT_0; exit=0; evidência=FAIL; 11 hashes conferidos; ausências=[]; erros=[]; recibo=build/phase3/p5_addr_constraint_20261129/TT/setup/-1000/audit.json, SHA256=9c8547a9dc686cc2e95942baec35e80239a93a54d39370bfd1495b565eea0a4f. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T22:04:28-04:00 — addr0_tt_setup_p3000: COMMAND_EXIT_0; exit=0; evidência=PASS; 11 hashes conferidos; ausências=[]; erros=[]; recibo=build/phase3/p5_addr_constraint_20261129/TT/setup/3000/audit.json, SHA256=24a71b1ac53749ae911f3e484ccffab8c9dd50cbd7c65bf5419b4aba312c98f0. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T22:18:08-04:00 — addr0_tt_hold_m1000: COMMAND_EXIT_0; exit=0; evidência=FAIL; 11 hashes conferidos; ausências=[]; erros=[]; recibo=build/phase3/p5_addr_constraint_20261129/TT/hold/-1000/audit.json, SHA256=99a74abfb8c801394fd2a367e888653eeca4995f4fe9da9127222d801624e98a. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T22:31:48-04:00 — addr0_tt_hold_p3000: COMMAND_EXIT_0; exit=0; evidência=PASS; 11 hashes conferidos; ausências=[]; erros=[]; recibo=build/phase3/p5_addr_constraint_20261129/TT/hold/3000/audit.json, SHA256=4c163d433e3bdcec39194851ad38b08c6ab60babdfb6e070ab3e6bd947a2b0ff. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T22:42:55-04:00 — public_8tt_original: COMMAND_FAILED_CONTINUING; exit=1; evidência=FAIL_PUBLIC_RC; 15 hashes conferidos; ausências=[]; erros=[]; recibo=build/phase3/public_rc_metrics_20261201/8x8/TT_row7/audit.json, SHA256=7cff1757f9f3cf291ffce0029ed5d04fc11e50d6489e44a8e3f48c5093c58eb3. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-01T22:42:55-04:00 — public_8tt_metrics: SKIPPED_PREREQUISITE; exit=None; evidência=None; 0 hashes conferidos; ausências=[]; erros=[]; recibo=ver status.json, SHA256=None. Fila build/phase3/p5_successor_retry_20261201/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-02T07:26:17-04:00 — Reauditoria 32×8 TT original concluída (353 hashes, onda nativa até 90 ns, quatro checkpoints recalculados, ngspice exit=0). FAIL_PUBLIC_RC, diagnóstico 3/4 ciclos, leitura 2/8 bits (falhas 0,1,3,5,6,7), seleção e ownership válidos, sem overlap. Recibo build/phase3/phase3_followup_recovery_20261202/public_32tt_reaudit.json SHA256=40416ae3f24d759249bed239532c0e9003edf4ecdb9aa05a47448b43817f7c9c. Fila complementar anterior RUNNING obsoleto, sem holder do lock; exit do wrapper desconhecido, PEX16 não iniciada. Preservada fila histórica. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-02T07:26:51-04:00 — Recuperação exclusiva da PEX pública 16×8 iniciada com Magic 8.3.703 portcache e CAD_ROOT explícito, em destino novo; runner respeita lock EDA compartilhado. 32×8 já auditada e não repetida. Fila de recuperação build/phase3/phase3_followup_recovery_20261202/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-02T07:52:59-04:00 — PEX16 exit=0, estado=PASS_PUBLIC_RC_STRUCTURE, 12 hashes, pares=8599, divergências=0, manifesto SHA256=b7976bb6e73b1e0c9d0fca092a6a9d1bf040f3eebc7d9eddc957d866456c15a6. Fila de recuperação build/phase3/phase3_followup_recovery_20261202/status.json. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-03T10:31:08-04:00 — ECO físico público 8×8: placement e roteamento auditados, 8/8 hashes de cada recibo conferidos; route_drc.rpt vazio (0 violações de roteamento). Recibo placed SHA256=16af44d20f26fba3c03af9bc3af81575945054048f78f5364278ecc877fed329; routed SHA256=6cd2c87becd9548ffbe2777b9ce5e006bc4c7a6c2c855605fe2879d797eaaf43, estado ROUTED_GDS_VERIFICATION_PENDING. GDS final em verificação Magic, sessão 47444, lock PID 142814. DRC/LVS final e PEX/elétrica pendentes. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-03T10:33:50-04:00 — Fila P5 de arcos ADDR nominais v2 preparada e validada (sessões 25240 e 44983 exit=0, 36/36 âncoras com preflight revalidado). Corrigido isolamento de falhas de proveniência por ponto, remoção de classificação elétrica/bracket obsoletos e continuidade de arcos independentes; teste sintético PASS com erro de proveniência e refinamento de outro arco até [-250,0] ps. Este teste é de orquestração, sem resultado elétrico novo. Runner tools/phase3_p5_addr_matrix_queue_v2.py SHA256=82a944213987a3b05387d8d3bcb95d9b7a733a9c74d66796984c947432d20087; campanha build/phase3/p5_addr_matrix_20261203_v2/campaign.json SHA256=960bb3968f5bb206ddd62c11f4e5ef7f9e6a5a2e71315aad10765950cf19e6e4. Original preservado SHA256=b1740049e32372eaf69d2e839614baa9cd7df59f3ab66b40d56f06da69ac59a4. Simulações ainda não iniciadas, lock EDA em uso pelo ECO público. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-03T10:34:45-04:00 — ECO público 8×8: fluxo físico concluído, sessão 47444 exit=0, PASS_CAPTURE_PHYSICAL_FLOW. GDS final SHA256=99cc65564e5c0c9469daf1bd99e8a165f2554480f651d9b2b6854466273677cd; DRC final=0, LVS único, MOS esperado/extraído=2213/2213, portas=17; 16/16 hashes do stream conferidos. Recibo stream SHA256=60dd8e47b9242ab75b66874a3a52dab2fe595aef1f0093da932dd24477241d02, flow.json SHA256=39027d0e25e76bc0f0d3f9a8e9baddf8f7edb21a0b878cce53a8c86d92da9440. PEX real iniciada sessão 13936, Magic 8.3.703 portcache, CAD_ROOT explícito, destino build/phase6_public_capture_eco_20261203/8x8/pex. Validação elétrica integrada pendente. NOT_CHARACTERIZED; signoff_achieved=false.


## Checkpoint — 2026-12-05T00:12:53-04:00 — fechamento exclusivo 4×8

- HEAD `83d19301d5aa05a3c44139ec7310c03dfa75968b`, branch `integration/phase3-danilo-ss`. Cinco documentos integralmente lidos na retomada. Preservados históricos e trabalhos das outras dimensões.
- P4 v6 `CLOSED_TECHNICAL`: revalidados 9 hashes de ondas/recibos/preflights integrados TT/SS/FF. P5 `PROVISIONAL`: 46/46 fontes do CSV consolidado e SHA do CSV conferidos (979/1315 medidas, 336 ausentes); 2/2 CSVs SNM e 3/3 Liberty piloto com hashes do recibo STA conferidos, OpenSTA exit 0 nos três corners. P5 ainda sem qualificação elétrica.
- Campanha `build/phase3/p5_addr_matrix_20261203_v2`: 36 âncoras/18 arcos com todos os hashes de preflight e entradas conferidos antes de iniciar, SHA inicial do manifesto `960bb3968f5bb206ddd62c11f4e5ef7f9e6a5a2e71315aad10765950cf19e6e4`. Runner `tools/phase3_p5_addr_matrix_queue_v2.py`, invocação `./tools/sram-eda python3 tools/phase3_p5_addr_matrix_queue_v2.py build/phase3/p5_addr_matrix_20261203_v2 --timeout 14400 --bracket-ps 250`. Sessão 77028, PID runner 87712, ngspice 87791, lock EDA exclusivo HELD. Primeiro ponto TT/ADDR0 fall/setup +3000 ps em execução; sem resultado elétrico ainda. Pré-lançamento 6,5 GiB RAM disponível, 4 GiB swap, 837 GiB disco. Não duplicar.
- Domínio piloto v6 1,8 V/27 °C, TT/SS/FF, CLK 20 ns/50%, rampa 50 ps, DATA 10 fF/bit. Critério de refinamento 250 ps, offsets reais e leitura física auditados. Aceite formal do domínio permanece pendente. Após execução, auditar exit/recibo/hash/replay/resultado de cada ponto; ampliar constraints de escrita/DATA/controles, completar tEN nominal SS, grade de timing/potência e Liberty/STA qualificada. Manter `NOT_CHARACTERIZED` e `signoff_achieved=false`; P1 reprodução externa/P3 aceite da arquitetura pendentes. O fechamento local 4×8 não altera o escopo geral M3.


## Checkpoint — 2026-12-05T00:17:11-04:00 — P5 4×8, recuperação nominal SS

- Revalidação adicional: C250 13/13 hashes, pacote candidato 4×8 GDS/LEF/Verilog e três recibos 6/6 hashes conferidos. P4 permanece tecnicamente fechado.
- Controle SS: os diagnósticos com clock baixo estendido mediram tEN máximo CSb 2934,013 ps, WEb 2935,001 ps e OEb 2963,943 ps. A janela nominal anterior de 2,8 ns não contém esses valores; hipótese de observação insuficiente, ainda a comprovar com clock nominal.
- Preparados 3/3 decks SS em `build/phase3/p5_control_nominal_recovery_20261205` pelo novo `tools/phase3_p5_control_nominal_recovery.py` SHA `ee8ad2a2ec3e8d4007cc94d6c65f0a2a2b7fef8a05284c43c52f43d786db1d8a`. Antecipados máscara e restauração do controle isolado em 0,5 ns, mantendo largura do pulso de 1,5 ns, CLK20 ns/50%, rampa50 ps, endereços, estímulos DATA e probe original. Nova janela de 3,3 ns, critérios de corrente e tensão inalterados. Comparação determinística dos decks confirmou alteração de uma única linha V_controle, metadados correspondentes, 319 modelos e hashes das entradas via preflight. Recibos: CSb `e08d7c4f6607857fe8690e64727f9c99527b492dd5313029f8a912890bd6b4bf`; OEb `c4dedaa3a51e1f54e536c863102db0a9b78d38360b0cd8f6966aa6895f67406a`; WEb `4746b8416756224c8ac5b9eaade49a96bde7a26e4825107f14d998b1809501a4`.
- Estado PREPARED sem tentativa; executar serialmente quando o lock EDA estiver livre, sem duplicar a sessão 77028 da matriz ADDR. Não promover os diagnósticos estendidos nem os decks preparados a resultado nominal. Manter `NOT_CHARACTERIZED`, `signoff_achieved=false`.


## Checkpoint — 2026-12-05T00:21:44-04:00 — P5 4×8, validação de ferramentas e fila ativa

- Testes `python3 -B -m unittest discover -s tools -p 'test_phase3_p5*.py' -q`: 18/18 PASS, exit 0, às 00:17:48. Inclui a recuperação nominal SS de CSb/OEb/WEb e rejeição de borda ausente.
- Fila ADDR v2 sessão 77028 continua ativa, runner 87712, ngspice 87791; último progresso registrado 72.5207 ns; lock exclusivo HELD, CPU 95,1%, RSS 1639964 KiB, RAM disponível 4,9 GiB, swap 7,9 MiB. Primeiro TT ADDR0 fall setup +3000 ps ainda sem veredito elétrico.
- Preservar fila e decks, sem iniciar outro EDA. P5 PROVISIONAL; `NOT_CHARACTERIZED`, `signoff_achieved=false`.


## Checkpoint — 2026-12-05T00:25:50-04:00 — P5 4×8, piloto DATA de escrita

- Implementado `tools/phase3_p5_write_data.py` SHA `8d64a39b70d0d2cc2b2d04e9dd45319f0bf33ba2ad3b47229fda785cb67dcefd`, preservando a inicialização e as leituras físicas da PEX v6, substituindo o idle c12 por uma escrita com alteração de um bit por caso e quatro readbacks c13–c16. Setup/hold subida/descida, âncoras exploratórias ±1000 ps, leitura física da condição anterior de ambas as linhas 0/1, verificação de todos os endereços e de exclusividade da WL.
- A auditoria mede a borda DATA no pad e CLK50, slew20/80, comandos de controle, tensão e correntes de host/macro/weak, carga do pad e ausência de oposição sustentada. Janela local experimental de tolerância do offset programado ±100 ps; não é especificação aprovada. Falta de borda, de ownership ou de validade dos estímulos implica INCONCLUSIVE; readback incorreto com fixture válido implica FAIL.
- 192 construções determinísticas de deck (64 em cada TT/SS/FF) verificadas estruturalmente; `test_phase3_p5_write_data.py` adicionado, suíte P5 20/20 PASS exit0. Preparados e revalidados 24/24 preflights DATA0 × 2 bordas × 2 modos × 2 offsets × 3 corners em `build/phase3/p5_write_data_pilot_20261205`, sem tentativas de simulação. Os outros 7 bits já suportados pelo gerador, aguardando qualificação elétrica do piloto.
- ADDR v2 sessão 77028 ainda ativa e primeira âncora em andamento, último tempo simulado 121.7900 ns de 161,45 ns. Executar pilotos de DATA somente após liberação do lock; manter P5 PROVISIONAL, `NOT_CHARACTERIZED`, `signoff_achieved=false`.


## Checkpoint — 05/12/2026, 00h38 (Manaus) — 4×8 / recuperação ADDR v2 e carga exploratória

- Branch `integration/phase3-danilo-ss`, HEAD `83d19301d5aa05a3c44139ec7310c03dfa75968b`. ADDR v2 sessão 77028, runner PID 87712, ngspice PID 112245, lock exclusivo preservado. Primeira âncora `TT/ADDR0_fall_setup_+3000ps` concluída às 00h29 com exit 0, waveform 161,45 ns. Fila v2 registrou `REVIEW_REQUIRED` por `Incomplete observation window`; segundo caso `TT/ADDR0_fall_setup_-1000ps` em execução. Não alterar os runners pinados nem repetir a simulação concluída.
- Causa do erro de observação confirmada: primeira amostra após recorte 129,00840466957686 ns, imediatamente anterior 128,98340466957686 ns descartada pelo filtro original. A checagem de estabilidade começava em 129 ns. Criado runner versionado `tools/phase3_p5_addr_matrix_v3.py` SHA256 `c365e8071a7b159710a28484b7c7c979132708ccf14714dd113b54bbfaa1e555`, preservando amostras nativas desde 128 ns para interpolação legítima. Runner e fila v2 mantidos intactos.
- `tools/phase3_p5_addr_matrix_reaudit_v2.py` SHA256 `6a0fd42420a4089e8d03b6e4e0581c4513ec2f0c902a0b1f770673d2c185fe57` reaudita resultados v2 concluídos sem alterar as evidências de origem. Primeira reauditoria `build/phase3/p5_addr_matrix_reaudit_20261205/checkpoint_0036.json` SHA256 `169bc441554af1854c07fd5f3cf4c5b1e5d126ae8b95af7a0627ec84ff03cb1f`, exit 0: `PASS`, CLK50 150,025 ns, ADDR50 147,025 ns, offset 3000 ps; leitura anterior 0x55 e alvo 0xAA válidas, WL exclusivas, host inativo e controles corretos. Waveform SHA256 `887d3ce8581fe2121c6e48dcfb72507810f6c173222a3a5fdbaa7fe391bb91b2`; log SHA256 `03d8f7ac684c15a91b4b478a1cb6a1a36c8a497470786f942104e09ae4776bd2`. Âncora única, sem bracket. A fila v2 original continua podendo registrar erro de janela nos próximos casos; reauditar offline, sem duplicar ngspice, e posteriormente refinar em fila versionada que aproveite as ondas existentes.
- Três testes de regressão do observador ADDR v3 e suíte P5 23/23 PASS (sessão 71000 exit 0), incluindo rejeição de janela sem amostra anterior e readback incorreto.
- Preparador de carga `tools/phase3_p5_load_sweep.py` SHA256 `c202d22f6398921c08610c054047bbe5cc625b1e56bd6fd2252323fb47ce4afe`. Alteração isolada dos oito capacitores externos DATA de 10 fF para 5 ou 20 fF, mantendo 1,8 V, 27 °C, slew 50 ps, clock 20 ns/50%, horizonte 370 ns, PEX, binding, fixture, sondas e 319 hashes de modelos. Seis preflights TT/SS/FF × 5/20 fF materializados e revalidados em `build/phase3/p5_load_sweep_20261205`; dois testes do preparador PASS e sessão 65903 exit 0. Nenhum caso de carga simulado. Limites exploratórios, não domínio homologado. Análise funcional/ownership e tempos/potência com novas waves ainda pendentes.
- Prioridades: reauditar os casos ADDR v2 concluídos, obter brackets válidos, recuperar tEN nominal SS, executar piloto DATA0, e prosseguir matrizes de carga/slew e Liberty. `P5 PROVISIONAL`, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Checkpoint — 05/12/2026, 00h46 (Manaus) — 4×8 / refinamento ADDR e validação do analisador de carga

- Sessão 95841 exit 0: analisador de carga `tools/phase3_p5_load_sweep_audit.py`, SHA256 `eb44b25c00d4ee812c59f12a570824d18c0eb6e5c5c3d19e0ef2080a6385ccd6`. Seis preflights exploratórios confirmados; validação sobre evidência nominal TT/SS/FF produziu 48 transições medidas e 24 lanes estáveis sem medida por corner, grupos de energia read/write. Rejeitou adulteração de bench, binding e preflight. Replay independente do observador histórico sobre TT nominal (sessão 54704 exit 0, caminhos absolutos) confirmou cobertura 72/72, 319 modelos, recibos e `p1_replay_gate=PASS`; verdict integrado `INCONCLUSIVO`, c12 ownership PASS. Análise SHA256 `2cafe1c06b7fa75b9f9fcf642dcacc19ea7e682640f31979e3335c1876df6b02`, classificação SHA256 `b4af5a7156c7a77c3f9f1be21bdebca57b1d8b50caeb119c362633bc33eb5d35`, sob `build/phase3/p5_load_sweep_audit_validation_20261205/nominal_TT`. A primeira invocação do wrapper com caminho relativo falhou após chdir; corrigida com caminhos absolutos, como já faz o novo auditor. Nenhuma onda 5/20 fF nova: auditoria end-to-end da variação ainda pendente.
- Planejador `tools/phase3_p5_addr_refinement_v3.py`, SHA256 `447232fc40133cd1f2ef60fec4e89f084ed4d25e15c0888608ac4708d6e7606b`, reaudita ondas v2/v3, protege contra duplicidade, distingue ausência de âncoras, censura no domínio, não monotonicidade e revisão. Prepara somente o ponto médio ainda não ensaiado quando há PASS/FAIL ordenados e intervalo superior a 250 ps. Relatório `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_0046_v2.json`, SHA256 `92a802e7b759a18f4b67ae6917b7813f260c1b4133eff942f76b566144500285`, confirma primeira âncora PASS e 18 arcos aguardando observações. Quatro testes adicionais; suíte P5 29/29 PASS (sessão 8388 exit 0). Invocação: `./tools/sram-eda python3 tools/phase3_p5_addr_refinement_v3.py build/phase3/p5_addr_matrix_20261203_v2 build/phase3/p5_addr_refinement_20261205 build/phase3/p5_addr_matrix_reaudit_20261205/refinement_<novo_checkpoint>.json --prepare`. Executar novo deck com runner v3 apenas após disponibilidade do lock.
- ADDR v2 sessão 77028/runner PID 87712, ngspice PID 112245, segundo caso TT/ADDR0_fall_setup_-1000ps em execução; às 00h45:40 havia 144,151 ns de 161,45 ns. Fila original e lock preservados, sem novo EDA concorrente. Mantidos P5 PROVISIONAL, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Não há bracket final nem qualificação integral 4×8; reauditar próximo caso terminal e preparar refinamento sem repetir âncoras.

## Checkpoint — 05/12/2026, 00h53 (Manaus) — 4×8 / segundo resultado ADDR e slew

- Reauditoria `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_0048.json` SHA256 `14bf0b3ac47f62515ef18ae9d629ccf035501274af5213b683b7ec46735ecba3` (sessão 98380 exit 0): TT ADDR0 fall setup +3000 ps PASS, -1000 ps FAIL elétrico, leitura anterior válida e alvo sem palavra estável/WL exclusiva. CLK50 150,025 ns, ADDR50 151,025 ns no FAIL. Wave SHA256 `a29cd519534f8e1fe506c7e3ff72c598eb86025919eedbf70cc0b8f526350895`, log `21f19234deaa8e02e0a456d615482a2994c25fdb850e7acbb8734b766fdf0811`. Bracket provisório [-1000,3000] ps; próximo +1000 ps PREPARED, preflight SHA256 `51b9fdddefe941957d41af476a6ed78b9acecca19d0e54cc66e6cee416eb6d70`, executar somente quando lock disponível. Fila v2 continua intacta, sessão 77028, PID 87712; às 00h53 terceiro caso TT/ADDR0_rise_hold_+3000ps, PID 138037, 94,5% CPU, 1,64 GB RSS, lock ocupado.
- Preparador `tools/phase3_p5_clock_slew_sweep.py` SHA256 `042ba14699212227bcc57c8dd4b636ba41b8abd72a5e95e9f68f8e963cafee28`, seis preflights TT/SS/FF × 25/100 ps (sessão 60463 exit 0), preservando 36 centros de CLK50, demais estímulos e carga 10 fF. Auditor `tools/phase3_p5_clock_slew_audit.py` SHA256 `e571b81df6988b634c77924a04c83454de9e26c6187cc6ac3b260d67ce7071b7`, validado sobre 108 bordas nominais, seis preflights e testes sintéticos, tolerância 0,1 ps. Suíte P5 33/33 PASS (sessão 81477 exit 0). Limites exploratórios escolhidos para ensaio, sem homologação; nenhuma onda nova de carga/slew.
- Ownership nominal: TT c2 bits 4/7, FF c2 bits 1/2/4/7 e FF c10 oito bits sem charge_response, apesar de release, host forte, ausência de overlap e quiet suffix. SS global PASS; funcionalidade dos três corners PASS. Investigar testemunho de payload estático e controles negativos sem modificar waves nem reduzir janela de 50 ps/3 amostras. Homologação pendente. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 05/12/2026, 00h55 (Manaus) — 4×8 / revalidação P4

- Reauditoria independente com observadores existentes, sessão 1792 exit 0, em `build/phase3/p2_v6_reaudit_20261205`. TT c2 bits 4/7 `PASS_WITH_STATIC_PAYLOAD_WITNESS`, SHA256 `c379e49c1a93cbca94b9d3e05779476cce10790187defaa647efc483c362d4c4`; SS `NO_SUPPLEMENT_REQUIRED`, SHA256 `ba05d153e91a5cbe02b5b8edc2e8bdc0bea7cdb3a1629ed80b010e1af5d2b5ce`; FF c2 bits 1/2/4/7 static witness, agregado `INCONCLUSIVE` devido a c10, SHA256 `d26ce2a61430f372a6d34eae1aac397fb0ce1d1d316680a403d1e80327e9ccb1`. Auditor específico FF c10: oito lanes `ELIGIBLE_FOR_PROTOCOL_REVIEW`, nenhum blocker, SHA256 `fde93bcfb235be44bea3bd28a7121ad186968b3a316bc558f376001188024de8`. Recibos, ondas e hashes de entrada preservados.
- Comparação nativa TT/SS/FF SHA256 `970e0ff09ff8a7b538da412499c87ca6c62f7a21dd7a73f81a5e934bf913a05d`: 14 lanes sem charge_response mantêm DATA no rail esperado durante o host forte e têm somente uma amostra nativa com correntes host/DUT opostas acima do limiar (picos DUT 51,77–127,55 uA). O critério original rejeita esses eventos por ausência da excursão de DATA requerida em inspect_charge, não por contenção sustentada. Preservados 50 ps/3 amostras e resultados raw. Revalidação confirma decisão técnica P2/P4 de 25/11 em `docs/phase3_p4_validacao_pex_v6_20261125.md`; não reabre P4. Sete controles negativos anteriores pertencem ao binding virtual P2 (`d2151cac...`), diferente do binding físico v6 (`3b6f7205...`). Não alegar injeção de falha v6 realizada. Aceites coletivos P3/domínio e caracterização P5 seguem pendentes.
- Às 00h55, ADDR TT rise hold +3000 ps simulado até 52,6445 ns de 161,45 ns, runner PID 87712/ngspice PID 138037. Sem novo EDA, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Checkpoint — 05/12/2026, 01h03 (Manaus) — 4×8 / cobertura P5 rastreável

- Novo `tools/phase3_p5_coverage_snapshot.py` SHA256 `a399416d7dcc85daee576e40e0813bab42321f0128eb67fedb00056a1f4d803c`, relatório `build/phase3/p5_coverage_snapshot_20261205_0100_v2.json` SHA256 `d204734d62fa74c5fb5549062ef2b77f9d94ca5eec4dfadac05be9d5ddb9de0b`, 4/4 testes PASS e exit 0. Inventário confere CSV, 46 fontes SHA256, 42 registros ADDR legados (seis hashes por ponto), 2 CSV SNM, 3 Liberty/recibos STA. Mantém fontes distintas e ausência de dados sem promoção; não é novo replay elétrico.
- Em cada corner, tCLK_TO_DATA e DATA_slew têm 48/72 observações e 16/16 combinações bit/polaridade. Controles nominais têm 16/16 combinações por grupo, exceto tEN SS de CSb/OEb/WEb (0/16 em cada). Os 16 valores OEb SS da janela estendida foram excluídos da cobertura nominal. SNM mismatch mantém 240/240 por modo, 480 amostras e 539 tentativas; aceite do recorte pendente. Liberty experimental 16 arcos e 32 tabelas por corner, OpenSTA exit 0. Nenhuma interpolação validada.
- ADDR0 legado (rise/setup e fall/hold) tem seis brackets ainda maiores que 250 ps: setup [-1000,-250] e hold [250,1000] ps nos três corners. Os outros 18 arcos da campanha v2 têm 1 bracket a refinar e 17 aguardando observações no checkpoint 00h48. São campanhas complementares de leitura; escrita ADDR/DATA/controles ainda requer cobertura própria.
- Às 01h03, sessão 77028 runner 87712/ngspice 138037, terceira âncora TT ADDR0 rise hold +3000 ps em 143,288/161,45 ns, CPU 94,6%, lock EDA ocupado. Preservar processo e reauditar conclusão, sem duplicar EDA. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false. P1/P3 e aprovação de domínio externos pendentes.

## Checkpoint — 05/12/2026, 01h10 (Manaus) — 4×8 / terceira âncora e refinamento legado

- Terceira âncora v2 TT ADDR0 rise hold +3000 ps terminou com exit 0 às 01h05. Reauditoria independente `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_0107.json` SHA256 `f856e8b9acd95b70cd39ab813727669c249ffcd960e95a6ce856cf77ddfb8214`, sessão 60711 exit 0: PASS, leitura prévia 0x55 e alvo 0xAA, WL exclusivas, host quiet e controles válidos, CLK50 150,025 ns, ADDR50 153,025 ns. Wave SHA256 `8725e5fe310f5ca34220ca97be0202e866918ab246256f72626b94aad1e07fd5`, log `d23072d8fb6c23e38a1d9d8dafc13c0ab1eca4ef547d565abeb2155dd453ad0f`. Aguardar âncora -1000 ps para delimitar hold. Snapshot `build/phase3/p5_coverage_snapshot_20261205_0110.json` SHA256 `078c9b7fcca3844f42345ff02e96e288452c2112af68a7f29103ba8a3c1d1b30` mantém cobertura provisória.
- Seis refinamentos legados preparados usando runner original `tools/phase3_p5_addr_constraint.py` SHA256 `e1b9dd5dd706ba94007050e81c2523b368f3db50759f034970303ba92ea36683`, preservando a fixture e a calibração de drive legadas. Novo planejador `tools/phase3_p5_addr_legacy_refinement.py` SHA256 `48b713dd66e65b9dd8b8f1583c32e2f88859ba4a5f29554ca7b627a6a693e476`, revalida os 42 registros originais e gera/revalida pontos intermediários sem misturar estímulos v2/v3. Relatório `build/phase3/p5_addr_matrix_reaudit_20261205/legacy_refinement_0109.json` SHA256 `8c2e6367e6d3fb1f6d55db0b9728702494b5394c32e3a01e9d7cd2b081addcc3` (sessão 76272 exit 0); revalidação `legacy_refinement_0110_verify.json` SHA256 `adfb6cd6bc508c77589b45221ef87c8adb86aad269b4caff149ba6eaa9b820a8`, sessão 57148 exit 0. TT/SS/FF rise setup -625 ps e fall hold +625 ps PREPARED em `build/phase3/p5_addr_legacy_refinement_20261205/<corner>/<mode>/<offset>ps`, todos aguardando execução. Executar apenas quando lock livre com `./tools/sram-eda python3 tools/phase3_p5_addr_constraint.py run <case> --timeout-s 14400`; repetir planejador para refinar após resultados.
- Às 01h09, sessão 77028, runner 87712, ngspice 164407, quarta âncora TT ADDR0 rise hold -1000 ps em execução, CPU 94,5%, RSS 1,64 GB, lock ocupado. Preservar fila v2, sem duplicar EDA. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false; P1/P3, domínio e SNM aguardam aceites externos.

## Checkpoint — 05/12/2026, 01h15 (Manaus) — 4×8 / preparação PVT

- Preparador `tools/phase3_p5_pvt_sweep.py` SHA256 `c71c8b2903af4026f5666750ea1e26c542cf216489a83780b86ac8bca5077dd5`; testes `tools/test_phase3_p5_pvt_sweep.py` SHA256 `5d58e9be7a03250de2f5bdc007b6eeb01d83686b4da43cdc79bbe8968d96afcf`, 3/3 PASS. Sessão 22134 exit 0, 15 preflights não nominais confirmados em `build/phase3/p5_pvt_sweep_20261205`, zero tentativas. Domínio exploratório TT/SS/FF × VDD 1,62/1,8 V × temperatura -40/27/125 °C, com 3 pontos nominais já existentes; rampas CLK 25/50/100 ps e cargas 5/10/20 fF combináveis. Base histórica de triagem em `docs/row_decoder_sizing_plan.md`, aceite macro pendente. Transformação verifica 25 fontes de rail, medidores zero, limiares/histerese dos switches, temperatura, 36 centros CLK50 e hashes de binding/PEX/modelos. Nenhuma nova onda PVT; observador paramétrico ainda necessário.
- Às 01h15:03, fila ADDR v2 sessão 77028/runner 87712/ngspice 164407, quarta âncora TT rise hold -1000 ps em ~80,2266/161,45 ns, CPU 94,5%, RSS 1,64 GB. Lock EDA e lock da campanha ocupados. RAM disponível 3,4 GiB, swap usada 24 MiB, disco 837 GiB livres. Preservar fila, sem EDA concorrente. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 05/12/2026, 01h17 (Manaus) — 4×8 / observador público PVT

- Novo auditor `tools/phase3_p5_pvt_public_audit.py`, SHA256 `a0a0e9368008985221b71e232d328a2201536708d9911c2475f81960ec01d356`; 4/4 testes PASS (sessão 77334 exit 0), arquivo de testes SHA256 `2aa6cad32d11298430cce4e2e06b4980c6fec33ce7365eb73ee84fb494055225`. Revalida preflight/deck/modelos/recibo/ondas, limiares 20/50/80% do VDD explícito, corrente absoluta 50 uA, testemunho contínuo de 50 ps/três amostras, 36 centros de CLK50/rampas e energia real -V*I por ciclo. Reutiliza integração histórica sem alterar o script selado e corrige o metadado de tensão nominal para o setpoint do caso. Escopo limitado à amostra pública de leitura e energia por ciclo, sem certificar drive/release, ownership, caminho interno, escrita, P_IDLE ou P_STATIC.
- Replay sobre ondas nominais seladas (sessões 4126 e 77334 exit 0), `build/phase3/p5_pvt_public_audit_validation_20261205`: TT.json SHA256 `9124b5a8b6b3020946a39307df1db4b6b5521d3a446ed56e26f3ff3edcfca9c7`, SS.json `2dd952d4064b50deab0c57733d87400c9d554d2cb73beee0f9284836172057ad`, FF.json `b8a93dfe5ba6860b2b5463f9b208987cfee2953de23ebf86acf010ab814d0fc8`. Cada corner 36 bordas CLK, 9/9 amostras públicas, 72/72 lanes, 48 medidas de transição e 24 DATA estáveis sem arco. Testes sintéticos incluem VDD 1,62 V, recrossing, duração/amostras insuficientes e corrente acima de 50 uA. Ainda sem onda PVT não nominal; completar auditoria interna/ownership e simulações. Comando: `./tools/sram-eda python3 tools/phase3_p5_pvt_public_audit.py <run> <novo_relatorio.json>`.
- Às 01h17:36, ADDR quarta âncora TT rise hold -1000 ps em 110,640/161,45 ns, runner 87712/ngspice 164407, CPU 94,5%, RSS 1,64 GB; lock preservado. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 05/12/2026, 01h24 (Manaus) — 4×8 / quarta âncora ADDR

- TT ADDR0 rise hold -1000 ps terminou às 01h21 com exit 0. Reauditoria v3 (sessão 67887 exit 0) `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_0123.json` SHA256 `a93e53991c8f7c0c4b0b0976d1c6b54360c14c299eea42c0a0bfecd7c2ab7051`: FAIL elétrico esperado na fronteira, leitura prévia 0x55 válida, alvo 0xAA sem palavra estável ou WL exclusiva, host quiet e controles válidos; CLK50 150,025 ns, ADDR50 149,025 ns. Wave SHA256 `10392cedb2c82151111bc02af1838471ec6abf0fc64a876d5009f579d6f0df4f`, log `173d8748c6dc5c9f704132cf7d91964f645666660e67814f02cc5baa0b34756f`. Com +3000 ps PASS, bracket hold [-1000,+3000] ps; +1000 ps PREPARED em `build/phase3/p5_addr_refinement_20261205/TT/ADDR0_rise_hold_+1000ps`, preflight SHA256 `37731da7f00e65de6ec1118b24386d6a19ee3574e6e6a8c6afc5b04a1732002b`. ADDR0 fall setup +1000 ps também permanece preparado. Executar apenas com lock livre.
- Snapshot atualizado `build/phase3/p5_coverage_snapshot_20261205_0124.json` SHA256 `804dd66e4288a6f88f63b3b5de9f692dc8d4d838c9f39339e1c2153605bdb756` (sessão 27676 exit 0). Quatro âncoras reavaliadas, dois arcos TT delimitados ainda sem resolução 250 ps, outros 16 aguardam âncoras. Às 01h24:03, sessão 77028/runner 87712/ngspice 188369 executando quinta âncora TT ADDR1 rise setup +3000 ps, CPU 94,5%, RSS 1,58 GB, lock EDA ocupado. RAM disponível 3,7 GiB às 01h22. Fila preservada, nenhum novo EDA concorrente. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 05/12/2026, 01h32 (Manaus) — 4×8 / inventário P10

- Inventário provisório `build/phase3/phase3_4x8_delivery_inventory_20261205_0131.json` SHA256 `2006b6e4b9bd98c148adcbcbfd83310e2a3f7d458ecf8bff0e85d20d00914da7`, sessão 27678 exit 0; 22 requisitos individualizados e 140 fontes conferidas por SHA256, com dependências de métricas, recibos e Liberty/STA. Ferramenta `tools/phase3_4x8_delivery_inventory.py` SHA256 `67b0098642aee372ec58f45550b622bc48aaf2a07d043cfb48f75156d5e99718`. A cópia histórica do plano em `build/phase3/4x8_delivery_physical_evidence_20261205/plan_snapshot_0131.md` SHA256 `5109f0d812239ad01ba3e94595e774b9e1e126b4c48fe908d09f172469a7d4cc` preserva a referência anterior ao checkpoint.
- Cinco arquivos ausentes da cópia física de baseline recuperados do arquivo preservado `../phase3_evidence_20261124/build/phase3/strongarm_triple_20261122/physical/macro_v6/gds_check`, sem alterar os originais; hashes iguais aos do recibo geométrico. Cópias e `provenance.json` em `build/phase3/4x8_delivery_physical_evidence_20261205/`. Inventário valida DRC0, LVS único 1785 MOS/16 portas, PEX e vistas, 15619 verificações comportamentais, 319 modelos por corner, 18/18 ciclos e 72/72 lanes por corner e revisão P4. P10 INCOMPLETE; faltam pacote de entrega final, reprodução independente, aceite e qualificação elétrica.
- Quinta âncora ADDR1 rise setup +3000 ps ainda em execução às 01h31 (runner 87712/ngspice 188369, sessão 77028, progresso observado 72,5207/161,45 ns), sem novo EDA concorrente. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 05/12/2026, 01h43 (Manaus) — 4×8 / P5 e gate B

- Gate independente `tools/phase3/qualification_b.py` SHA `7952dc104ce29c686e6ab68d039ebb70c05cee87b48691c413df0247a93d40ca`: perfil/identidade/domínio fixados por hashes, aceite explícito e cinco gates (função, controles, ownership, cobertura, medidas). Corrigida compatibilidade Python 3.10 (SHA streaming); 5/5 testes sintéticos PASS no EDA. Ainda requer adaptadores que verifiquem semanticamente os resultados originais e aprovação real do perfil; mesmo PASS_B_EVIDENCE mantém NOT_CHARACTERIZED e signoff=false.
- Auditor interno `tools/phase3_p5_pvt_internal_audit.py` SHA `84df0c6364a795678bf2b1a4003b609e6849c617b2b3282e3acf1bceab54cee4`; testes `tools/test_phase3_p5_pvt_internal_audit.py` SHA `5f9e07bbfd60bffdfa85bb57bd3ab678a3a255352bba957ac5617fc4e8b1b9ea`, 4/4 PASS. Reaudita recibo/319 modelos/ondas reais, seleção, DIN, retenção, sense D/Q e DATA, recuperação BL e ordem temporal em VDD real. Relatórios nominais em `build/phase3/p5_pvt_internal_audit_validation_20261205/`: TT INCONCLUSIVE 15/18 ciclos e 96/120 lanes PASS, SHA `f25108b7a1e6d383bb192d7a0f77a09e10bc28fd456e654b3e317429a338a6ce`; SS PASS 18/18 e 120/120, SHA `1b51c0d44cb3e07f9ddb7d8fb7eb89338e5857c2764eed57c4650315b01493df`; FF INCONCLUSIVE 9/18 e 48/120, SHA `2708ad943b0cc333be43d1e73c5f699a6c18dac71424de4fe3de6274fc5d9ad0`. Todos os 48 lanes de escrita por corner PASS; TT 24 e FF 72 lanes de leitura inconclusivos exclusivamente pela separação WL80→SCLK20 negativa (TT −51,34 a −43,75 ps; FF −107,17 a −17,71 ps), demais testemunhos presentes. Critério suplementar exploratório ainda não aprovado, preservar lacunas e revisar fisicamente; P4 histórico permanece encerrado tecnicamente. Ownership/release, corrente/precharge e domínio continuam pendentes.
- Reauditoria ADDR v3 `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_0139.json` SHA `1a7f050f1217efa1b428f83aec424c916b68b032b6c168ddb6da2e2db3d6499f`: quinto ponto TT ADDR1 rise setup +3000 ps PASS (exit 0, observer v2 com janela incompleta), −1000 ps em execução. 5 âncoras reauditadas; dois arcos TT ADDR0 com pares PASS/FAIL e +1000 ps preparados. Snapshot `build/phase3/p5_coverage_snapshot_20261205_0142.json` SHA `0c23d5afd01dea11753ecb5ca6fca6d5604f4fd0273cc8487a09f8f35021c9c9`. Fila original sessão 77028, runner PID 87712, ngspice PID 212105 observado ativo às 01h41, sem duplicação.
- Regressão: suíte `test_phase3_*.py` no contêiner Python 3.10 executou 81 testes sem falha de asserção após a correção B; dois setUpClass antigos falharam porque symlinks absolutos do host não resolvem em /work. As duas classes foram executadas no host com sucesso (5/5 read-to-write e 3/3 P2). Não alterar evidência histórica. P5 PROVISIONAL, P10 INCOMPLETE; electrical_qualification=NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 05/12/2026, 09h57 (Manaus) — 4×8 / matriz ADDR

- Campanha original `build/phase3/p5_addr_matrix_20261203_v2` concluída às 08h22, 36/36 saídas ngspice 0. Reauditoria independente v3: 18 PASS a +3000 ps e 18 FAIL a −1000 ps, um par por arco nos corners TT/SS/FF. O relatório `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_0952.json` SHA256 `03ed9571c975978dc89979014e82f689d44c52a2e313d40ddd306cbe5fa2bc62` preserva as observações, sem alterar a campanha original. Snapshot de cobertura `build/phase3/p5_coverage_snapshot_20261205_0952.json` SHA256 `e771a91185f5b48a587d9517636c4decbd0cde22718de0b909c22bf27f87f245`.
- Fila serial de bisseção `tools/phase3_p5_addr_refinement_queue_v3.py` SHA256 `2f1dc17040cc19ecabe864df611d9d653d2f8afcefc93927b7667a11843873c0`, compilada; testes do planejador 4/4 PASS. Usa lock da campanha e lock EDA do runner, relatórios imutáveis a cada rodada, sem repetir tentativas incompletas automaticamente. Rodada inicial `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_1796479002597487099.json` SHA256 `243c8e6a4519fa4501530c3475e89af283f23f67c44ee7db32c0b063e78c4c02`, 18 casos +1000 ps aguardando observação. Sessão 26754, runner PID 904838, ngspice PID 905035 ativo às 09h57, lock EDA HELD; primeiro caso TT ADDR0 fall setup +1000 ps. Até 72 refinamentos para intervalo de 250 ps em 18 arcos; auditoria de cada tentativa ainda pendente. Preservar a fila e evitar qualquer EDA concorrente.
- Branch integration/phase3-danilo-ss, HEAD 83d19301d5aa05a3c44139ec7310c03dfa75968b. P5 PROVISIONAL, P10 INCOMPLETE, electrical_qualification=NOT_CHARACTERIZED, signoff_achieved=false. Restam refinamentos legados, escrita ADDR/DATA, controles, PVT/carga/slew, ownership, SNM/domínio, Liberty/STA e reprodução/aceite/pacote final. Manter o foco 4×8 e preservar os demais tamanhos.


## Checkpoint — 05/12/2026, 10h06 (Manaus) — 4×8 / auditoria ownership PVT

- Auditoria `tools/phase3_p5_pvt_ownership_audit.py` SHA256 `09946e7fddca83ba0049dbfcd65d0b4b4c942a148ee2673f55984766387a937d`; testes `tools/test_phase3_p5_pvt_ownership_audit.py` SHA256 `a31b7f96c80152b560810f731eaccd959bc0eed9a6a7021f2f8e5f6ff8c88f28`, 3/3 PASS. Usa VDD efetiva, limiares lógicos 20/80%, limiares de chave proporcionais à alimentação, 50 µA e janela de 50 ps/3 amostras nativas. Verifica preflight, modelos, recibos e ondas; analisa condução/liberação da sonda fraca, carga/quiet do host e handoff.
- Relatórios nominais em `build/phase3/p5_pvt_ownership_audit_validation_20261205`: TT 17 PASS/1 INCONCLUSIVE SHA256 `918c0f0c28c7a3ca49906fa3d2d3b15f4d3ce6ce15648310941f8bbb42ec9abd`; SS 18 PASS SHA256 `4bd041f726f0bc55f26715dfae6f660816ba31512f22097467237a69475e01f1`; FF 16 PASS/2 INCONCLUSIVE SHA256 `75e194c54c5ad5a1b0774ad48f04a225c4585d6af4bfb1111fff0541014e19c1`. Nenhum FAIL por oposição sustentada. TT c2 bits 4/7, FF c2 bits 1/2/4/7 e FF c10 todos os bits carecem de testemunha de carga; handoff correspondente PASS. Preservar INCONCLUSIVE e revalidar semanticamente os suplementos históricos de P4 antes de qualquer aceite em domínio B.
- Às 10h05:53, fila ADDR sessão 26754, runner PID 904838 e ngspice PID 905035 ativos, 99,7% CPU, RSS ~1,64 GB, RAM disponível 3,4 GiB, swap usada 118 MiB, lock EDA HELD; primeiro caso TT ADDR0 fall setup +1000 ps, log 460381 bytes. Nenhum job duplicado. P5 PROVISIONAL, P10 INCOMPLETE, electrical_qualification=NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 05/12/2026, 10h12 (Manaus) — 4×8 / fontes semânticas da qualificação B

- O agregador `tools/phase3/qualification_b.py` SHA256 `d7c41bfa3862a95fbad64f7daa97971ef57903ce67a26fc31aff89ed715adbf0` exige agora observação extraída de fonte tipada por gate/item e igualdade exata com o veredito/valor original. Adaptador `tools/phase3/qualification_b_sources.py` SHA256 `12ae2f13a7ff639e7d1463912b413242b8094832fd118be52f4aeaec6766e6d0`: valida hashes de observador, relatório, preflight, recibo, entradas, onda, correntes, log, identidade física, condições e cobertura dos ciclos/lanes; preserva INCONCLUSIVE, impede transição inferida de DATA estável, valida coerência de energia/potência. Adaptadores implementados para os três observadores PVT integrados (público, interno, ownership); demais tipos ainda ausentes. Não constitui replay independente de waveforms nem aceite de domínio. Testes do agregador/adaptadores 10/10 PASS, incluindo tentativa de promover INCONCLUSIVE, ausência de witness, polaridade sem transição e fonte desconhecida.
- Inventário nominal `build/phase3/p5_b_nominal_source_inventory_20261205_1012.json` SHA256 `4ae87be1787218410991979e84882fa5412e252b6c64df97368f2acde9e28c85`, gerador `tools/phase3_p5_b_nominal_evidence.py` SHA256 `d535dffadfbc08f4994001353937c4e32758db098dbae07e27e4f8939871c9b9`. Por corner: 27 observações de controles PASS, 16 arcos CLK→DATA cobertos, 126 valores de timing/slew e energia/potência extraídos; função TT 183 PASS/27 INCONCLUSIVE, SS 210 PASS, FF 129 PASS/81 INCONCLUSIVE (inclui ciclos, lanes internos e amostras públicas). Ownership TT 17 PASS/1 INCONCLUSIVE, SS 18 PASS, FF 16 PASS/2 INCONCLUSIVE. Contagens são inventário parcial e incluem agregados e lanes, sem equivalência a número de testes independentes. Domínio nominal 1,8 V/27 °C/20 ns/50%/50 ps/10 fF ainda sem aprovação, sem limites numéricos inventados. Pendentes controles isolados, constraints, tACCESS, propagação interna, potência quieta, domínio completo, SNM, Liberty, reprodução e aceite.
- Às 10h11:19, ngspice PID 905035 da fila ADDR continuava no primeiro caso TT ADDR0 fall setup +1000 ps, CPU 99,2%, RSS ~1,64 GB, progresso log 141,452 ns de 161,45 ns. Preservar execução serial. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 05/12/2026, 10h19 (Manaus) — 4×8 / ADDR leitura e piloto escrita

- Primeiro refinamento TT ADDR0 fall setup +1000 ps concluído às 10h13 com exit 0, PASS, clock50 150,025 ns e ADDR50 149,025 ns. Reauditoria independente na sessão 18613 reproduziu integralmente `audit.json` SHA256 `951c921514e26ba8e0f0eef4113bc6fda2ee6182a58491bf652e5def6320e4cb`; preflight `51b9fdddefe941957d41af476a6ed78b9acecca19d0e54cc66e6cee416eb6d70`, attempt `0dcd99997279bf90ece8745932f2dc8d911900f95819a02054022ccb257b55f4`, waveform `1cb91ae15acb834a0e418a3121925171968de248cf5915203e60c412b82c1195`, log `36a3f0dffb0777e146f2a70c1bd1dc7ce9b9294eaa32bd9ac4063cbdcae13224`. Bracket TT desse arco passa a [-1000,+1000] ps; refinamento adicional necessário. Fila sessão 26754, runner PID 904838, prosseguiu automaticamente TT ADDR0 rise hold +1000 ps, ngspice PID 927233 ativo às 10h18:58, CPU 99,8%, RSS 1,64 GB, ambos locks exclusivos mantidos. Não duplicar.
- Novo piloto `tools/phase3_p5_write_addr.py` SHA256 `18a578e8c8cdbb432c0e06cdca4d5f7d55856f7e94f254b36c1d527187ba9a83`: reusa a transição idle→write da fixture DATA, pulso ADDR0/1 rise/fall setup/hold em CLK50 250,025 ns, payload 0x3C distinto das quatro palavras originais, leitura posterior de todas as linhas para detectar corrupção, exclusividade WL, validação de endereço e controles, corrente/ownership, gap entre hosts e hashes de entradas/observadores. Domínio exploratório offsets -1000 a +2000 ps. Teste `tools/test_phase3_p5_write_addr.py` SHA256 `12a8f7eca01c5679cfba14fba47d795e6cc9349cd3c5c220643a678678148f88`, 1 teste com 72 combinações de construção TT/SS/FF PASS; py_compile PASS. Sessão 18613 exit 0 preparou e revalidou 48 preflights (24 arcos, âncoras ±1000 ps), `build/phase3/p5_write_addr_pilot_20261205/<corner>/ADDR<pin>_<direction>_<mode>_<offset>ps`; exemplo TT ADDR0 rise setup +1000 SHA256 `433ea4064a906ca0346b898d5d48c75c62071b0e5dc77254f8b5ddd5d3d046fd`. Sem resultados elétricos ainda. Executar apenas após lock disponível `./tools/sram-eda python3 tools/phase3_p5_write_addr.py run <case> --timeout-s 14400`. Confirmar primeiro piloto e reavaliar casos inconclusivos sem diminuir critérios. Pendentes constraints de controle e demais gates. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 05/12/2026, 10h25 (Manaus) — 4×8 / setup e hold de controles

- Piloto `tools/phase3_p5_control_constraints.py` SHA256 `a93023c95c791ecb91f3f5df1184e674ddd5249ca595b7b6d7c57086103ecab1`, com estímulos CSb/OEb/WEb rise/fall setup/hold em leitura/escrita, âncoras ±1000 ps ao CLK50 250,025 ns, TT/SS/FF. Distingue comando capturado dos controles vivos conforme contrato temporal: restaura comando ativo em 254,05 ns, verifica READ_Q/WRITE_Q, WL selecionada ou todas inativas, retenção/captura dos oito FF_Q de leitura, DATA válido ou TE_B desabilitado, ownership e quatro readbacks para detectar corrupção. Em leitura usa sonda fraca após janela de amostragem para condução/liberação ou comprovar ausência de drive; em escrita usa payload 0x3C, corrente, gap e exclusividade do host. A regra de sucesso elétrico mantém INCONCLUSIVE quando witness necessário não é obtido. Teste `tools/test_phase3_p5_control_constraints.py` SHA256 `11d096416255e3fd57cc5fcff9d237f9c34fa9b518d4d597d4971bf318b83c45`, 1 teste com 144 combinações de deck PASS, py_compile PASS. Sessão 77241 exit 0 preparou e revalidou 144 preflights (72 arcos, 2 âncoras) em `build/phase3/p5_control_constraints_20261205/<corner>/<read|write>/<control>_<direction>_<mode>_<offset>ps`. Exemplo TT/read/CSb_fall_setup_+1000ps preflight SHA256 `34b4b4c218095f07f52bcbcf496a326e8a5ef88bbe0351854f74ed144100c9b9`. Sem transientes executados, sem limites caracterizados. Executar quando lock livre `./tools/sram-eda python3 tools/phase3_p5_control_constraints.py run <case> --timeout-s 14400` e validar piloto antes de expandir bissecção. Não confundir constraints de captura com arcos vivos tEN/tDIS.
- Fila ADDR sessão 26754 mantém locks exclusivos, runner PID 904838. Às 10h24:59, segundo caso TT ADDR0 rise hold +1000 ps PID 927233 com 11m55s, CPU 98,9%, RSS ~1,64 GB, progresso 103,713 ns de 161,45 ns. Primeiro caso PASS preservado. RAM disponível 3,6 GiB, swap 120 MiB, disco livre 837 GiB verificados durante preparação. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 05/12/2026, 10h29 (Manaus) — 4×8 / preparação DATA

- Sessão 5789 encerrada com exit 0; 192 preflights DATA revalidados (64 por corner TT/SS/FF, oito bits, rise/fall, setup/hold, duas âncoras ±1000 ps), dos quais 24 anteriores e 168 novos. Inventário de hashes `build/phase3/p5_write_data_preflight_inventory_20261205_1029.json` SHA256 `21d900943c8751186d7efdf502b10bc4b2e393f3973a26bb3e574ceb351ab5bf`. Preparação concluída, sem resultados elétricos dos novos casos. Executar piloto e auditar readback das quatro linhas, ownership e captura antes de expansão de refinamentos; aguardar lock EDA exclusivo.
- Às 10h28:43 fila ADDR sessão 26754, runner 904838, ngspice 927233 ativo (98,9% CPU, RSS 1,64 GB), log do segundo caso TT ADDR0 rise hold +1000 ps em 151,268 ns de 161,45 ns. RAM disponível 3,7 GiB, swap usada 140 MiB; locks campanha/EDA mantidos. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


### Checkpoint 05/12/2026 — distribuição da SRAM 4×8 em duas máquinas

- Máquina principal: `integration/phase3-danilo-ss`, HEAD `83d19301d5aa05a3c44139ec7310c03dfa75968b`. Continua responsável pela leitura ADDR, PVT, carga, slew e consolidação.
- Segunda máquina: branch local `integration/phase3-4x8-worker2`, commit `2c8e2529382bd84dfcd5c4140aebcca093783cc1`, worktree `../sram4x8-worker2-git-0coI27`. Manifesto de 384 casos (48 escrita ADDR, 192 escrita DATA, 144 controle), 2328 entradas, 780 blobs únicos (~9 MB), scripts e runbook em `exchange/phase3-4x8-worker2/`.
- Validação local: materialização e hashes dos inputs, imagem Docker, ngspice 44.2, 319 modelos por corner e seis preflights piloto passaram. Coletor validado sem resultados ainda publicados. Nenhuma simulação worker2 iniciada. `pilot` executa seis casos; `run` prossegue após positivos PASS e ausência de INCONCLUSIVE. Evidências são publicadas por caso com recibo, auditoria e arquivo comprimido dividido em partes de até 32 MiB; a máquina principal importa e reaudita sem merge.
- Push HTTPS bloqueado pelo erro `fatal: could not read Username for 'https://github.com': No such device or address`. Sem helper configurado, `gh` ausente, agente SSH indisponível e host key SSH não cadastrada. A branch remota ainda não existe. Bundle incremental `../sram4x8-worker2-20261205.bundle` criado e verificado, permitindo transferência e push por uma máquina autenticada.
- Estado de qualificação permanece `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Checkpoint — 2026-12-05T11:36:02-04:00 — plano distribuído 4×8

- Novo ponto de entrada [plano operacional distribuído](phase3_4x8_plano_distribuido.md) e AGENTS.md; M1 leitura ADDR/PVT/carga/slew/integração, M2 escrita ADDR/DATA/controles (384 casos, zero recibos remotos). Main HEAD/remoto 32bad925; worker remoto 69678e80.
- Seis refinamentos TT a +1000 ps PASS, exit 0 e hashes verificados; último audit SHA256 b6a8cd1898d8a99063841614130ac4ff5ef6310b086a04f6907e5703ccabab05. Às 11h35 fila M1 runner 904838, ngspice 1038599 SS ADDR0 fall setup +1000 ps, lock EDA mantido. Estado vivo M2 desconhecido; correção Docker publicada, ledger novo validado offline e pendente de sincronização. Atualizar plano e históricos a cada rodada. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-05T12:35:30-04:00 — retomada distribuída 4×8

- [Plano operacional canônico](phase3_4x8_plano_distribuido.md) atualizado; M1 HEAD/remoto 32bad925, M2 remoto 6fdf0256. M1 10/18 refinamentos +1000 ps PASS (6 TT/4 SS), exit 0 e hashes conferidos; relatório independente 12h29 com nove brackets [-1000,+1000] ps, SHA256 e2ca6cc06c0a0df76edb9c854ee076c00b3a1f20305ec9930ee51edc8d38648f. Décimo audit SS ADDR1 fall setup e242c97d428de0fef69c6ce1c7f49a790ee11a99844c70dc2252d0279b47f142. Runner 904838, ngspice 1119662 SS ADDR1 rise hold +1000 ps, ambos locks mantidos.
- M2 1/384 publicado/importado/reauditado (exit 0, INCONCLUSIVE), ADDR escrita TT ADDR0 rise setup +1000 ps, 4/4 readbacks válidos e ownership inconclusivo nos bits 1,2,4,7 por pads previamente no mesmo rail. Diagnóstico offline SHA256 020a705bcedec307af9bc827561648f809e816e960beb251f7387b469c402d9d; proposta de novo piloto com precharge complementar e critérios originais, ainda não executada. Estado vivo M2 indisponível; preservar propriedade/manifesto. Próximos M1-01/M1-06/M1-07 e coleta de recibos. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Documentação local sem publicação.

## Checkpoint — 2026-12-05T12:40:10-04:00 — coleta e diagnóstico preparado

- [Plano operacional canônico](phase3_4x8_plano_distribuido.md) atualizado. M2 remoto f61ef5b5; 2/384 publicados/importados/reauditados, ambos INCONCLUSIVE, 382 pendentes; TT ADDR0 rise setup −1000 ps exit 0, readbacks 2/4, ownership inconclusivo bits 1,2,4,7. Audit eefc4ade8f58c48114cdbefe9ba86493a615f5ea60dd23786e4076e50eff64e9. Ledger de coleta atualizado localmente.
- Diagnóstico positivo precharge complementar PREPARED_DIAGNOSTIC, tools/phase3_p5_write_addr_precharge_v2.py SHA256 a0a9f7858cafd7186a2ad6a128222e3d87aa7e1fa43560d6b925a8a22bcb9c0d, preflight 334aa36fd171cdc8d1533f112b3b3935dd06dcb86050ed39fbbace646447f1ce. Prepare/validate exit 0, somente oito fontes V_WPAY alteradas, teste offline da onda original rejeita witness incompleto. Sem nova simulação; coordenar M2 livre. M1 segue ativa runner 904838/ngspice 1119662; M2 estado vivo não confirmado. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais sem publicação.


### 2026-12-05T12:46:23-04:00 — M1-06: reconciliação nominal de ownership

- Relatório `build/phase3/p5_b_nominal_ownership_reconciliation_20261205_1247.json` SHA256 `4863dad59c45cbf600b26599b9412b4cddb8db09444641a48d3dcc95f07430f6`, exit 0, `MATCHED_HISTORICAL_P4_EVIDENCE_PENDING_B_REVIEW`. Recalculados hashes das três ondas, recibos exit 0, preflights, binding físico v6, auditor bruto, relatórios P4 e respectivos inputs imutáveis, decisão P2 e sete negativos históricos (7/7 rejeitados). Correspondência exata dos três eventos e 14 lanes: TT c2 bits 4/7, FF c2 bits 1/2/4/7 e FF c10 oito bits. Handoff bruto PASS, gates isolados, host forte on, fraco off, gap e quietude; witnesses históricos estáticos e read→write cobrem as janelas atuais. Preservados TT 17/18, SS 18/18, FF 16/18 brutos; aceite B pendente. Próximo: diagnóstico offline da ordem WL/SCLK e diferencial por arquitetura.
- M1 runner 904838/ngspice 1119662 ativo em SS ADDR1 rise hold +1000 ps (11m12s, CPU 99,7%, RSS 1,64 GiB, log 100,24 ns); ambos locks HELD, RAM disponível 5,1 GiB, swap 2,0/4 GiB. M1 10/18 PASS na rodada. M2 remoto f61ef5b5, 2/384 importados/reauditados INCONCLUSIVE, estado vivo não confirmado. Sem novo EDA ou publicação. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


### 2026-12-05T12:49:01-04:00 — M1-06: diagnóstico físico WL/SCLK

- Auditor offline `tools/phase3_p5_nominal_sense_order_diagnostic.py` SHA256 `b83640a5f5d236efc63d109c5a6d93d6f590f635dd04809401aa2a8350e3a33d`; relatório `build/phase3/p5_b_nominal_sense_order_diagnostic_20261205_1249.json` SHA256 `1be9d57c7d41554ca4692f2f4287412512d7d1a78a4a1a186b46bb90bf1a3183`, exit 0, DIAGNOSTIC_ONLY. Revalidados preflights, inputs, recibos exit 0, ondas, correntes e log, auditor bruto, mapeamento e cards de 8 tails/10 samplers/12 resets. 216 lanes (72/corner), bordas interpoladas com brackets nativos a 20/50/80%, diferencial assinado BL/BLB, sense e corrente tail StrongARM. Em bits nativos 0/1/2/4/5 o alias SCLK_SENSE aponta para o gate PFET sampler BL; o gate NFET tail está em `internals.json` (pnode8801/8768/8771/8780/8783). Nos StrongARM 3/6/7 o alias é o próprio gate tail. Os cruzamentos históricos e o delta 50 ps antes foram reproduzidos.
- Tail20 versus WL80: TT 24/72 gaps negativos, mínimo −51,742 ps, diferencial mínimo +18,136 mV; SS 0/72 negativos, mínimo +104,537 ps e +133,477 mV; FF 72/72 negativos, mínimo −107,562 ps, nove lanes com delta BL assinado negativo (8 nativas e 1 StrongARM), mínimo −12,860 mV. Tail50: 0/216 gaps ou deltas negativos, mínimos por TT/SS/FF +213,848/+473,338/+99,304 ps e +375,353/+550,501/+275,643 mV. Corrente tail StrongARM no cruzamento 20% em FF 0,010526–0,014543 µA; a 50%, 62,704–65,218 µA. Corrente tail nativa ausente da gravação. Estas observações não definem início físico de regeneração nem alteram critério B; preservar a lacuna de 24 TT/72 FF e solicitar revisão técnica da ordem/diferencial e domínio. Nenhuma alteração física.
- M1 runner 904838/ngspice 1119662 ativo em SS ADDR1 rise hold +1000 ps (13m50s, CPU 99,7%, RSS 1,64 GiB, log 132,28 ns); locks HELD. M1 10/18 PASS na rodada. M2 remoto f61ef5b5, 2/384 importados/reauditados INCONCLUSIVE, estado vivo não confirmado. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Sem novo EDA/publicação.


### 2026-12-05T12:54:04-04:00 — M1-01: décimo primeiro refinamento ADDR

- Host DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss, HEAD/remoto 32bad92560544a11bdacccd71909a21c5de84bd1. SS ADDR1 rise hold +1000 ps concluído às 12h51, exit 0, PASS, palavras 0x0F/0xAA estáveis, WL exclusiva, host quieto e controles válidos, offset medido +1000 ps. Audit SHA256 `a3c6048dcefd9be4cfee8251c5cbd5344b8df8c57b989015c7e7b836321bd4c5`, onda `16dfc03e1e0024b9280bd199d430638039063e9f4a56cdf3de1cdddb71f58d9f`, preflight `8f70efa3b21fc008820bda325d1f059219a8ac48ee07a6d0f0faa871d10205fa`, log `75a44c1ba23311140bf5591a1cb8629fa33570e59db9350bef1eb6b27a2bd701`. Todos os 11 exits e hashes revalidados. Relatório independente `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_20261205_1254_readonly.json` SHA256 `4f5e091ed0592407a4f277d104b8de67330078e1025d52a2d9e10189863d6690`, exit 0, 11/18 brackets [-1000,+1000] ps, próximo ponto 0 ps, 0/18 com largura ≤250 ps.
- Às 12h53 runner 904838 e ngspice 1141407 ativos no último SS ADDR1 fall hold +1000 ps, ambos locks HELD; 11 PASS, 1 ativa, 6 FF pendentes na rodada. RAM 4,8 GiB disponíveis, swap 2,0/4 GiB. M2 remoto f61ef5b5ec2607ae168fd064095db7f7b35f93d2 sem novo recibo, 2/384 importados e reauditorados INCONCLUSIVE, estado vivo não confirmado. Continuar fila M1, coleta M2 e revisão offline. Alterações locais; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


### 2026-12-05T12:55:34-04:00 — M1-02 a M1-05: verificação de prontidão

- Relatório `build/phase3/p5_m1_pending_preflight_reaudit_20261205_1255.json` SHA256 `e42f29a9365dfea6a14317020fc8841ae1fc707ec9676344e0acdb069b26e81b`, exit 0, PREPARED_ONLY: 36/36 preflights validados no ambiente EDA com runners existentes, identidade/transformação de decks, hashes de inputs e fechamento de modelos; todos os 36 diretórios sem artefatos de tentativa. M1-02 6 legado, M1-03 3 controles SS, M1-04 15 PVT, M1-05 6 cargas e 6 slews. Nenhuma execução EDA iniciada; liberar somente após dependências e locks.
- Às 12h55 M1 runner 904838/ngspice 1141407 ativo em SS ADDR1 fall hold +1000 ps (3m39s, CPU 99,8%, RSS 1,64 GiB, log 4,01077 ns), locks HELD, RAM disponível 5,1 GiB, swap 2,0/4 GiB. 11/18 PASS; M2 remoto f61ef5b5 sem novo recibo, 2/384 INCONCLUSIVE e estado vivo não confirmado. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais.


### 2026-12-05T12:57:01-04:00 — M1-06: complemento do diagnóstico FF

- Relatório `build/phase3/p5_b_nominal_ff_bl_zero_diagnostic_20261205_1256.json` SHA256 `25883f0a8c85f13dc4b0e871efa462aa69e11986f32259071bef2ed5b41cb099`, exit 0, DIAGNOSTIC_ONLY. Revalidados hashes da onda, correntes, preflight, recibo e diagnóstico anterior. Nas nove lanes FF com diferencial BL assinado negativo em tail20, cruzamento de zero único 9,651–26,665 ps após tail20 e 180,451–198,073 ps antes de tail50, com diferencial positivo nas amostras restantes até tail50 (9/9). Gate tail no zero 0,38970–0,44132 V. StrongARM c15 bit6: cruzamento 313,03769264 ns, bracket nativo [313,023625;313,045301] ns, corrente tail interpolada 0,060362 µA e apenas uma amostra nativa entre tail20 e cruzamento; corrente nativa das oito outras lanes ausente. Não se deduz início físico de regeneração, margem mínima de diferencial ou aceite B com base nesses cruzamentos. Preservar critérios e evidência bruta.
- Às 12h56 runner 904838/ngspice 1141407 ativo (SS ADDR1 fall hold +1000 ps, 5m13s, CPU 99,4%, RSS 1,64 GiB, log 23,7608 ns), locks HELD; 11/18 PASS. M2 remoto f61ef5b5 sem novo recibo; 2/384 importados/reauditados INCONCLUSIVE, estado vivo não confirmado. Continuar M1-01 e coleta, revisão B pendente. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais.


### 2026-12-05T12:59:07-04:00 — M1-02: fila serial preparada

- Novo runner `tools/phase3_p5_addr_legacy_refinement_queue.py` SHA256 `8f633f98d02aa208dd222a7be072b9cafed598b9830a893e8df05c6f469541d5`. Reutiliza o planejador legado e o runner original, registra relatórios por rodada, confere tentativas existentes, adquire os locks de campanha e exige 18/18 brackets M1-01 ≤250 ps antes de executar M1-02. Cada simulação mantém o lock EDA existente. Encerra somente com seis brackets legados ou erro de evidência. `py_compile` e `--check` no container exit 0, 6/6 AWAITING_OBSERVATIONS; execução real ainda não testada. Comando elegível após M1-01: `./tools/sram-eda python3 -u tools/phase3_p5_addr_legacy_refinement_queue.py build/phase3/p5_addr_legacy_refinement_20261205 build/phase3/p5_addr_matrix_reaudit_20261205 build/phase3/p5_addr_matrix_20261203_v2 build/phase3/p5_addr_refinement_20261205 --resolution-ps 250 --timeout-s 14400`. As polaridades dos seis arcos legados são complementares às do ADDR0 da matriz v3; mesmos PEX/binding/condições nominais, estímulos e observador distintos.
- Às 12h58 runner 904838/ngspice 1141407 ativo em SS ADDR1 fall hold +1000 ps (7m21s, CPU 99,2%, RSS 1,64 GiB, log 51,5736 ns), locks HELD; 11/18 PASS. Worker2 remoto f61ef5b5 sem novos recibos; 2/384 INCONCLUSIVE, estado vivo não confirmado. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Documentos e novo runner locais.


### 2026-12-05T12:59:37-04:00 — M1: recuperação do monitoramento

- A consulta à sessão de terminal antiga 26754 retornou `write_stdin failed: Unknown process id 26754`. Consulta independente `ps`, `/proc/1141407/cwd`, log e `lslocks` exit 0 confirmou runner 904838 e ngspice 1141407 ativos no SS ADDR1 fall hold +1000 ps (7m57s, CPU 99,3%, log 60,0565 ns), ambos locks HELD. Monitorar pelos PIDs/artefatos; nenhuma reinicialização necessária. M1 11/18 PASS; M2 remoto f61ef5b5, 2/384 INCONCLUSIVE, estado vivo desconhecido. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


### 2026-12-05T13:05:41-04:00 — M1: diagnóstico dos dois pilotos ADDR da M2

- Host DESKTOP-FQDJ09B, main 32bad92560544a11bdacccd71909a21c5de84bd1, remoto worker2 f61ef5b5ec2607ae168fd064095db7f7b35f93d2. Relatório `build/phase3/p5_write_addr_pilot_20261205/worker2_addr_pair_fixture_gate_diagnosis_20261205_1301.json` SHA256 `d2d04859c0a216c6683800fc5600eef3bdd346e10e6807034ed9655f4399f499`, exit 0, DIAGNOSTIC_ONLY. Recalculados hashes de manifesto, recibos, chunks, attempts, preflights, logs, ondas, audits e exitcodes dos dois casos. Única condição falsa do fixture em ambos: ownership.isolated (witness de carga ausente bits 1/2/4/7). Leituras iniciais 2/2, controles, endereço, payload, gap de 30 amostras e condições do fixture das quatro releituras válidos; sem oposição sustentada. +1000 ps tem 4/4 releituras e WL exclusiva; −1000 ps tem 2/4 (linhas 0/1 falham) e WL alvo ausente. Ambos permanecem INCONCLUSIVE; negativo ainda não é âncora FAIL válida. Prova de precharge complementar preparada, pendente execução coordenada com M2 livre.
- Às 13h04 runner 904838/ngspice 1141407 ativo em SS ADDR1 fall hold +1000 ps, 13m24s, CPU 99,4%, RSS 1,64 GiB, log 125,669 ns, locks de campanha e EDA HELD na inspeção. 11/18 refinamentos PASS; M2 2/384 recibos INCONCLUSIVE, estado vivo desconhecido. Continuar M1-01 e coleta M2. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Alterações locais.


### 2026-12-05T13:09:10-04:00 — M1-01: conclusão da rodada inicial SS e início FF

- Host DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss, HEAD/remoto 32bad92560544a11bdacccd71909a21c5de84bd1. SS ADDR1 fall hold +1000 ps concluído às 13h07, exit 0, PASS, palavras 0xAA/0x0F estáveis, WL exclusiva, host quieto, controles válidos, offset medido +1000 ps. Audit SHA256 `f1e86f5b8a487aeeb5b0a136352e492ce77f00da2ef875bc48bcddf7a812bee5`, onda `6a87e9c20f04468b1fc2082ce4cc01f110f33384f7c83833303c5c7d7c002ab1`, preflight `b0b0e3b31e198e4f75b62a88ea72f6e35172b3321fdb498a2caf0000500f649c`, log `8dfc117f1ba6ba26b73aadcc73d8f1f0daf74535736e4a6cbb7b2060157b3243`. Todos os 12 exits e hashes de audit/preflight/onda/log conferidos. Relatório independente `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_20261205_1308_readonly.json` SHA256 `3de657ea38b0db575fa63063acd51c521b7f9aff34e3fb8c68ab191778bdda43`, exit 0, 12/18 brackets [-1000,+1000] ps, próxima bisseção 0 ps, 0/18 ≤250 ps.
- Às 13h08 fila passou automaticamente a FF ADDR0 fall setup +1000 ps, runner 904838/ngspice 1162806 (56 s, CPU 99,9%, RSS 0,94 GiB), locks HELD, RAM disponível 5,9 GiB na inspeção inicial FF, swap 2,0/4 GiB. 12 PASS, 1 ativa, 5 restantes na rodada. Worker2 remoto f61ef5b5ec2607ae168fd064095db7f7b35f93d2, 2/384 INCONCLUSIVE importados, estado vivo desconhecido. Continuar M1-01 e coleta M2. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Alterações locais.

### 2026-12-05T13:17:13-04:00 — M1-06: preflight de diagnóstico de corrente de sense e cobertura P5

- Snapshot `build/phase3/p5_coverage_snapshot_20261205_1309.json` SHA256 `016c0f4fe47da805118824360039a6ea921371814f21dae9369a8918795dde18`, PROVISIONAL_COVERAGE_SNAPSHOT, 46 fontes verificadas. ADDR v3: 12 REFINEMENT_REQUIRED, 6 AWAITING_OBSERVATIONS, 6 NOT_IN_V2_CAMPAIGN cobertos pela campanha legada (6 REFINEMENT_REQUIRED). SNM mismatch TT 480 casos bistáveis medidos (240 por modo), 539 tentativas. tEN nominal SS CSb/OEb/WEb 0/16 por grupo; demais grupos de controle nominal e tCLK_TO_DATA/DATA_slew 16/16. Liberty EXPERIMENTAL_PILOT_NOT_QUALIFIED.
- Preparado `tools/phase3_p5_nominal_sense_current_probe.py` SHA256 `229b2458621df79f39c739da73e95618ccbc012d6c1998ca617f55fa0fcf8e08`. `py_compile`, `prepare all` (chunk eb3f86) e `check all` (chunk 978613) exit 0. Novo destino `build/phase3/p5_b_nominal_sense_current_probe_20261205/{TT,SS,FF}`, DIAGNOSTIC_ONLY. Revalidados 319 modelos/corner, recibos e preflights nominais, identidade GDS/PEX/binding e cinco cards físicos NFET (bits 0/1/2/4/5: X1318/X63/X1614/X105/X658). Única alteração no deck: cinco vetores de corrente id acrescentados às linhas .save e wrdata currents.dat; todos os demais arquivos e estímulos iguais ao nominal. Preflights TT/SS/FF SHA256 `b9552d44645d6534949d6284b8d8e10a0ad5a34ac9c52d259a51978acace7d6b` / `3062262ff457ba409d8f48b0e2389b09384dacaf35cd732d3fbcca3dfc8423aa` / `308025b741d2108b15eb749774d4fc317b7d0154d0ead18c0aa9218dca5301bb`. Nenhuma simulação do diagnóstico iniciada; executar após trabalhos prioritários e lock livre, começando FF (`./tools/sram-eda python3 tools/phase3_p5_nominal_sense_current_probe.py run FF`), auditar correntes e ondas para revisão do início de regeneração, sem mudar critério de B.
- Às 13h16:20 runner 904838 e ngspice 1162806 ativos em FF ADDR0 fall setup +1000 ps, 8m36s, CPU 99,6%, RSS 1647332 KiB, log 70,386 ns/161,45 ns; locks de campanha e EDA HELD. RAM disponível 6,2 GiB, swap 2,1/4 GiB. M1 12/18 PASS, 0/18 brackets ≤250 ps. M2 remoto f61ef5b5ec2607ae168fd064095db7f7b35f93d2 reconfirmado, 2/384 INCONCLUSIVE publicados/importados, estado vivo desconhecido. Fila principal mantida, sem EDA adicional. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Alterações locais.

### 2026-12-05T13:26:43-04:00 — M1-01/M1-07: primeiro FF PASS e terceiro recibo worker2

- M1: FF ADDR0 fall setup +1000 ps completou exit 0, PASS, offset medido +1000,0000000000284 ps; palavras 0x55/0xAA estáveis, WL exclusiva, host quiet e controles válidos. Audit SHA256 `f67c867e6e98a20d726f5981234e90b061e819fefb6005663853aeca10c4f952`, onda `6c3db92edb03640ddcf7f7ab1bdb1d3e0ac1645a4b4d9393c62ae079d4685512`, preflight `ab30f03048fa30c39ac5e0edc29bf5df9cc0238045196c40f5ae51fa313f0115`, log `e8bd4bb46ffd923e137b6e3397cfddfa453286cf58b12c354d24750d90ce0ba1`; hashes recalculados e correspondentes ao audit. Relatório independente `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_20261205_1326_readonly.json` SHA256 `3f87555ea41288db1a97a99b186cbd5746be212a4eecb3b64fa68cbc4abb00ac`, exit 0, 13/18 brackets [-1000,+1000] ps, próximo ponto 0 ps, 5 aguardando observações, 0/18 ≤250 ps. Fila M1 avançou automaticamente ao FF ADDR0 rise hold +1000 ps, runner 904838/ngspice 1184241 às 13h25 (CPU 99,9%, RSS 1417880 KiB), ambos locks HELD; 13 PASS, 1 ativa, 4 restantes na rodada. RAM disponível 5,0 GiB, swap 2,1/4 GiB, disco livre 831 GiB.
- M2: remoto e worktree de coleta `00e1ff0fb8bcf42e8d338821efc1d6f73a6ab121`, terceiro recibo coletado e reauditorado (exit 0, 2328 inputs/384 casos verificados). TT DATA0 rise setup +1000 ps PASS, exit 0, offset +999,964263 ps e slew 30,00199 ps, fixture válido, WL exclusiva, 4/4 releituras 0x55/0xAB/0x0F/0xF0, ownership isolado, sem overlap, weak host off, testemunhas de carga 8/8. Audit `a07d0167263e7ddac2992d35c84a52e83758f692afd846c9fc9cfc66d5dfa517`, onda `edc59797895a6cf5e9683af065c2fde9ad68785cf8a08f13874d46ef239ad765`, preflight `51d1022a89c2501b9180a2a170d8010d7247ab3b1b837f7afcebb6356dc4aa17`, log `425d3df3a6a65b4bfdb5915ec65fb6cde728b8c7983e99d44191cd147ed32f49`, recibo `df2366d9e75c648c2b39b8b4d7ea9b00265dbf0ef4d5a5f021f0ab96b4c092ca`; hashes conferidos. Ledger de coleta regenerado às 13h26, 3/384 publicados/importados/reauditados, ADDR 2/48 INCONCLUSIVE, DATA 1/192 PASS, controles 0/144; 381 sem recibo, 3/6 pilotos. A âncora DATA negativa e revisão dos ADDR inconclusivos continuam pendentes. Estado vivo M2 desconhecido; remoto reconfirmado às 13h25.
- Prosseguir M1-01 e coleta M2; preservar propriedade dos casos e bloqueio de expansão dos pilotos com INCONCLUSIVE. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais, sem publicação adicional.

### 2026-12-05T13:29:09-04:00 — M1-06: observador de corrente de sense preparado e validado

- `tools/phase3_p5_nominal_sense_current_audit.py` SHA256 `e8e19ee70041531c9ce13b6e5ec8a31ef5d25f9d5ee98b3768d769a933b81157`, py_compile exit 0. Observador independente verifica preflight, 319 modelos no recibo, exit/horizonte/erros e hashes de onda, correntes e log; cruza WL80, tail20/50/80 e zero de diferencial BL com correntes e brackets nativos, conserva amostras nativas de corrente entre tail20−50 ps e tail50. Usa mapeamento físico do diagnóstico nominal pinado e compara onda de replay com a histórica por hash/grade/delta de tensões, sem impor tolerância ou limite elétrico novo.
- Validação offline `--historical` exit 0 nos três corners, 72 lanes/corner e 27 com corrente StrongARM/corner. Relatórios `build/phase3/p5_b_nominal_sense_current_historical_{tt,ss,ff}_20261205.json`: TT SHA256 `1845927cc05b7ebdb56fb419ae1ed632f484a795ae632d5a2ee37c31379c43f0`; SS `6e265c455e03819d762452fd2257b3d79c1979b91f3fdbd6e07c89704c772744`; FF `ff9a79990d291681c7c232c43616fd7200d91dadf7b19b28a874690a1ad74b73`. Reproduz os 9 diferenciais negativos e 9 zeros FF, 0 TT/SS. FF c15 b6 StrongARM: corrente interpolada 60,362 nA no zero 313,03769264055734 ns, bracket nativo [313,023625;313,045301] ns. Outros oito zeros são native e ainda sem corrente. O replay com 8/8 vetores ainda não executado nem validado. Após ordem da fila M1 e lock livre, executar `./tools/sram-eda python3 tools/phase3_p5_nominal_sense_current_probe.py run FF`, depois `./tools/sram-eda python3 tools/phase3_p5_nominal_sense_current_audit.py FF build/phase3/p5_b_nominal_sense_current_replay_ff_20261205.json`; repetir TT/SS conforme revisão.
- Às 13h28:35 M1 runner 904838/ngspice 1184241 ativo em FF ADDR0 rise hold +1000 ps, 4m50s, CPU 99,9%, RSS 1646008 KiB, log 20,9082/161,45 ns e ambos locks HELD. M1 13/18 PASS, 0/18 brackets ≤250 ps. Remoto M2 `00e1ff0fb8bcf42e8d338821efc1d6f73a6ab121` reconfirmado, 3/384 recibos (1 PASS, 2 INCONCLUSIVE), estado vivo desconhecido. Continuar fila e coleta. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Sem EDA extra ou publicação.

### 2026-12-05T13:31:58-04:00 — M1-07: comparação de fixture ADDR/DATA/controles

- Relatório offline `build/phase3/p5_write_addr_pilot_20261205/worker2_addr_data_control_fixture_comparison_20261205_1331.json` SHA256 `415beb075ca5ac178f6d4cb5343b3b6250e4bf97c1e2e17ab1617653672c3e66`, exit 0, DIAGNOSTIC_ONLY. Revalidou hashes dos audits/ondas/preflights/logs e exit 0 dos ADDR e DATA +1000 ps. DATA: sete lanes estáticas aceitas com corrente quieta e sem amostra acima do limite após evento 249 ns, bit 0 dinâmico aceito, 8/8 testemunhas. ADDR: fechamento 248,527771578 ns, quatro dinâmicas aceitas e quatro estáticas sem testemunha (bits 1/2/4/7), sem overlap sustentado e 4/4 readbacks. Mesmo observador aceita lane estática quando a evidência atende aos critérios; não alterar critérios nem reinterpretar ADDR como PASS.
- Conferidos 72/72 hashes dos decks selados de controle em escrita: todos têm PWL HOST_EN/HOST_WEAK_EN idênticos ao piloto ADDR e fontes programadas weak 0x55 antes da abertura/strong 0x3C após fechamento (bits 1/2/4/7 com mesmo rail). Os dois pilotos de controle selados são de leitura; portanto, mesmo após a revisão ADDR, examinar representatividade e fixture dos controles de escrita antes de expansão. É risco de fixture por estrutura compartilhada, sem classificação elétrica de controles por ausência de ondas. Manter os 384 casos selados e propriedade M2; qualquer complemento exige versão e coordenação.
- Às 13h30:29 M1 ngspice 1184241 ativo há 6m43s, CPU 99,8%, RSS 1646008 KiB, log 46,7764/161,45 ns. M1 13/18 PASS, M2 3/384 recebidos na última coleta, estado vivo desconhecido. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais.


### 2026-12-05T14:22:31-04:00 — M1-01 / M1-07: 17 âncoras e quarto recibo

- M1: replanejamento somente leitura exit 0 `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_20261205_1421_readonly.json`, SHA256 `46c5360bb4ec39042ae35adbfb7b25673860c93b7c5bea407e84ee6ad3a7dda7`. 17/18 PASS a +1000 ps (TT 6, SS 6, FF 5), 17 brackets [-1000,+1000] ps, próximo ponto 0 ps, 0/18 ≤250 ps. Último FF ADDR1 fall hold +1000 ps ativo, runner 904838/ngspice 1252210, CPU 99,9%, RSS 1642552 KiB; ambos locks HELD às 14h20. Snapshot `build/phase3/p5_coverage_snapshot_20261205_1422.json`, SHA256 `893bc711b914dd018fd37bd362aaec2f7b7270989fd43ec85725e9ef2fdb0cde`, exit 0.
- M2: remoto `dad3a82e346924113c7b3da3f25159f8f6d29190`, coleta fast-forward e reauditoria independente exit 0 de 4 casos, 2328 inputs/384 casos verificados. DATA0 rise setup -1000 ps TT FAIL elétrico com fixture válida, ownership isolado, offset -1000,0363545412654 ps, readback da linha 1 (0xAB esperado) falhou, demais 3 passaram. Audit SHA256 `13d8b2b73ddbb61e75f6f73cc1e3fd595f4640b1699e5b78e108ef0ec64dd006`. Par DATA +1000 PASS/-1000 FAIL, 2 ADDR INCONCLUSIVE preservados. Ledger atualizado 14h21:31: 4/384 (1 PASS, 1 FAIL, 2 INCONCLUSIVE), 380 sem recibo; 4/6 pilotos. Estado vivo M2 desconhecido. Aguardar publicação dos dois pilotos de controle e tratar gate de expansão; não duplicar casos.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais, nenhuma EDA extra iniciada.


### 2026-12-05T14:28:25-04:00 — Benchmark OpenMP autorizado, preparação isolada

- Host M1 Ryzen 7 5800H (8 núcleos/16 threads), RTX 3060 Laptop 6144 MiB (5998 MiB livres na inspeção), GPU 0% e Docker EDA sem DeviceRequests. Ngspice 44.2 com KLU e libgomp, deck e runner oficiais fixam 1 thread. CUDA/nvcc não localizado no host WSL nem no container; CUSPICE oficial é derivado do ngspice 27 e suporta subconjunto de dispositivos, requer validação separada.
- Criado `tools/phase3_p5_addr_openmp_benchmark.py`, SHA256 `cc1ba0f92227187ca3a787999f99df8932dedefbc6814495b3c5947c25a06e2e`. Quatro variantes 1/2/4/8 threads em `build/phase3/p5_addr_openmp_benchmark_20261205`, referência TT ADDR0 fall setup +1000 ps PASS, PEX e 319 modelos preservados. Somente linha num_threads e variável OMP mudam; validação offline 4/4, py_compile exit 0. Benchmark mede tempo, RSS, exit, auditoria elétrica existente, desvio de forma de onda e speedup contra repetição 1 thread. Escopo DIAGNOSTIC_ONLY, sem promoção automática.
- Tentativa `run --threads 2` retornou WAITING_FOR_EDA (exit 1) antes de criar tentativa, pois fila M1-01 possui lock. Nenhuma simulação adicional iniciada, fila intacta. Quando M1-01 liberar os locks e o plano permitir o ensaio, executar sequencialmente `./tools/sram-eda python3 tools/phase3_p5_addr_openmp_benchmark.py run --threads 1` e variantes 2/4/8; validar ganho e equivalência antes de alterar execução oficial. Não interromper caso ativo nem disputar lock entre casos. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


### 2026-12-05T14:33:25-04:00 — Pausa controlada M1-01 e execução do benchmark OpenMP 8

- Às 14h31 a rodada +1000 ps já havia terminado. Confirmados 18/18 PASS (6 TT/6 SS/6 FF), exit 0 e reauditoria independente igual aos audits armazenados. A fila iniciou TT ADDR0 fall setup 0 ps. Por autorização explícita do usuário, SIGSTOP aplicado ao runner 904838, SIGTERM ao ngspice filho 1272944 identificado pelo cwd, SIGCONT ao runner para gravar exit -15. Ambos encerrados, locks liberados. Sem onda ou audit para o caso interrompido; nenhuma classificação elétrica. Tentativa integral arquivada em `build/phase3/p5_addr_interrupted_20261205/TT/ADDR0_fall_setup_+0ps_1431`; recibo interruption.json SHA256 `e2b00785ce99a91f53abafe686c836882ba993041cf25e2c3002e3e7f5e8f61c`. Caso 0 ps repreparado com identidade original.
- Relatório somente leitura `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_20261205_1432_readonly.json` SHA256 `47d41bc4cf15638f3562ef4b20784abb009fa6aef99b342ffd7c935fad56ea51`, exit 0. 18 arcos com -1000 FAIL/+1000 PASS/+3000 PASS; 18 pontos 0 ps preparados, 0 brackets ≤250 ps.
- Benchmark iniciado com `./tools/sram-eda python3 -u tools/phase3_p5_addr_openmp_benchmark.py run --threads 8`, sessão 97397, runner 1274375, ngspice 1274404, início 14h32:28. Caso TT ADDR0 fall setup +1000 ps, referência histórica 980,339 s (intervalo entre attempt e exitcode; inclui overhead de registro), preflight 8 threads SHA256 `5c8d0db3ed1dfcd42ba5b3d0b5ebf439c0abbfc77c6ab68a18452fb534b37162`. OMP_NUM_THREADS=8 e num_threads=8 confirmados, locks ativos; na inicialização 1 thread observada, sem conclusão de ganho. Auditar exit, hash da onda, resultado e desvio, comparar tempo, RSS e condições de execução; somente adotar 8 threads na fila após validação. Preservar runner v3 original e seus hashes, não modificar preflights históricos. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

### 2026-12-05T14:37:49-04:00 — M1-01: OpenMP ativo e política de retomada documentada

- M1 DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss, HEAD `32bad92560544a11bdacccd71909a21c5de84bd1`. Às 14h36, runner 1274375 e ngspice 1274404 ativos; oito threads observadas, 204% CPU acumulada, 1.640.420 KiB RSS, transiente em 15,8363 ns. Ambos locks HELD. Ainda sem recibo final, equivalência ou speedup comprovados.
- AGENTS.md regra 6 e plano seção 4.1 registram critérios de adoção OpenMP, preservação de evidências, referência histórica e fallback serial. M1-01 mantém 18/18 PASS em +1000 ps, 18 pontos de 0 ps preparados, 0 brackets ≤250 ps. M2 última coleta 4/384 auditados (1 PASS, 1 FAIL, 2 INCONCLUSIVE), estado vivo não verificado nesta rodada; último remoto conhecido dad3a82e346924113c7b3da3f25159f8f6d29190. Próxima ação: acompanhar benchmark até conclusão, auditar e aplicar decisão da seção 4.1.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais.

Referência operacional: `docs/phase3_4x8_plano_distribuido.md`, seção 4.1.

### 2026-12-05T15:29:38-04:00 — M1-01: benchmark OpenMP concluído e reauditoria

- M1 DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss, HEAD 32bad925. Benchmark TT ADDR0 fall setup +1000 ps finalizado às 14h46:20, exit 0, PASS, 832,050 s (13m52s), RSS pico 1.643.000 KiB. Referência histórica 980,339 s (16m20s), redução observada de 15,13%, fator 1,178; a referência inclui overhead de registro e não há repetição contemporânea de uma thread. Oito threads observadas durante a execução.
- Onda idêntica byte a byte, SHA256 `1cb91ae15acb834a0e418a3121925171968de248cf5915203e60c412b82c1195`, 9.775 linhas, horizonte 161,45 ns, desvio máximo 0 V nos vetores registrados, offset +1000 ps igual à referência. Inputs e hashes de preflight/onda conferidos nas duas tentativas. `build/phase3/p5_addr_openmp_benchmark_20261205/threads8/benchmark.json` SHA256 `ad923271f3005cb660ee65b2f100240b418b6aeca80903b128a15debf6ace490`; audit SHA256 `f7224852787b35cc1ba8e995730b5b09694b0ac0c1fae2b8ba91a86521fa4c27`. Escopo DIAGNOSTIC_ONLY, equivalência demonstrada para este caso.
- Às 15h28 nenhum ngspice/runner M1 ativo, locks livres, RAM disponível 6,4 GiB, swap 2,1/4 GiB. M1-01: 18/18 PASS em +1000 ps, 18 pontos 0 ps preparados, 0 brackets ≤250 ps. Próxima ação: execução multithread versionada e validação de desempenho/TT/SS/FF, preservando evidência anterior; nenhuma nova simulação lançada nesta consulta. M2 não reconsultada nesta rodada. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Alterações locais.

Referência operacional: `docs/phase3_4x8_plano_distribuido.md`, seção 4.1.

### 2026-12-05T18:06:01-04:00 — Consulta M1 e coleta dos seis pilotos M2

- M1 DESKTOP-FQDJ09B, HEAD 32bad925, às 18h04 sem ngspice/Magic nem runner ativo, locks livres, RAM disponível 6,3 GiB, swap 2,0/4 GiB. M1-01 mantém 18 PASS e 18 pontos 0 ps preparados; execução multithread versionada ainda pendente. Benchmark anterior 832,050 s, exit 0, PASS diagnóstico.
- M2 remoto confirmado em `563ceef876ecbf5854b0a0a8f54c533a90bc83bf`; coleta fast-forward e reauditoria independente exit 0, 2328 inputs/384 casos verificados, 6/6 pilotos auditados (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 âncoras sem recibo. CSb leitura TT fall setup: +1000 ps: FAIL, audit SHA256 `64faeb5a0254e5116e91264c426e4dbbcc63fcb91412618533ffd53ef85a48e9`, fixture_valid=True, mode_valid=False, function_valid=False, ownership_valid=False; -1000 ps: FAIL, audit SHA256 `4b9715e869f1760d5c9a7fd8231431b5a2d6c15996e35d90e0fdbb7d653ad09a`, fixture_valid=True, mode_valid=False, function_valid=False, ownership_valid=False. Revisão necessária antes da expansão. Estado vivo M2 não acessado.
- Próximos: implementação e validação multithread M1-01, revisão dos pilotos M2; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Nesta consulta nenhuma nova simulação iniciada. Alterações locais.

Referência: `docs/phase3_4x8_plano_distribuido.md`.

### 2026-12-05T18:27:12-04:00 — M1-01: retomada OpenMP v4 e diagnóstico M2

- M1 DESKTOP-FQDJ09B, branch `integration/phase3-danilo-ss`, HEAD/remoto `32bad92560544a11bdacccd71909a21c5de84bd1`. Preflight v4 `--check` exit 0, 18 arcos aguardando observações. Fila iniciada 18:23:44, sessão 50557, runner PID 1577249, ngspice PID 1577272, docker exec PID 1577162. Caso SS ADDR0 fall setup +1000 ps em `build/phase3/p5_addr_refinement_20261205/SS/ADDR0_fall_setup_+1000ps/openmp8_v4`. Ambos locks exclusivos mantidos. Às 18:27:12, ngspice 8 threads, CPU 139%, RSS 1644176 KiB, RAM disponível 6,6 GiB, swap usada 1,1 GiB. Log avançando no transiente; recibo final pendente. Preflight SHA256 `0d16de5acb5797e3c35120c2d2c7eaaae645784f4164f6abed72d7ebb34bfeb2`. Validar SS e FF contra onda original byte-idêntica e ganho histórico antes de expandir OpenMP. Se falhar, auditar e retomar serial v3 preservando tentativas. 18/18 âncoras +1000 ps PASS históricas, 18 pontos 0 ps preparados, zero brackets ≤250 ps.
- M2 remoto/worktree de coleta `563ceef876ecbf5854b0a0a8f54c533a90bc83bf`, 6/384 recibos publicados/importados/reauditados (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes. DNS DESKTOP-P4UHIV5 sem resolução; processo vivo e recursos não verificados. Preservar propriedade M2 e não duplicar EDA. Ledger de coleta ainda com quatro recibos; atualizar localmente a partir das evidências verificadas.
- Diagnóstico offline CSb TT leitura setup ±1000 ps: ambos `fixture_valid=true`, 2/2 inicial e 4/4 readbacks posteriores PASS, seleção/modo/ownership inválidos. +1000 ps: CSb baixo desde 249,05 ns antes de CLK50 250,025 ns; READ_Q ≤30 µV em 254,5–259,95 ns e WL0/WL1 inativas. -1000 ps: READ_Q ≤320 µV, WL inativas. Ambas mantêm dado antigo 0xAA; +1000 ps DATA0 ≈−0,076 V e DATA1 ≈1,83 V em 260,95–261,4 ns, esperava 0x55. Operação posterior recuperada. Hipótese a testar: margem insuficiente no caminho CSb→D de captura; medir D/CLK ou estender âncora positiva em campanha diagnóstica versionada, coordenada após confirmar estado M2. Audits SHA256 +1000 `64faeb5a0254e5116e91264c426e4dbbcc63fcb91412618533ffd53ef85a48e9`, -1000 `4b9715e869f1760d5c9a7fd8231431b5a2d6c15996e35d90e0fdbb7d653ad09a`; ondas SHA256 `a67827b8b9ab470de65774c027b0a463dca6144fcbdbd0307aeaaf316598bef2` e `e6b96396e2791ce8b4ca7dec818936109bf91dbca217c01aeab65311010f1946`. Evidências em `build/phase3/p5_control_constraints_20261205/TT/read/CSb_fall_setup_±1000ps`.
- Próximos: monitorar sessão 50557, auditar SS/FF, avançar bisseção, revisar pilotos M2 e recolher novos recibos. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Checkpoint local, sem commit/push nesta rodada.

### 2026-12-05T23:45:00-04:00 — M1-01: consulta de progresso da bisseção OpenMP v4

- M1 DESKTOP-FQDJ09B, branch `integration/phase3-danilo-ss`, HEAD `32bad92560544a11bdacccd71909a21c5de84bd1`. Runner 1577249 ativo desde 18:23:44, locks campanha/EDA mantidos. Às 23:44, ngspice PID 2000554 executando TT ADDR1 fall hold +500 ps (8 threads observadas, RSS 1641020 KiB); RAM disponível 6,6 GiB, swap usada 1,1 GiB. Nenhuma nova execução lançada na consulta.
- OpenMP v4: 25 auditorias existentes com exit 0 (13 PASS, 12 FAIL), incluindo SS/FF +1000 ps equivalentes byte a byte às ondas originais (821,091 s e 728,025 s). Todos os 18 pontos 0 ps concluídos, 9 PASS setup e 9 FAIL hold. Cinco pontos TT de ±500 ps concluídos (2 PASS, 3 FAIL); 5 brackets de 500 ps e 13 de 1000 ps inferidos dos pontos, nenhum ≤250 ps. Último relatório formal às 22:37, 18 arcos em REFINEMENT_REQUIRED, SHA256 `79d4badce884246b99ac878d52e71012a62af29698a35be76a61b1c0af364601`, `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_v4_1796524665845760189.json`. A fila segue para os pontos restantes de ±500 ps e refinamentos de 250 ps. A contagem posterior ao relatório usa os audits e exits presentes; não substitui sua próxima reauditoria formal.
- M2 remoto reconfirmado `563ceef876ecbf5854b0a0a8f54c533a90bc83bf`, sem novos recibos publicados desde coleta anterior: 6/384 (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes. DNS do host sem resolução; processo vivo não confirmado. Ledger local de coleta atualizado anteriormente às 18:28:11. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Documentação local, sem commit/push.

### 2026-12-06T00:17:26-04:00 — M2: ambiente confirmado e diagnóstico ADDR disponibilizado localmente

- Saída do terminal da M2 fornecida pelo usuário: DESKTOP-P4UHIV5, 4 núcleos/8 threads, RAM disponível 13 GiB, swap 1,5 MiB, disco 856 GiB, container d344e0bb16c9 ativo, nenhum processo EDA identificado na consulta anterior. `phase3_worker2.py check` confirmou 2328 inputs, 384 casos, ngspice 44.2, SKY130A e 319 modelos por corner TT/SS/FF. Estado dos processos corresponde ao momento das capturas fornecidas pelo usuário.
- Cópia local no worktree de coleta do diagnóstico `phase3_p5_write_addr_precharge_v2.py`, SHA256 `a0a9f7858cafd7186a2ad6a128222e3d87aa7e1fa43560d6b925a8a22bcb9c0d`; dependências principais idênticas entre checkouts, sintaxe Python conferida. Sem commit/push e sem execução EDA nesta rodada. Disponibilizar à M2 via publicação explícita do arquivo, preparar e executar diagnóstico separado do piloto selado; investigar CSb depois. Benchmark 4 vs 8 threads após validação da equivalência; não alterar os inputs selados. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## 2026-12-06T00:44:36-04:00 — M1: fila diagnóstica M2 e publicação por job

- M1 DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss HEAD 32bad925. Às 00:43:30, ngspice PID 2072510, SS ADDR1 fall setup -500 ps, openmp8_v4, 8 threads, RSS 1644976 KiB, CPU 297%, lock EDA mantido pelo PID 1577249. Inventário local de 29 auditorias v4 (15 PASS / 14 FAIL), 18/18 em 0 ps, 9 em ±500 ps, 2 em +1000 ps; contagem observada, sem reauditoria integral nesta rodada. Preservada a fila ativa.
- M2 DESKTOP-P4UHIV5: usuário confirmou push e pull do diagnóstico ADDR v2 em 0efc1475, preparação e validação. Última evidência fornecida pelo usuário 00:29:28 Manaus: PID 229799, 1 thread, CPU 99,8%, RSS 1477312 KiB; transiente 2,32248 ns. Estado vivo posterior não confirmado. Remoto worker2 observado na ref local 0efc1475a89eab4f82c5eadf579d9647676e9a4c, 6/384 recibos (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes. Gate oficial bloqueado.
- Implementados no worktree M1 de coleta worker2 os scripts tools/phase3_worker2_queue.py (SHA256 053260c0ff0a8b35fe4f6ebffe7d7b0f9d8bdea5a5ca88db69f0bb00544c029d) e tools/phase3_worker2_diagnostic.py (SHA256 13170df7e0973adb67fe6cf1b750b0f6ed7a14f0ae5353001a329ca40900bfa2). Ordem padrão: addr-existing, csb-setup2000, addr-omp1, addr-omp4, addr-omp8. Reaproveita a tentativa ADDR manual concluída; CSb altera somente a borda do estímulo +1000 para +2000 ps, mantendo o domínio oficial selado. Benchmark com 1/4/8 threads, duração monotônica e comparação da waveform, testemunho e status. Uma EDA pesada por host, locks existentes, sem duplicar tentativas.
- Cada job completo reauditorado gera recibo, chunks de até 32 MiB e ledger em exchange/phase3-4x8-worker2/diagnostics, commit de escopo explícito e push automático. Recuperação de push sem novo ngspice/commit; coleta independente na M1 por comando collect, sem simulação. Diagnósticos separados dos resultados oficiais. O script original de precharge permanece intacto; manifesto SHA256 4a9c942546b4713bcc22e51e7b389c67c2221bd750f3b5ba8281d1c90b9a93aa e 36 hashes de runners selados conferidos.
- Validação local: sintaxe Python; geração e validação das cinco variantes com entradas reais e closure PDK simulada; equivalência dos decks ADDR exceto threads, diferença apenas V_CSb no diagnóstico CSb, rejeição de deck adulterado, domínio selado restaurado; teste sintético de empacotamento/coleta, chunk adulterado, commit de escopo explícito com mudança alheia staged e recuperação de push sem commit duplicado. Sem execução ngspice nova nesta rodada. Código/documentação locais, publicação e instalação na M2 ainda pendentes. Na M2, aguardar término do job manual antes de pull e executar python3 tools/phase3_worker2_queue.py run. Status: python3 tools/phase3_worker2_queue.py status. Reauditar os recibos coletados e decidir próximas correções; preservar os 384 casos e o gate oficial. Sem velocidade comprovada na M2. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


### 2026-12-06T00:51:38-04:00 — M1: consolidação operacional do plano distribuído

- M1 DESKTOP-FQDJ09B, HEAD/remoto `32bad92560544a11bdacccd71909a21c5de84bd1`. Auditoria offline exit 0 às 00h48:10: 29/29 resultados OpenMP v4, hashes e exits conferidos, zero erros, 15 PASS/14 FAIL; 18 pontos 0 ps, 9 ±500 ps, 2 +1000 ps. Nove brackets de 500 ps e nove de 1000 ps inferidos, nenhum ≤250 ps. Relatório formal vigente `refinement_v4_1796524665845760189.json` SHA256 `79d4badce884246b99ac878d52e71012a62af29698a35be76a61b1c0af364601` registra 18 REFINEMENT_REQUIRED. Às 00h50:07 PID 2072510 ativo em SS ADDR1 fall setup −500 ps, 8 threads, CPU 351%, RSS 1645192 KiB, RAM disponível 6,8 GiB e swap usada 1,1 GiB; manter runner e locks existentes.
- M2 worktree de coleta HEAD/remoto `c35b735f4482468e344ed55056d0b649c722064f`, fila diagnóstica publicada. Última prova do host M2 às 00h29:28 fornecida pelo usuário (PID 229799, ADDR manual); instalação da fila e resultado posterior não confirmados. 6/384 oficiais publicados/importados/reauditados (1 PASS DATA, 1 FAIL DATA, 2 ADDR INCONCLUSIVE, 2 CSb FAIL), 378 pendentes; gate bloqueado. Cinco diagnósticos sem recibo remoto. Após término do manual, iniciar `phase3_worker2_queue.py run` na M2; publicação por job e coleta independente na M1 conforme seção 5.1.
- Atualizados cabeçalho, responsabilidades, tabelas, sequência, comandos, dependências e registros do plano canônico e snapshot worker2; preservar histórico, baseline v6, manifesto selado e execução M1. Documentos locais, sem commit/push nesta rodada. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

### 2026-12-06T00:52:30-04:00 — M1: avanço durante atualização do plano

Às 00h52:00, SS ADDR1 fall setup −500 ps concluído com exit 0, FAIL elétrico e hashes preflight/onda/log conferidos; audit SHA256 `7f0eeeaabd7ef316ec836cc8f0acab856a8a45a8d79e6c283e6845d1cd856eae`. Total 30/30 resultados auditados (15 PASS, 15 FAIL), 10 pontos ±500 ps (4 PASS, 6 FAIL), 10 brackets de 500 ps e 8 de 1000 ps inferidos, nenhum ≤250 ps. Novo ngspice PID 2094746 em SS/ADDR1_rise_hold_+500ps/openmp8_v4, observado com 1 thread na inicialização, CPU 97,4%, RSS 1362408 KiB; a contagem de threads no transiente ainda deve ser reconfirmada. Fila v4 mantida.


### 2026-12-06T11:19:21-04:00 — M1-01 encerrada, M1-02 retomada e M2 diagnósticos coletados

- M1 DESKTOP-FQDJ09B, HEAD/remoto 16ebe155. M1-01 sessão 50557 exit 0; 56 auditorias OpenMP v4, 18/18 BRACKETED_PROVISIONAL com largura 250 ps. Relatório `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_v4_1796552097186378013.json`, SHA256 `2687caef53b959a655a7a1ca9c54b49dc6688c6d9ad5b9479d39aba2619f3f86`. TT/FF setup [−500,−250], hold [+250,+500]; SS ADDR1 rise setup [−750,−500], demais setup [−500,−250], holds [+500,+750] ps.
- M1-02: corrigido import `matrix_plan` v3→v4 em `tools/phase3_p5_addr_legacy_refinement_queue.py`, py_compile exit 0, gate 18/18 aceito. Sessão 53565, relatório inicial `legacy_refinement_1796570180730102815.json` SHA256 `054bd25a3c20c53d8ee85b8bfc99810131528519c985106c7bc6e7bb8e503b8a`, seis arcos AWAITING_OBSERVATIONS. Primeiro TT setup −625 ps, runner 2943382/ngspice 2944379, locks EDA e ambas campanhas mantidos, uma thread. Próximo acompanhar e auditar, depois M1-03.
- M2 remoto 36762b87, cinco commits automáticos com 5/5 PASS_DIAGNOSTIC. Coleta detached `../sram4x8-worker2-collect-36762b87` preserva worktree anterior 0b2f5582 divergente. 2328 inputs e 384 casos verificados, cinco auditorias independentes coincidentes, exit 0. Primeiro collect exit 1 por serialização do JSON preflight CSb, conteúdo idêntico/deck idêntico, backup da versão local e adoção do arquivo publicado com hash conferido; nova validação e collect exit 0. ADDR +1000 com precharge witness 8/8; CSb TT read fall setup +2000 PASS_DIAGNOSTIC. Onda dos quatro ADDR idêntica SHA256 `6d5b9bb7266a0640a2535d3d345f208f862e5f3c92d3efb016216efb3226e46b`. Benchmark 1/4/8 threads 2632,663/2539,142/2658,687 s; 4 threads 1,037× e 8 threads 0,990×, witness/status idênticos. Official 6/384 (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes. Próximo preparar par negativo ADDR precharge e revisar âncoras/manifesto CSb; não liberar gate sem evidência. Estado vivo M2 não observado.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Alterações locais sem commit/push; preservar locks fase 6 e demais tamanhos.


### 2026-12-06T12:06:11-04:00 — M2 fila concluída e próxima recuperação preparada

- Terminal M2 fornecido pelo usuário confirma 2328 inputs, 384 casos, 319 modelos/corner, cinco PASS_DIAGNOSTIC com pushes ac4558a0, f0b16502, 45f8e928, dc5a1666, 36762b87, comparação 4 threads 1,037×/8 threads 0,990× e retorno ao prompt. Remoto consultado em 36762b87; execução da fila original encerrada conforme saída, processos atuais não observados diretamente. 6/384 oficiais, 378 pendentes, gate bloqueado.
- Recuperação local: `tools/phase3_worker2_pilot_recovery.py` SHA256 3cbc410d815c7082c79b512bd1ddb595fbc718d86950c7c3efa6ce5e48672eab, `tools/phase3_worker2_pilot_recovery_queue.py` SHA256 7d637fb9f95ae841602b3b0f22ad07acdb56aa3e1a230ff883a4f908c0bcb873. Sessão 81983 exit 0: ambos PREPARED_DIAGNOSTIC, geração determinística, ADDR altera exclusivamente V_WPAY0..7, CSb exclusivamente V_CSb; witness negativo histórico 4/8 rejeitado. Código ainda local no worktree detached, sem publicação ou simulação nova. Próximo publicar os dois runners e executar a fila na M2, coletar e reauditar os recibos.
- M1-02 continua sessão 53565, runner 2943382, ngspice 3005735 SS hold +625 ps, uma thread, três locks mantidos. Três novos audits exit 0 com preflight/onda/log SHA conferidos: TT setup −625 FAIL (da6f282613d2fad0b36392837ceaf6390bfe2a3266df6626ebf7d3c215844347), TT hold +625 PASS (3f5a8b2cbf17fa0127fe9d4634ac87c46bee1f4a60c8d131052a81c22bfa7878), SS setup −625 FAIL (5f32025c98175a1a99179727d3a52182b633b75c08382dbcd7f65b4f45a20662). Preservar fila ativa. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

Referência: docs/phase3_4x8_plano_distribuido.md, seção 5.2.


### 2026-12-06T12:28:14-04:00 — M1: CUDA configurado, qualificação SPICE GPU bloqueada

- M1 DESKTOP-FQDJ09B, integration/phase3-danilo-ss, HEAD 16ebe155. RTX 3060 Laptop 6 GiB, SM 8.6, driver API 12050. Toolkit NVIDIA CUDA 12.5.1 instalado isoladamente em `build/phase3/gpu_experiment_20261206/cuda-12.5.1` (nvcc 12.5.82); arquivos oficiais nvcc/cudart/cccl conferidos por tamanho e SHA256 do manifesto NVIDIA. Acesso WSL via `/dev/dxg` e bibliotecas `/usr/lib/wsl/lib` e `/usr/lib/wsl/drivers` montadas read-only; `--gpus all` falhou por ausência de runtime CDI. Nenhuma alteração do driver, daemon ou container EDA em execução.
- Testes CUDA FP64 no host e container PASS (65.536 elementos, erro 0); `tools/phase3_cuda_smoke.py` SHA256 cd9b0f4aaea28e8fce0761242889179875ed2b8242a26bf2d6e9e9f8b2da6951. Kernel CUDA C++ compilado com `nvcc -arch=sm_86` e executado no container isolado, exit 0, 65.536 elementos, erro 0; `runtime_smoke.json` SHA256 706a10a436af45649de70391d21ddce3d942be05e5547a66a5421f9577709676. Primeira compilação falhou por busca de lib64 (cudadevrt/cudart_static); corrigida com link lib64 para lib e flag -L explícita. Evidências em `build/phase3/gpu_experiment_20261206/`. Reproduzir teste de acesso no host com `LD_LIBRARY_PATH=/usr/lib/wsl/lib python3 tools/phase3_cuda_smoke.py`; compilador em `build/phase3/gpu_experiment_20261206/cuda-12.5.1/bin/nvcc`.
- CUSPICE oficial CUSPICE+5, commit 3ec41982ceaa7aa2a8753db3277552dbb00bc6c1; patch local SM86 SHA256 cd724d630e8a3ec611452080b9b62e0318b6e3a8586778f9833eb719a69d49d5. Builder isolado `sram-cuspice-experiment:cuda12.5`, image SHA256 e6057cbf33eb9d8f088bcf142c5ffb9162adc8dc8833b37c7a87760595023178, autogen/configure concluídos. Build exit 2 em `src/spicelib/analysis/cktload.c:24`, `fatal error: cusparse_v2.h: No such file or directory` (toolkit mínimo não inclui cuSPARSE); log SHA256 42cd1cf6f0d663d3d66e4f4c3dcc999618f758c099679788222529aa619f5015.
- Bloqueio adicional independente da compilação: modelos TT NFET/PFET 1,8 V usados no PEX 4×8 declaram `version=4.5`; o parser CUSPICE mapeia para BSIM4v5, cujo `b4v5set.c` define `has_cuda=0`. A aceleração MOS documentada é BSIM4v7 (https://ngspice.sourceforge.io/cuspice.html). Instalar cuSPARSE por si só não acelera esses MOS. Decisão técnica: não alterar cards do PDK ou forçar versões/modelos; manter CUSPICE como experimento bloqueado e avaliar outro backend/port específico apenas com equivalência elétrica e desempenho comprovados. Sem simulação SRAM em GPU, sem speedup SPICE medido, sem promoção.
- Última observação M1 às 12:27:19, ngspice PID 3025494 ativo 14m43s, CPU 95,1%, RSS 1.646.952 KiB, uma thread. Preservada fila M1-02 sessão 53565. M2 último dado direto do usuário 12:10:34 (addr-negative-precharge ativo), sem nova inspeção nesta rodada. Próxima atividade oficial segue a fila M1/M2; não duplicar EDA. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Alterações locais, sem commit/push.

### 2026-12-06T12:42:16-04:00 — M1: CUSPICE CUDA 12 compilado, RC validado, SKY130 bloqueado

- CUDA 12.5.1: dependências NVIDIA cuSPARSE 12.5.1.3 (SHA256 `2b1c4295f7c5d57b986268086ee3e05b599afcc6fe303ccacf393cda2a7b1aff`) e nvJitLink 12.5.82 (SHA256 `cbe265b0b2db1e99468191d9cab896bf94a532dfb41827f17ed8e91d0ea0b5dd`) verificadas e instaladas no prefixo isolado. Substituição das duas chamadas legadas `cusparseDcsrmv` por `cusparseSpMV` FP64 CSR, algoritmo determinístico CSR_ALG2, com sincronização e limpeza por chamada. Patch SHA256 `10d96bdb7a2a55a2ba0e2fc871b6f503f8471c16f110ac93e081c244d35c1fea` e header separado SHA256 `b4f863eb8572bb4419b15dc5befd65e99a86d949d2047cd68f5cc0764a98b3a3`. Teste direto da API na RTX 3060 Laptop retornou `[52,48.5]`, erro absoluto 0, exit 0. O primeiro runtime exit 127 ocorreu porque `bash -l` zerou LD_LIBRARY_PATH; execução sem login shell resolveu.
- Build completo CUSPICE+5/ngspice 27 `make -j2` e instalação concluídos exit 0. Binário isolado `build/phase3/gpu_experiment_20261206/cuspice-install/bin/ngspice` SHA256 `539bb4f75078f4844e946a1f7a06c08f44cf93bdd4fdae933520e34d2f47baf0`. Teste transiente RC com CUSPICE e GPU habilitada exit 0 (2069 amostras), CPU ngspice 44.2 exit 0 (2020 amostras); diferença máxima após interpolação na grade CPU: entrada 1.42544e-06 V, saída 0.000429868 V, RMS saída 1.96942e-05 V. Diagnóstico pequeno, sem conclusão de speedup SRAM.
- Inversor com PDK SKY130A TT original: ngspice 44.2 exit 0, 2020 amostras; CUSPICE exit 1, 142 erros de avaliação de parâmetros, incluindo `; sign expected`, `Undefined number [CRDLM5]`, `Cannot compute substitute`; repetição com `-n` (sem spiceinit) confirma erro do parser, log SHA256 `7571927e3e0ce6941f405e92d077a19ff94d6e799fed4eeb12868b59a084e897`. `listing expand`/`listing deck` do ngspice 44.2 truncaram cards longos (477 avisos, linhas de 4095 caracteres); não utilizar como deck equivalente. Mesmo resolvendo parser, BSIM4v5 continua CPU (`has_cuda=0`). Preservar PDK, versões/modelos e baseline. Próxima investigação técnica: backend GPU para versão moderna do SPICE ou exportação íntegra e auditada dos modelos, seguida de comparação CPU/GPU e benchmark sob lock exclusivo; nenhuma promoção da campanha.
- Evidências e recibo diagnóstico `build/phase3/gpu_experiment_20261206/cuda12_diagnostic_receipt.json` SHA256 `eaa7887f4c7785ea0621edceffa8d7e9a633a31a0f5383920b76f95f5f3bf597`. Todos os testes GPU pequenos em container isolado, compilação limitada a 2 CPUs/2 GiB; EDA oficial M1 preservada. Última observação M1: `PID     ELAPSED %CPU   RSS NLWP STAT | 3066589       14:12 94.8 1646572  1 R`. M2: última evidência fornecida pelo usuário 12:10:34, recuperação ADDR negativa ativa e CSb +1500 ps pendente, 6/384 oficiais; estado vivo posterior não verificado. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`.


### 2026-12-06T15:54:14-04:00 — M1 — checkpoint para retomada CPU/GPU e worker2

- M1 DESKTOP-FQDJ09B, branch `integration/phase3-danilo-ss`, HEAD `16ebe15587c7203bae37c6047e724b6b64dc13d5`. M1-02 sessão 53565 exit 0, 6/6 BRACKETED_PROVISIONAL (≤250 ps), 42 observações históricas, relatório `build/phase3/p5_addr_matrix_reaudit_20261205/legacy_refinement_1796580130816665642.json` SHA256 `cfe8d5eb9bd0ccb7580966ce484ebe70d8a63d30bb321c8b1b357630890659ac`. TT/0/rise/setup: [-437.5, -250] ps; TT/0/fall/hold: [250, 437.5] ps; SS/0/rise/setup: [-625, -437.5] ps; SS/0/fall/hold: [437.5, 625] ps; FF/0/rise/setup: [-437.5, -250] ps; FF/0/fall/hold: [250, 437.5] ps. Às 15h53 não havia ngspice nem locks EDA/campanha correspondentes em lslocks; RAM disponível 7,9 GiB, swap 1,2/4 GiB. Próxima execução elegível M1-03 tEN nominal SS, após verificar preflights, processos e locks; depois M1-04 PVT, M1-05 carga/slew e demais dependências do plano.
- M2 remoto `dede983d6d1b6e2d1a224f48fb7399a97b43cefc` consultado às 15h51, `addr-negative-precharge` FAIL_DIAGNOSTIC (3751179b, 2633,781 s, recibo `502e86944e0d93c00a95d8136f8c915ae560b34e5c99becde2e72d36865b06c8`), `csb-setup1500` PASS_DIAGNOSTIC (dede983d, 2656,741 s, recibo `64fc94d6fc0b8b446f842ff784f7c6b0b62d5aba7911e168df2941b6a6ae41bf`). Publicação comprovada; coleta independente pendente. Terminal M2 retornou ao prompt, estado vivo desconhecido. Oficiais 6/384 (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 pendentes; gate bloqueado. Próxima ação coleta em detached worktree no SHA novo, revisão dos pilotos, fila versionada elegível M2.
- GPU isolada CUDA 12.5.1 validada em cuSPARSE e transiente RC; recibo `build/phase3/gpu_experiment_20261206/cuda12_diagnostic_receipt.json` SHA256 `eaa7887f4c7785ea0621edceffa8d7e9a633a31a0f5383920b76f95f5f3bf597`. CUSPICE/ngspice 27 não aceita PDK SKY130A original (142 erros, exit 1; BSIM4.5 sem backend CUDA). Próximo investigar backend moderno ou exportação auditável, testar inversor e caso TT congelado, comprovar equivalência elétrica e ganho antes de adoção. CPU permanece referência oficial; sem speedup SRAM comprovado. Detalhes e sequência em `docs/phase3_4x8_plano_distribuido.md`, seções 4, 4.2 e 5.2.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Rodada documental, sem nova simulação, coleta, commit ou push. Preservar baseline, campanhas e locks históricos. Na próxima sessão executar trabalhos elegíveis e atualizar plano e cinco históricos a cada rodada.

## Checkpoint — 2026-12-06T17:20:44-04:00 — M1: OEb SS auditada e distribuição CPU/GPU

- M1-03 OEb SS sessão 84128 exit 0; 16/16 tDIS e tEN, 16/16 host_quiet/drive-before/release/drive-after. Máximos 895,9162115 ps e 2972,0766559 ps. Preflight `c4dedaa3a51e1f54e536c863102db0a9b78d38360b0cd8f6966aa6895f67406a`, audit `9558eb59e13740ff6486062c344ac98b1d6aafdde91f7e192143578b33754bc4`, onda `fb2313d9650dd0c71dfd1b82e840918f340fcf6b90f584f09870ebfa0f2fcfa0`, log `eb5adae47e49d0b2503682823851fb0f76e3215ae47d60a2f6c483063f99ae11`; hashes de seis inputs, attempt, onda e log conferidos; sem abort ou timestep too small. WEb SS continua próxima atividade CPU elegível.
- Diagnóstico startup 4×8 SS 2 ns: sessão 52800 exit 1 por nome incorreto `bench.sp` no runner, antes de executar ngspice. Preservado `run-diagnostic.failed-path.sh` SHA `c83291a26d9bf72a89680ad87d575a233f164b21346c1488aa3e87f27e8a6b62`; corrigidos os três caminhos para `bench.spice`, bash -n PASS, runner SHA `555e1656e39cb5f0692b92f0bbd8f94f25872808dfecb12bd0d35c00fcb02f53`. Sessão 18520 adquiriu flock exclusivo às 17:19:36, executa CPU de referência seguida de GPU sob o mesmo lock. Em 17:20 ngspice PID 3536202 ativo; RAM disponível 7,6 GiB antes do início. Preservar entradas e observar exit, hashes, comparação elétrica e tempos.
- Distribuição solicitada: medir tempo de parede por classe de caso com deck e opções idênticos, incluindo tempo de transferência/solve e auditoria; medir CPU M1, CPU M2 e GPU M1, após equivalência elétrica (mesmas classificações, métricas e ownership dentro dos critérios aprovados). Para cada classe, taxa efetiva = casos equivalentes/tempo total; peso normalizado = taxa / soma das taxas elegíveis. Priorizar lotes pesados na GPU somente quando a medição da classe justificar ganho, respeitando VRAM/RAM, dependências e capacidade compartilhada CPU/GPU. Usar previsão de custo e fila por tempo restante, reavaliada com recibos concluídos; não fixar percentuais sem medição. GPU permanece com peso oficial zero até prova funcional e benchmark sem KLU shadow. Antes de concorrência CPU+GPU M1, medir contenção e aprovar revisão do limite de uma EDA pesada por host. Não alterar propriedade dos 384 casos M2 sem checkpoint de transferência, confirmação de ausência de job ativo e atualização do ledger. M2 remoto dede983d6d1b6e2d1a224f48fb7399a97b43cefc reconfirmado; 6/384 selados, 378 pendentes, estado vivo desconhecido.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T17:28:13-04:00 — comparação CPU/GPU 4×8 SS

- Sessão 18520 concluída exit 93 (GPU). Entradas de ambos modos conferidas contra preflight; CPU oficial exit 0, 186,88 s, 130 amostras/46 vetores, onda `09c7854577439deedea01320f0e31efd003e7d2fe12c8a79b0ef667ab0fb6eb9`, log `06dc457f3394d2c0f7b4b2a7867880ced25df345eb074412fcfc94173030cdab`. GPU interrompida em 224,70 s na primeira solução (14.317 incógnitas/117.217 não nulos, dynamic gmin stepping), índice 18 CPU −6,4474958153996377e−5, GPU −6,4620917438285987e−5, erro abs 1,459592842896e−7, normalizado 14,5024 (limite 1). Log `b7fbf780ac08556024a54d143ba055f0e13ff85913fbdd2293a7d7286b3b10c9`. A CPU também registra singularidade inicial e recupera por sequência normal. GPU sem onda, sem speedup válido. Recibo `comparison-receipt.json` SHA `024f4f4318526b7eda9706c162e1eb0431f2de21c308a41c791db2ef24941195`.
- Hipótese técnica: KLU aplica escala máxima por linha (Common->scale=2) e cuDSS anterior recebe matriz sem equilibração. Candidato isolado `sram_cudss_rowscale.c` SHA `6ee9d42d1a250c0ff14b8ec1541747af6acf5e89beb7f08509d521556e8b0fb6`, plugin SHA `6b29b830908c5777150ed9a4d561448e9316f853f04a524d7edc5b0035da52bc`. Transformação D A x = D b por máximo absoluto de cada linha, mantém incógnitas, PDK, decks, tolerância de comparação e KLU shadow; captura CSC/RHS/solução original em first-matrix.bin para auditoria residual independente. Preflight `3a552c00cc80b7cab09fc17d036cac147dbd4a65e52c009e5a9e02573088e7bb`, sessão 15456 iniciada sob flock exclusivo com limite 600 s, após saída do diagnóstico anterior; auditar resultado e resíduos.
- M1-03 WEb SS permanece preparada e próxima atividade CPU oficial após diagnóstico. GPU peso oficial zero; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T17:33:10-04:00 — diagnóstico cuDSS com matriz SRAM capturada

- Sessão 15456 row-max exit 93, 172,48 s; erro na primeira solução permanece 14,5024 normalizado. Log `24cc2c6e87ba216d7b3aef772e40b98000fa9364affe936b689e2234c27a74f6`, matriz CSC/RHS/solução `a243775205acbb020838a081e3e4072db534a84aefdb4dfb827ac2b83f2a9067`. SuperLU independente reproduz KLU (índice 18 −6,447495815399676e−5), resíduo infinito 2,7756e−17; cuDSS row-max resíduo 3,2110e−9. Equilibração isolada insuficiente.
- Replay da matriz 14.317×14.317/117.217 não nulos (sessões 52516 e 30913 exit 0), seis configurações auditadas contra SuperLU: default erro normalizado 14,5024; eps14/eps16 falhas graves (1,3405e12/1,3429e12); IR10 PASS 2,8103e−5; reordering ALG_1 PASS 1,3676e−8, resíduo 8,6736e−18; ALG_2 PASS 1,8299e−8, resíduo 1,8648e−17. Recibo `b92516e7715525be80f46490933677b53807706e96fc0f18dbc86db99d7997d7`; fonte `809828ef623385531e9d0b8108d5fc7f357e70e04a403891cdc472ce19e58858`; plugin `943146ca34b29a7cb0e4b10f1b6a63273d14a33ee23f4a82eb6b0311a34946fe`. Preferir ALG_1 com epsilon default e 2 passos IR, sem relaxar tolerância; resultado válido para matriz isolada.
- Startup SRAM 4×8 2 ns com ALG_1 iniciado sessão 44397 sob lock exclusivo, preflight `1a01dcb00f095787c9af1ae9bc558a9066103ca7dbf18a201d0e18aec7f4842c`. Manter KLU shadow e critério por solve. Comparar exit, ondas e 46 vetores se completo; sem speedup oficial até validação funcional e benchmark sem shadow. M2 remoto dede983d6d1b6e2d1a224f48fb7399a97b43cefc, 6/384 selados; estado vivo desconhecido. WEb SS CPU próxima atividade. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T17:41:15-04:00 — startup SRAM GPU ALG_1 auditado e WEb SS CPU

- Sessão 44397 exit 0, 844 solves cuDSS FP64 com solução aplicada ao integrador e KLU shadow obrigatório. 130 amostras, 46 vetores (22 tensões/24 correntes), grade temporal idêntica 0–2 ns. Diferença máxima V 1,96e−22 V, I 1,00e−15 A; erro normalizado de ondas máximo 8,3936e−5, limite 1 (reltol 1e−4, abs V 1e−8, abs I 1e−12). Máximo periódico de solve 2,64344e−5 normalizado; todos os solves passaram a verificação em runtime. Seis hashes de entrada, preflight, binário, plugin, fonte e recibo de replay conferidos; sem aborto. Onda GPU `b8b2a4dbef0e7e641a10a895ada9f50ced650bb7ea8d5c13a7c7ee232806bb59`, log `74e1388d3b378d670c0307aae783610a8b6f12e4e57aae248bd9667342e4a4cc`, recibo `db2b8616b6037eec8eeda4694f33e6093795c35d2628d34852b876b1b038f3af` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-alg1-20261206/comparison-receipt.json`. Modelos SKY130A congelados preservados. PASS_STARTUP_DIAGNOSTIC, ainda sem leitura/escrita funcional.
- CPU 186,88 s; GPU com shadow 375,52 s (2,0094× tempo CPU), cuDSS acumulado 169,046 s (0,2003 s/solve incluindo setup). Comparação de tempo diagnóstica, recursos de containers não idênticos e KLU redundante. Avaliar perfil de análise/fatoração/transferência/solve e refatoração cuDSS em candidato isolado; evitar remover detecção de singularidade/gmin KLU sem prova. Próximo teste funcional com deck original completo CSb SS de 166,95 ns e mesmos critérios elétricos; medir modo sem shadow com tolerâncias e fallback antes de peso oficial GPU. Peso atual zero.
- M1-03 WEb SS oficial iniciou sessão 28413, PID ngspice 3565632, runner 3565550 detém flock exclusivo. Preflight `4746b8416756224c8ac5b9eaade49a96bde7a26e4825107f14d998b1809501a4`, attempt `da1de258c7c02b0ce15fea5f4b8eb18a648507e6d014d87bdf792688f736ce27`; sem exit no momento. Auditar 16/16 métricas e ownership após conclusão. M2 remoto dede983d6d1b6e2d1a224f48fb7399a97b43cefc reconfirmado nesta rodada, 6/384 selados, 378 pendentes; estado vivo desconhecido. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint — 2026-12-06T17:45:34-04:00 — perfil cuDSS, refatoração e fila exclusiva

- Replay sessão 64231 exit 0 (dois perfis), 12/12 soluções em cada perfil, mesma matriz capturada 14.317×14.317 / 117.217 não nulos, perturbação sintética por escala de coluna e referência SuperLU independente. Fatoração mediana 132,623 ms, solve+cópia 38,964 ms, total 172,857 ms; refatoração mediana 25,294 ms, solve+cópia 39,451 ms, total 65,988 ms (2,6195× no microbenchmark). Máximo erro normalizado 2,2151e−8 e 2,3403e−8; resíduos 2,0546e−17 e 1,9353e−17. Recibo `cd84622513a1130e7e6ddaa94b60a3188697cbe352b4bd1a093dabc4423b0623` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/factorization-profile-20261206/receipt.json`; fonte e executável pinados. Replay leve (container 1 CPU/1 GiB), simultâneo à WEb SS, sem outra simulação EDA pesada. Não inferir speedup transiente ou comparação CPU/GPU deste microbenchmark.
- Candidato refatoração ALG_1 compilado em plugin `5a540a41f2dd341103c7e15559045cb52fe4a2300e50acab5e24117169e740bd`, preflight `34d42acac7120d7e91c86f66c5f0f45dc22a3a578b91461ca5e2d12c341fc90c`, runner `2977e7aaadee553a5d1bf07545d8efb446fbc3cddc51e0c54305d7596a8210d5`. Sessão 56655 aguardando flock, PID runner 3572262/flock 3572285; não iniciou GPU (sem attempt). Após lock liberado, valida exit, hashes e 16/16 ownership/tDIS/tEN da WEb SS e 319 modelos antes do startup 2 ns com KLU shadow. Se o gate ou diagnóstico falhar, preservar logs e investigar. Depois comparar exit, 46 vetores, grade e tempos com referência CPU/ALG_1 anterior. Caso funcional CSb SS 166,95 ns exato preparado em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-full-alg1-20261206`, preflight `377d8e9ca13e7672731aa2f9a7c03c47bc5f012bc4bb23743b719244e949258e`; sem execução, mesmos seis inputs e referência CPU auditada. Revisar plugin a empregar após startup refatorado.
- M1 WEb SS ainda ativa sessão 28413, PID 3565632, runner 3565550, lock detido, às 17h44:57 progresso 14,7661 ns, CPU 94,7%, RSS 1.644.580 KiB, RAM disponível 6,6 GiB, swap 1,5/4 GiB. Nenhuma EDA duplicada. M2 remoto reconfirmado dede983d6d1b6e2d1a224f48fb7399a97b43cefc; 6/384 selados, 378 pendentes, estado vivo desconhecido. Próxima CPU M1-04 PVT após M1-03 auditada e diagnóstico exclusivo. Peso GPU zero até função e ganho de campanha comprovados; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.

## Checkpoint de retomada — 2026-12-11 09:06 Manaus

Estado operacional atualizado em `docs/phase3_4x8_plano_distribuido.md`: M1 sem processo/lock EDA e supervisor em `NO_ELIGIBLE_JOB_OR_REVIEW_REQUIRED`; não há filas preparadas de hold nem A3. M2 heartbeat 04:03, SSH falhou porque `worker2` não resolve; estado vivo não confirmado. Nenhum job foi iniciado. Próxima ação: recuperar comunicação M2, preparar/auditar matriz hold M1 e, em seguida, A3. A5 3/3 e SNM 18/18 permanecem diagnósticos, sem aceite formal; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff false.
