# SRAM SKY130A 4×8 — plano operacional distribuído da Fase 3

**Objetivo ativo:** concluir integralmente a Fase 3 da SRAM 4×8, com duas máquinas físicas trabalhando em paralelo. A expansão 8×8/16×8/32×8 fica preservada para a etapa seguinte; o fechamento 4×8 não encerra automaticamente o Marco 3 geral da proposta.

**Última rodada em Manaus** — 2026-12-14T20:26:10-04:00. A1 27/27; setup nominal SS/FF 8/8; hold DATA0 SS/FF delimitado, M1 SS DATA1 e M2 FF DATA1–7 em andamento. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

## Despacho dos três workers até o aceite — 14/12/2026

Os três workers compartilham **dois hosts**. Cada CPU conduz uma fila elétrica independente. Um ensaio SPICE na RTX 3060 da M1 ocupa o mesmo lock da CPU M1. O paralelismo útil na M1 ocorre quando a GPU analisa dados já selados e há memória e I/O disponíveis. O plano abaixo define o trabalho a preparar e os critérios para admiti-lo. Os timers atuais só executam lotes que os respectivos supervisores reconhecem.

| Worker | Estado observado em Manaus | Próximo lote e condição de saída |
|---|---|---|
| CPU M1, `DESKTOP-FQDJ09B`, HEAD `084c7d70` | Setup SS 8/8; hold DATA0 delimitado, DATA1 +250 PASS, +0 ps ativo às 20:24. | Auditar DATA1, refinar ≤50 ps e avançar serialmente DATA2–7. |
| CPU M2, `DESKTOP-P4UHIV5` | Setup FF 8/8; hold DATA0 delimitado e reauditorado. Heartbeat 20:21:54 confirma lote FF DATA1–7 ativo em `51471a48`. | Coletar âncoras +250/0 ps; admitir refinamentos preparados conforme vereditos e propriedade. |
| GPU RTX 3060 Laptop na M1 | Peso elétrico oficial zero, equivalência inconclusiva. | Pós-processamento FP64 opcional de ondas seladas; usar CPU até validar equivalência e ganho. |

**Hold revisado e delimitado em DATA0 SS/FF.** O observador separa FAIL elétrico de medição inconclusiva. SS largura 31,000054 ps; FF largura 31,999651 ps. Avançar por bit, borda, corner e demais condições; preservar âncoras e controles negativos. Interromper refinamento diante de inconclusão ou não monotonicidade.

### Sequência de execução e transferência de evidências

| Etapa | CPU M1 | CPU M2 | GPU / evidência para avançar |
|---|---|---|---|
| 1. Congelar domínio e identidade (G0/A0) | Danilo e André vinculam GDS, DRC/LVS, PEX, binding, lógica e regressão funcional v7. Equipe registra pinos, bordas, V/T, slews, cargas, modos e critérios da seção 2. | Reconferir heartbeat, SHA, pausa/locks e identidade do pacote ao admitir o próximo FF. | Qualificar pós-processamento sobre ondas existentes. Diagnósticos dos dois CPUs podem avançar antes da decisão formal de domínio. |
| 2. Fechar timing (A1–A4/A6) | Após piloto de hold, gerar inventário por arco e condição. Cobrir hold/setup disjuntos, período, pulsos, turnaround e primeiro acesso conforme contrato. Reaproveitar 27/27 de A1. | Após FF, receber lotes nominados de A2 por pino/borda/corner; em seguida A3 ou A6 preparados. Cada caso tem um único dono no manifesto. | Se o replay passar, produzir conferência derivada de cruzamentos e cobertura por bit. Divergência retorna ao observador CPU. Saída da etapa é a matriz exigida com limites, incertezas e recibos. |
| 3. Fechar potência e SNM (A5/S1/S2, em paralelo à etapa 2 quando houver slot) | Aprovar estabilidade da janela estática, energia por operação e capacitância efetiva por pino. Ícaro/André validam método Hold/Read, população e seeds. | Com método aceito, executar partição disjunta de seeds ou lotes de capacitância. Preservar tentativas inválidas no denominador pertinente e conferir duplicatas na coleta. | Histograma/estatística derivados das amostras seladas se o cálculo for validado contra CPU. Saída é o relatório por modo e população com N≥200 conforme escopo, distribuições, inválidas e hashes. |
| 4. Agregar e validar (B/L) | Leonardo e Danilo reconciliam requisitos e recibos, geram .lib por corner, inspecionam arcos, unidades e condições em OpenSTA. | Executar pontos SPICE independentes de tabela/interpolação. Classificar divergências contra tolerâncias congeladas em G0. | Fechar auditoria derivada. Falta de métrica, identidade divergente ou arco obrigatório ausente devolve o lote ao dono. |
| 5. Reproduzir e aceitar (P10) | Montar pacote, relatório e índice por requisito/dimensão/corner. Submeter timing, potência, SNM/MC e Liberty a revisão e aceite. | Outro integrante restaura o pacote em checkout limpo, reproduz vistas, análises e amostras acordadas, registra SHA, comandos e resultado. | Arquivar versões e hashes dos resultados derivados usados. Encerrar após reprodução e aceite datado da equipe. |

**Ciclo por lote.** Na M1 consultar `python3 tools/phase3_4x8_supervisor.py status`, `lslocks` e o marcador de pausa. Para a M2 consultar `git fetch origin integration/phase3-4x8-worker2-status` e `git show FETCH_HEAD:status.json`; no host, confirmar `systemctl --user status sram4x8-worker2.timer` e `ps -C ngspice -o pid,etime,pcpu,args`. Registrar manifesto e proprietário, validar entradas, controles negativos e destino livre, admitir no supervisor do host, acompanhar tentativa e código de saída, conferir hashes e reproduzir o observador. Em interrupção, arquivar a tentativa e corrigir a causa em revisão nova antes de reabrir o caso. Se o heartbeat envelhecer, manter a reserva da M2 e avançar trabalho disjunto na M1. Atualizar os seis documentos a cada rodada. Para a GPU, novo ensaio pesado exige hipótese de correção, comparação CPU pareada e slot exclusivo livre na M1.

**Evidência conferida em 12/12.** Mantidos os 40 hashes da revisão anterior dos dez casos hold/setup/estática, A1 e SNM da seção 3.2. Nesta consolidação, reconferidos os quatro hashes A3 SS 10/10 e as observações FF +125/+250 vinculadas aos recibos independentes; hold SS bracket, manifesto/admissão A3 e recibos abaixo identificados. Estática estendida mantém deriva 4,954% TT, 6,235% SS e 1,025% FF, sem tolerância formal aprovada.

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

## Rodada 2026-12-11T16:35:11-04:00 — piloto Hold v7 SS 2/2 PASS diagnóstico

- M1 `DESKTOP-FQDJ09B`, `integration/phase3-danilo-ss`, HEAD `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`. Casos `SS-DATA0-fall-hold-+2000ps` e `+250ps` concluídos com ngspice returncode 0, 319 modelos por caso, horizonte 305,5 ns e auditoria `PASS`. Hold efetivo 2000,027613 ps e 250,027419 ps; preflight/recibo/onda conferidos. Observações SHA256 `9b9c867eb18e2b9e4a4247f2b06f038ae779e697608cf844e1e339cd2e464b59` e `10053482abbf0fa87cb2ec5dbfb1bb907e85854ae1e20db87841af4be886807a`. Recibos em `build/phase3/v7_a2_data0_hold_ss_20261211/`.
- Acompanhador executou +250 ps apenas após PASS da âncora +2000 ps; `followup-status.json` registra `FOLLOWUP_EXIT` retorno 0. Às 16:34 Manaus sem ngspice nem lock EDA ocupado. Os dois PASS provam somente esses estímulos diagnósticos; nenhum FAIL válido foi observado, então limite de hold está censurado e tH_DIN público permanece `NOT_CHARACTERIZED`. Próximo: revisar observador e controles negativos, preparar pontos mais próximos da borda com busca limitada e definir resolução/critério; expandir bits/pinos/corners conforme G0.
- M2 último heartbeat 04:03:07, antigo; estado vivo não confirmado. P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Evidência local, sem commit/push.

## Rodada 2026-12-11T15:34:40-04:00 — piloto Hold v7 SS admitido e em execução

- M1 `DESKTOP-FQDJ09B`, branch `integration/phase3-danilo-ss`, HEAD `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`; sem pausa, EDA livre antes da admissão. Novo piloto isolado `tools/phase3_4x8_v7_hold_pilot.py`, observador `tools/phase3_4x8_v7_hold_observer.py` e fila `tools/phase3_4x8_v7_hold_queue.py`. Manifesto `build/phase3/v7_a2_data0_hold_ss_20261211/manifest.json` SHA256 `c941a9157da56152e17e5f9aaa93179d3c58e5e61e695f6db007dc77e214d483`; admissão SHA256 `5b26bdf850769b6c5c091ca9644bf2868b5fa6f25ce342b7baba45cfea954421`. Dois decks (+2000/+250 ps) preparados com PEX v7, fonte SS 50 ps/10 fF e 319 modelos verificados por caso; regressão de referência PASS.
- Caso seguro `SS-DATA0-fall-hold-+2000ps` iniciado serialmente às 15:34 Manaus; runner PID 396413, ngspice PID 396480 e lock `build/phase3/.eco_simulator.lock` observado. A fila preserva tentativa e exige auditoria PASS no ponto seguro antes de +250 ps. Não há resultado elétrico ainda. Este piloto é diagnóstico; não caracteriza sozinho tH_DIN nem demais bits/pinos/corners. Continuar acompanhando até recibo e, se PASS, executar +250 ps sob o mesmo lock exclusivo após confirmar fila livre.
- Acompanhador `build/phase3/v7_a2_data0_hold_ss_20261211/followup.py` iniciado em sessão persistente: aguarda a auditoria do ponto seguro; só executa +250 ps se receber `PASS`, se não houver pausa e se a tentativa ainda não tiver começado. Estado/log em `followup-status.json` e `followup.log`. Uma EDA pesada por host permanece obrigatória.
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

## Revisão de fechamento — 2026-12-11T10:17:59-04:00 (Manaus)

Análise solicitada pelo usuário concluída com inspeção local, refs remotas e auditoria offline. **As seções 1–7 abaixo são a fila vigente v7**; substituem instruções operacionais antigas v6, preservadas em arquivo histórico. A1 27/27 e 7.884 medidas reconfirmadas, SNM piloto 18/18 convergente, estática 3/3 medida com estabilização ainda a demonstrar. M1 ociosa sem job elegível; hold/A3 ainda exigem preparação. M2 FF setup pendente de refinamento e estado vivo não confirmado (falha DNS SSH; último heartbeat 04:03). Faltam domínio/aceite, cobertura A2, A3/A6 conforme escopo, A4/A5 finais, MC v7, agregador B, Liberty/STA e P10. Sem novas simulações, alocação, commit ou push nesta revisão.

## 1. Identidade e responsabilidades — base atualizada em 14/12/2026

O despacho de 14/12 no início do plano atualiza as observações de disponibilidade e as prioridades desta tabela.

Esta revisão substitui as antigas filas M1-01…10/M2-00…05 e seu caminho crítico. As seções operacionais anteriores foram preservadas integralmente no [histórico das filas v6](phase3_4x8_filas_historicas_20261211.md). Comandos v6 e referências a 384 casos nesse histórico não são instruções de execução atuais. Os checkpoints anteriores descrevem o estado na respectiva data.

| Item | M1 | M2 |
|---|---|---|
| Host / checkout | `DESKTOP-FQDJ09B`, `~/projetos/ueletronica/projeto-sram` | `DESKTOP-P4UHIV5`, `~/projetos/ueletronica/projeto-sram-worker2`, conforme heartbeat |
| Branch / SHA | `integration/phase3-danilo-ss`, `084c7d704084721c0aaa9a9a9a9a7582d295f41e` | `integration/phase3-4x8-worker2`, checkout reportado e coleta local `51471a48a73d993682350c515578a74fd5b8ab20` |
| Observação desta revisão | Hold SS DATA1 +0 ps ativo às 20:24; quatro timers operacionais, tick executando | Heartbeat 14/12 20:21:54: `RUNNING_V7_A2_FF_HOLD_BITS`, EDA ocupada |
| Próxima responsabilidade | Refinar hold SS DATA1–7, completar A2 e preparar A3/A4/A5/SNM | Auditar FF DATA1–7 e admitir refinamentos disjuntos |
| Recursos observados | 16 threads; consultar status vivo antes de admitir lote | Consultar heartbeat fresco antes de admitir lote; PID 310471 no heartbeat de 20:21:54 |

Refs e coletas de 11–12/12 permanecem históricas. Coleta local de 14/12 20:21:22 registra M2 `51471a48`; heartbeat 20:21:54 confirma execução. Ref remota de coleta ainda em `96016a97` na consulta desta revisão. Timers M1 tick/status/fetch/collect operacionais; preservar hashes dos scripts efetivos e evitar concorrência EDA.

**Candidata única: `candidate_480_v7`.** GDS `feb1f466b128ccefe9cb36052ae5694029cea550499299645c20f453786e778f`; PEX `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`; 480 × 270 µm, 1845 MOS, 13329 R, 12314 C conforme inventário da candidata. Imagem `isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8`, 319 modelos pinados por caso. Reconciliar GDS/PEX/binding/LEF/Verilog e recibos físicos v7 no gate A0; não usar o fechamento físico v6 como aprovação v7.

V6 encerrada: 6 PASS, 8 FAIL, 2 INCONCLUSIVE preservados; **368 não executados cancelados para agendamento**. O campo legado `PENDING=368` no heartbeat não representa backlog v7. Os bloqueios de pilotos v6 não impedem preparar pilotos v7 independentes e não devem ser liberados para reativar v6.

## 2. Retomada, domínio e regras de evidência

1. Ler `AGENTS.md`, este plano e os cinco documentos da seção 9. Confirmar host, branch, alterações locais, processos, recursos, locks e pausa antes de qualquer execução.
2. Consultar `python3 tools/phase3_4x8_supervisor.py status` e recibos; distinguir execução viva, resultado publicado, importação e reauditoria. Um `PREPARED` numa grade substituída não exige repetir um caso já coberto por outra revisão aceita.
3. Manter uma EDA pesada por host e propriedade explícita por caso. Preparar novo lote em diretório próprio com manifesto, entradas/modelos pinados, observador, limites, recuperação de falhas e coleta independente. Admitir no supervisor somente após preflight e testes relevantes.
4. Retomar apenas trabalhos da seção 4/5 com dependências satisfeitas. Para os próximos lotes vale o despacho de 14/12, incluindo a fila auxiliar da GPU e as condições de admissão por host.
5. Atualizar plano e cinco históricos a cada rodada; preservar recibos originais, arquivos de outros projetos e fases 1/2. Transferência de propriedade requer confirmação do estado do host anterior e registro da nova alocação.

**Gate G0 — contrato de fechamento:** registrar decisão datada da equipe/orientador sobre revisão física, escopo 4×8, domínio e limites. A evidência A1 cobre TT/SS/FF a **1,8 V e 27 °C**, 20 ns/50%, fontes de slew 25/50/100 ps e cargas 5/10/20 fF por bit. Isso não cobre uma faixa de tensão/temperatura. Rampas programadas e slew medido 20–80% não são a mesma grandeza; registrar ambos e usar os índices corretos na Liberty.

Definir antes da expansão: operações/arcos aplicáveis por pino e borda, convenção de sinais setup/hold, slew de entrada e CLK independentes, domínio de carga, resolução de busca, degradação de atraso aceitável, tolerâncias SPICE×Liberty, critério de estabilidade de potência, população SNM e escopo de startup. A resolução piloto de 50 ps não é especificação pública aprovada. É possível preparar infraestrutura e diagnósticos enquanto o aceite está pendente; promoção final exige o registro formal. Não reduzir escopo nem inventar limites para atender calendário.

## 3. Matriz de fechamento v7 — evidência, lacuna e saída

| ID / entrega | Evidência atual | Necessário para encerrar / responsável proposto |
|---|---|---|
| G0 — domínio e aceite | Domínio experimental conhecido; qualificação B pendente | Equipe/orientador aprovam domínio e critérios numéricos; Danilo consolida matriz requisito→evidência→decisão. |
| A0 — identidade física e função | Pacotes v7 restaurados e reauditorias disponíveis; fechamento v6 histórico não transfere | Danilo/André vinculam GDS, DRC zero, LVS único com parâmetros, PEX, binding e vistas à mesma v7; reconciliam regressão completa TT/SS/FF, quatro linhas, leitura/escrita/retenção, ordenação interna, ownership e suplementos. Aceite P3 e reprodução P1 seguem explícitos. |
| A1 — acesso, CLK→DATA, slew | **27/27 condições, 7.884 medidas** no consolidado; reprodução offline desta revisão exit 0, recibo inalterado | Reaproveitar dados. Mapear bits/polaridades e arcos exigidos; separar timing público/interno e `ALREADY_VALID`. Completar somente lacunas do domínio aprovado. 27/27 não significa P5 completo. Danilo/André. |
| A2 — setup/hold | Setup nominal rise SS/FF 8/8 bits ≤50 ps; TT DATA0 32 ps. Hold fall DATA0 SS/FF delimitados (31,000054/31,999651 ps), demais bits em execução/preparação. | M1 hold SS e M2 hold FF DATA1–7; completar TT, bordas, ADDR[1:0], CSb/OEb/WEb, modos, slews e interação setup/hold conforme G0. |
| A3 — período e pulsos | TT/SS/FF high 8,5 ns/low 8 ns PASS diagnóstico. | Buscar fronteiras independentes de período/high/low, corners e domínio; auditar captura, recuperação e leituras consecutivas. Fmax ainda não qualificado. |
| A4 — tri-state e turnaround | 1.296 tDATA_ENABLE + 1.296 tDATA_DISABLE em A1, três controles, dois estados do pad, oito bits, 27 condições | Aprovar impedância/sonda, ausência de oposição, guardas e condições de enable capturado/vivo. Verificar read→write/write→read com palavra nova e anterior distintas. Não confundir tEN com dado novo disponível. Reusar ondas válidas; simular apenas lacunas. André/Danilo. |
| A5 — energia, potência, capacitância | A1: 1.620 medidas energia/potência; estática estendida TT/SS/FF 0,073810/0,066968/0,342318 µW, `MEASURED`, `DIAGNOSTIC_ONLY` | Validar comparabilidade das janelas e estados; demonstrar estabilização da estática, cobrir estados necessários e medir capacitância efetiva de CLK/ADDR/controles/DATA de entrada. Conservar potência bruta/incremental separadas; excluir host/sonda. Danilo. |
| S1 — método SNM | 18/18 casos convergentes em malha 0,5 mV; nominal e dois seeds mismatch por corner/modo; `DIAGNOSTIC_ONLY` | Ícaro/André aprovam Hold/Read, recorte clamped e representatividade na v7; revisar VTCs, estabilidade, algoritmo e tolerância de convergência. Não promover convergência numérica a qualificação da macro. |
| S2 — Monte Carlo | Sem campanha v7 de produção comprovada; 240 Hold + 240 Read históricos usam biblioteca diferente | Preparar população v7 com N≥200 conforme requisito e domínio aprovado, seeds únicos, tentativas/falhas preservadas, estatísticas e distribuições. Não contar os 18 pilotos nem transplantar resultados v6 automaticamente. Ícaro; execução distribuída após alocação. |
| A6 — startup | Procedimento histórico; ensaio GPU de 2 ns não qualifica startup v7 | Verificar rampas/espera/condicionamento v7, controles inativos, ausência de reset/IC artificial e primeiro acesso legal. Delimitar procedimento demonstrado; tSTARTUP mínimo exige busca própria se prometido. André/Danilo. |
| B — agregação de qualificação | `NOT_CHARACTERIZED`, `signoff_achieved=false`; métricas observadas não bastam | Leonardo/Danilo implementam ou completam agregação por identidade, função, controles, ownership, cobertura e medidas. Regressões devem rejeitar fonte alterada, corner trocado, métrica ausente e cobertura incompleta; não basta trocar flag. |
| L — Liberty e STA | Pilotos experimentais, `liberty_eligible=false` | Leonardo gera tabelas aceitas v7; revisão de pinos, unidades, corners, `when`, bidirecional/tri-state, captura em bordas opostas, constraints, potência/capacitância e clock. OpenSTA deve carregar e expor os arcos esperados; comparar com SPICE pontos de tabela e interpolação independente nas tolerâncias prévias. |
| P10 — entrega e reprodução | Inventário histórico de 22 requisitos/140 fontes; pacote final não aprovado | Atualizar inventário para v7; empacotar código efetivo, vistas, dados/recibos, contratos, comandos, ambiente e hashes; restaurar em checkout limpo por outro integrante e reproduzir análises e amostras elétricas acordadas. Revisão cruzada e aceite explícito. Leonardo/equipe. |

### 3.1. Pendências técnicas que mudam a próxima execução

**A2 FF/SS:** setup nominal rise 8/8 por corner, hold DATA0 fall delimitado. Priorizar âncoras e bisseção de hold DATA1–7 nas duas CPUs, com replay independente da M2 na M1. Setups e holds efetivos devem conservar convenções de sinais, readback/retenção, monotonicidade e degradação CLK→DATA. Caso inconclusivo não estabelece fronteira.

**A5 estática, janela inicial de 150–190 ns (extensão de 270–310 ns já medida, ver despacho de 12/12).** A diferença absoluta entre as médias das duas metades, dividida pela média total, é **20,21% TT, 24,14% SS e 6,36% FF**. Esses valores foram recalculados dos recibos, com 12/12 hashes de simulação/preflight/ondas/correntes conferidos. Isso exige avaliação de assentamento antes de chamar a medida de leakage final; não estabelece sozinho FAIL sem tolerância aprovada. Próximo: examinar tendência das ondas existentes, definir repouso/janela/tolerância e, se necessário, preparar retenção mais longa em destino novo, mantendo clock parado, host desconectado e readback de 32 bits. Capacitância geométrica somada do PEX não substitui capacitância efetiva medida por carga/corrente em condições declaradas.

**Domínio e SNM:** TT/SS/FF no mesmo V/T não são uma matriz completa de variação de tensão e temperatura. Se G0 exigir outras condições, orçar e preparar novos pontos; se aceitar domínio nominal, declará-lo claramente na entrega. Igualdade de topologia das bitcells não neutraliza a mudança da biblioteca histórica de 18 arquivos para a closure v7 de 319 arquivos. As 18 convergências do piloto não satisfazem N≥200 de produção nem demonstram yield da macro.

### 3.2. Evidências verificadas nesta revisão

| Evidência | Caminho / SHA256 / limite |
|---|---|
| A1 consolidado | `build/phase3/v7_a1_reuse_20261210/receipt.json`, `e9f62e69287cfad8a20a878e1fa1a0e073864a4cf40944c9c63efe0a70481b94`; reexecução offline do consolidador exit 0, 27 condições e 7.884 medidas, sem ngspice |
| SNM refinado | `build/phase3/v7_snm_fine_20261210/receipt.json`, `375b59fdc1cf96f6cded9bafebbc92461864ec6df2d7324a906237bcc0646ccf`; 18 hashes de resultados conferidos, sem repetir simulações/VTCs |
| Estática TT | `build/phase3/v7_a5_static_power_pilot_20261210/TT/static-audit.json`, `db17b7051f5544e68f543aa95d79fd46ed1aff6a0bd04b9d0179e5eebd870a34` |
| Estática SS | Mesmo diretório, `SS/static-audit.json`, `4c87d0c90a258b10608f7ebf1cd896c7470c34a43402fb0c3d90a86145466cc5` |
| Estática FF | Mesmo diretório, `FF/static-audit.json`, `0ba27178886dd976dff8c5139839347b75448be2235b1ffe0e05a3ec7bfb74ba` |
| Inspeção desta rodada | `build/phase3/closure_plan_review_20261211/status_snapshot.json` e `evidence_checks.json`; snapshot local e integridade, não recibo de nova qualificação |
| A2 hold SS bracket | `build/phase3/v7_a2_data0_hold_ss_bracket_20261212/bracket-receipt.json`, `729515999c67be2e6a82bd3f2684c0dae521f13abc6cb5f0ef2c79302abc57ac`; largura 31,000054 ps, provisório |
| A2 FF +125 PASS | `build/phase3/v7_a2_data0_setup_ff_m2_bracket125_20261212/FF-DATA0-rise-setup-+125ps/FF/m1-independent-receipt.json`, `2eda88f08a2bba137b82d7f33f53f8e092b69bf99aa806352d17438b55234d78` |
| A2 FF +250 FAIL | `build/phase3/v7_a2_data0_setup_ff_m2_bracket250_20261212/FF-DATA0-rise-setup-+250ps/FF/m1-independent-receipt.json`, `6e21894c8fcef79b56775de49bbc7d43cf8e181d539f3b1802195a882b90375f` |
| A3 SS piloto | `build/phase3/v7_a3_clock_pilot_admitted_20261212/manifest.json`, `3c4968f1a6decf2cef9f602811e943862b70920933a3be425670c98204625e7b`; admissão `02d4a4f5820b766680e98e5e369d4f37c51f82ce9de88cacc27633760ebeb572` |
| A3 SS 10/10 PASS | `build/phase3/v7_a3_clock_pilot_admitted_20261212/SS-high10ns-low10ns/SS/a3-observation.json`, `c9287429a145e9c46cc13be42ccd1a1b60fe12d5fe42cf5d1094a16ddd661f55`; simulation `7b2a9d22f81c7604ddfcac0de7cb8cf8fc0c4144b4f49e846fe5c0205280c084`; diagnóstico |

**Evidências adicionais de 14/12.** Recibos independentes FF DATA0 hold em `build/phase3/v7_a2_hold_ff_data0_refine_m2_20261214/FF-DATA0-fall-hold-+93ps/FF/m1-independent-receipt.json` (SHA256 `c8be21dec3336d798799b5f9dc132ff8523a5b8b1375a01cbb54395e135ac2a9`) e +125 ps (SHA256 `3e3cbb44d9f5c93f2b1a76672e3bdb397eaae7d40557829cb157bf6220609069`). SS DATA1 +250 ps observação SHA256 `ffe8945247d0bfaa4123ad3261cce12d8868541c0103a86ba0b8aa35204ff096`, no estado `build/phase3/supervisor_4x8/status.json`. A3 TT/FF `build/phase3/v7_a3_cross_corner_20261213`, SS `build/phase3/v7_a3_clock_combined85low8_admitted_20261213` (três observações PASS/DIAGNOSTIC_ONLY). Refinamentos FF em `build/phase3/v7_a2_hold_ff_bits_refine_m2_20261214/DATA*/manifest.json` (sete manifestos existentes); publicação de alocação adicional ainda pendente.

## 4. Fila M1 — trabalho restante e dependências

| Ordem / ID | Ação concreta | Dependência / saída |
|---|---|---|
| 1 / V7-M1-01 | Hold SS DATA1–7, iniciar pelo resultado de DATA1 +0 ps em execução | Auditar cada tentativa, refinar ≤50 ps quando houver âncoras válidas. Preservar ondas e corrigir fixture quando inconclusiva. |
| 2 / V7-M1-02 | Expandir A2 a pinos/bordas/modos/corners; próxima polaridade rise do hold e inventário por arco | Pilotos válidos e G0 para promoção; lotes disjuntos de FF M2, fronteiras e cobertura explícitas. |
| 3 / V7-M1-03 | Expandir A3 período/tHIGH/tLOW e A6 startup conforme contrato | Piloto 8,5/8 ns TT/SS/FF PASS diagnóstico; preparar buscas e controles adicionais. |
| Paralelo offline / V7-M1-04 | Fechar matriz A0/A1/A4, revisar janelas A5 e aprovar domínio/método SNM | Reusar recibos atuais. Preparar complemento estática/capacitância e S2 antes de alocar execução. Não bloquear documentação/método por falta de acesso M2. |
| Após dados aceitos / V7-M1-05 | Agregador B, tabelas finais, Liberty/STA, comparação SPICE e P10 | Gates da seção 3, pacote íntegro e reprodução independente; aceite explícito. |

OMP8 está qualificado no benchmark v7 M1: equivalência controlada e ganho 1,184× (limiar 1,15). Não repetir benchmark ou grade já auditados. Novos tipos de bancada devem preservar a validação necessária; não transferir automaticamente esse ganho à M2. GPU continua experimento opcional, peso oficial zero, fora do caminho crítico: startup v7 CPU 162,69 s versus GPU 201,09 s, equivalência nativa inconclusiva. Não reservar EDA para aceleração sem justificativa de ganho e equivalência; CPU permanece referência.

## 5. Fila M2 — retomada e nova alocação v7

| Ordem / ID | Ação | Critério de saída |
|---|---|---|
| 1 / V7-M2-00 | Atualizar heartbeat Git recuperado em 12/12 e confirmar host/branch/HEAD, processos, locks, timers, recursos e checkout antes de cada alocação | Heartbeat fresco ou terminal do host; publicação Git antiga não basta. Não editar checkout/pull durante fila ativa. |
| 2 / V7-M2-01 | Hold FF DATA1–7: 14 âncoras alocadas; 70 candidatos de refinamento preparados | Após recibos, conferir replay M1 e admitir somente pontos necessários; refinar ≤50 ps. |
| 3 / V7-M2-02 | Executar lote A2 v7 disjunto ou S2/capacitância já preparados, conforme duração/caminho crítico | Transferência explícita, gerador validado, manifesto por caso e gate do piloto v7 da família. Publicar recibos e coletar/reauditar na M1. |
| 4 / V7-M2-03 | Reproduzir pacote final em ambiente independente | Pacote P10 completo, hashes e comandos portáveis; registrar quais análises/simulações foram reproduzidas e quais somente arquivadas. |

Não retomar `phase3_worker2.py run` nem antigas filas ADDR/DATA/controles v6 por causa do contador 368. Não é necessário corrigir os pilotos v6 para encerrar v7. O mecanismo de publicação/coleta pode ser reutilizado com identidade e gate v7 próprios. M2 permanece parte do plano, mas capacidade futura só pode ser contada após confirmação operacional. Sem acesso M2, a M1 continua preparação e lotes próprios; não duplica FF nem assume disponibilidade remota.

## 6. Validação, implementação e condições de aceite

- **Preparação:** manifestos imutáveis com PEX/GDS/binding/modelos/imagem, scripts efetivos, pin/borda/modo/condições, proprietário e critérios. Rejeitar entrada adulterada, corner incompatível e destino já selado.
- **Bancada/observador:** confirmar que cada parâmetro modifica o estímulo correto, medição no pino público, transição real, palavra nova, leitura das quatro linhas, retenção, isolamento e corrente. Controles negativos devem falhar sem relaxar limiares. Preservar evidência bruta e revisão derivada.
- **Busca:** âncoras PASS/FAIL com fixture válida, monotonicidade ou tratamento explícito de não monotonicidade, limite de busca, resolução e incerteza. Ausência de FAIL é limite censurado, não fronteira medida. Setup/hold público não vem de tabela do FF isolado.
- **Cobertura:** listar arcos aplicáveis e não aplicáveis com justificativa. Separar pino, sentido, modo, corner, V/T, slew de dado/CLK e carga. Estado estável não é atraso zero; `ALREADY_VALID` não preenche tabela de propagação. Não misturar fontes com histórias/janelas de energia incompatíveis.
- **Integração:** testes direcionados ao agregador, geradores e auditores alterados; confirmar retomada idempotente, locks e coleta que rejeita hashes divergentes. PASS de software não equivale a PASS elétrico.
- **Entrega:** vistas v7 coerentes, Liberty gerada de dados aceitos, OpenSTA com arcos efetivamente exercitados, pontos SPICE independentes e tolerância prévia. Reprodutor sem paths absolutos quebrados, manifesto de arquivos ignorados pelo Git e evidência de restauração. Não publicar PDK proprietário/externo junto indiscriminadamente; fixar dependências conforme contrato existente.

## 7. Caminho crítico, capacidade e definição de fim

**Caminho crítico atual:** G0/A0 → A2 (hold SS/FF por bit ativo; completar setup/hold restantes) e A3 (piloto TT/SS/FF 8,5/8 ns PASS) → A4/A6 e A5/S1/S2 → B/tabelas → Liberty/STA/SPICE independente → P10/reprodução/aceite. Propriedade disjunta e gates aplicáveis permanecem exigidos.

Não há percentual único confiável: 27/27 é A1, 18/18 é um piloto SNM, 3/3 é potência estática diagnóstica. Nenhum desses denominadores representa a fase inteira. Não há ETA validada enquanto domínio, número de arcos e alocações v7 não forem fechados.

Para estimar após G0, contar pontos restantes por família, multiplicar pela mediana/p90 medida no host e incluir preparação, auditoria, retries e revisão. Hold FF DATA0 +93/+125 ps consumiu cerca de 31 min por ponto; hold SS e demais famílias devem usar suas próprias medições. GPU contribui zero para capacidade oficial. Não extrapolar piloto para prazo integral.

Marcos existentes: M4 em **14/12/2026**, entrega em **19/12/2026**. Na revisão de 14/12, ambos permanecem **em risco técnico e sem previsão validada**: falta implementação/cobertura e aceite, e os lotes seguintes ainda precisam de admissão. Após inventário v7, registrar estimativa por lote e confrontar com esses marcos; eventual redução de escopo requer decisão formal, sem rotular resultado parcial como concluído.

**Encerramento 4×8:** todos os itens aplicáveis da seção 3 com evidência aceita, nenhuma lacuna obrigatória, vistas da mesma identidade, pacote reproduzido, revisão cruzada e aceite explícito das quatro entregas P5 (timing, potência/energia, SNM/MC e Liberty). Até lá: P5 `PROVISIONAL`, P10 `INCOMPLETE`, `electrical_qualification=NOT_CHARACTERIZED`, `signoff_achieved=false`.

### Após o aceite da 4×8 — fechamento dimensional do Marco 3

As atividades 14–17 da proposta pedem extração, varreduras de acesso, setup/hold e potência TT/SS/FF, Monte Carlo de SNM, relatório e Liberty gerada automaticamente. O critério dimensional da proposta exige resultados de tempo de acesso, potência e SNM com N≥200 pelo menos para **8×8 e 32×8**. A 16×8 integra o conjunto de vistas do compilador no Marco 4. Registrar no G0 qualquer alteração de escopo e sua aprovação. [Proposta oficial, Fase 3 e critérios de sucesso](../../Proposta_Adaptada_Memory_Compiler_OpenSource_09092026.pdf)

| Lote posterior | Trabalho atribuído depois de liberar e conferir os slots | Evidência de saída |
|---|---|---|
| 8×8 coordenada · CPU M1 | Vincular GDS/PEX/DRC/LVS e a regressão já reauditada à identidade escolhida (102/102 ciclos, 24/24 verificações de ownership). Reconciliar arcos ausentes, completar timing, potência e SNM/MC próprios. | Função e barramento TT/SS/FF, tabelas rastreáveis, método SNM aceito e .lib da mesma geometria. [Reauditoria 8×8](phase3_leonardo_reaudit_20261208.md) |
| 32×8 · CPU M2 | Selecionar a revisão física e comparar com o replay TT histórico da linha 31: escrita `0xDC`, leitura `0x37`. Se a revisão corrente reproduzir a falha, localizar a primeira divergência na seleção, BL, sense ou captura, corrigir e repetir DRC/LVS/PEX e regressão. A cobertura elétrica da macro depende da passagem funcional na revisão escolhida. | Prova de correção no caso discriminante, leitura/escrita/ownership TT/SS/FF, caracterização e Liberty com hashes próprios. [Recibo histórico 32×8](../build/phase3/phase3_followup_recovery_20261202/public_32tt_reaudit.json) |
| Ambas · GPU na M1 e revisão cruzada | Aplicar o pós-processamento aprovado às ondas de cada dimensão. Liberada uma CPU, atribuir-lhe validação SPICE independente ou reprodução do pacote da outra. | Matriz por dimensão/corner, testes OpenSTA, comparação SPICE, distribuição e restauração por outro integrante. |

O inventário da 4×8 tem 22 requisitos e 140 fontes. Seu requisito 21 aparece como `OUTSIDE_4X8_SCOPE`. Na entrega geral, abrir duas linhas para esse requisito, 8×8 e 32×8, cada qual com revisão, cobertura, recibos, lacunas e decisão. Registrar separadamente a reprodução (P1), os suplementos de ownership (P2), o aceite de arquitetura (P3), o fechamento físico da v7 (P4), a caracterização (P5), as dimensões (P6/D1) e a entrega (P10). A equipe encerra o Marco 3 ao aceitar o relatório e as bibliotecas reproduzidas no escopo dimensional acordado. Uma entrega parcial ou contingência aprovada deve identificar as dimensões, corners e medições que seguem pendentes. [Inventário 4×8](../build/phase3/phase3_4x8_delivery_inventory_20261205_0131.json) · [Critérios de aceite](phase3_plan_to_20261123.md)

## Histórico de execução e implantação

Os registros abaixo preservam decisões e estados anteriores; a fila atual está nas seções 1–7 acima.

### Checkpoint histórico de retomada — 2026-12-11 09:06 Manaus

- M1 `DESKTOP-FQDJ09B`, branch `integration/phase3-danilo-ss`, HEAD `59657c9f1ca35710e45bb9aa64d598a7d41b5e63`; supervisor consultado às 09:05:45, sem processo EDA ativo, sem lock EDA ocupado, erros ativos zero; último tick `NO_ELIGIBLE_JOB_OR_REVIEW_REQUIRED`. Não há marcador `m1-pause.json`.
- O supervisor agenda A1/A2/SNM/A5 já preparados; não tem fila de hold nem A3 (Fmax/pulsos mínimos) implementada nesta árvore. Não iniciou simulação manual sem manifesto, decks e critérios auditáveis. Próximo trabalho M1: preparar fila isolada de hold com propriedade, corner, pino/borda, offsets, testemunhas de ownership e auditoria antes de executar; depois preparar A3 conforme contrato temporal.
- M2: último heartbeat publicado `2026-12-11T04:03:07-04:00`, checkout reportado `278ba24f207d58bf31d7f48b6a636cde43dd19e1`, estado `V7_A2_FF_COMPLETE`, EDA livre no heartbeat e ponto FF +500 ps `FAIL`. SSH read-only falhou: `Could not resolve hostname worker2`; processo atual e timers M2 não confirmados. Contagem reportada 6 PASS / 8 FAIL / 2 INCONCLUSIVE / 368 PENDING; gate oficial continua bloqueado por pilotos.
- A5 estática 3/3 e SNM refinado 18/18 constam nos recibos locais como `MEASURED`/`DIAGNOSTIC_ONLY`; sem aceite formal. GPU startup v7 segue `INCONCLUSIVE_OR_FAILED_STARTUP_EQUIVALENCE`, peso oficial zero. Nenhuma simulação, alocação, coleta remota, commit ou push nesta rodada.
- Próxima sequência: (1) recuperar comunicação M2 e confirmar host/branch/processos/locks antes de alocar; +250 ps FF não é candidato automático após +500 ps FAIL, atualizar bracket conforme critério documentado; (2) preparar e auditar matriz hold M1; (3) preparar A3; (4) desbloquear gate de pilotos, depois MC, Liberty/STA e P10. Preservar P5 `PROVISIONAL`, P10 `INCOMPLETE`, `NOT_CHARACTERIZED`, `signoff_achieved=false`.

Este é o ponto de entrada operacional para toda nova sessão SRAM. A versão canônica é mantida na branch principal. O histórico detalhado e critérios originais permanecem nos cinco documentos abaixo. A parte da segunda máquina é complementada pelo ledger `exchange/phase3-4x8-worker2/progress.md` na branch worker2, que acompanha os recibos publicados por caso. A cópia deste plano no worktree worker2 é um snapshot operacional atualizado nesta rodada; consultar a versão canônica mais recente e os ledgers antes de retomar. As alterações documentais desta rodada ainda são locais.

**Política vigente desde 09/12/2026:** v7 é a única campanha elétrica ativa da SRAM 4×8. V6 encerrada nas duas máquinas, resultados preservados como histórico. M2 concluiu e publicou o último caso v6, reauditoria M1 confirmada e sete TT v7 ativados em 09/12 às 01h13; 368 casos v6 não executados cancelados para agendamento. M1 mantém SS/FF v7. GPU v6 encerrada; comparador CPU/cuDSS startup v7 preparado, integrado ao supervisor após decisão do benchmark OMP8, peso oficial zero. Sem promoção automática de evidência v6 para v7.

## Pausa operacional M1 — 07/12/2026

**Estado histórico: PAUSED_BY_USER (encerrado em 08/12/2026 por autorização explícita).** A M1 foi liberada para outro projeto. Na pausa, CPU, GPU, fetch e status automáticos ficaram parados. Em 08/12 foram reativados; a M2 mantém seu próprio supervisor. O registro histórico permanece preservado no arquivo da tentativa interrompida. Não iniciar EDA, remover o marcador ou reativar os timers M1 sem autorização explícita do usuário.

Retomada autorizada: verificar host/branch, recursos, locks e recibos; consultar `build/phase3/supervisor_4x8/m1-pause.json` e conferir hashes da tentativa TT/25ps. Como o ngspice em lote não gravou checkpoint de estado elétrico, o caso deverá recomeçar do zero. Preservar os arquivos `attempt.json`, `ngspice.log` e `simulation.json` em um diretório de arquivo único fora do diretório do caso (por exemplo `build/phase3/supervisor_4x8/interrupted_attempts/TT_25ps_20261207T121902`), verificar hashes antes e depois e manter os inputs originais. Não mover recibos completos nem remover os locks. Validar novamente o preflight e os 319 modelos; conferir a fila M2 e o bloqueio do pull antes de reativar. Somente após essa revisão e autorização explícita, arquivar o marcador de pausa e reabilitar com `systemctl --user enable --now sram4x8-fetch.timer sram4x8-status.timer sram4x8-tick.timer`. O primeiro caso M1 elegível continua TT slew 25 ps; as outras cinco condições de slew permanecem pendentes. Não repetir os 21 casos já auditados. A GPU continua diagnóstica, peso oficial zero.

## Automação instalada — histórico de implantação

O estado atual, prioridades e filas v7 estão nas seções 1–7. As instruções e prioridades de implantação abaixo são históricas; não repetir instalação, benchmark concluído ou campanhas v6.

- M1 CPU: `sram4x8-tick.timer` seleciona exclusivamente v7 SS/FF, benchmark OpenMP8 revisado e fallback OMP1 v7. A grade TT está reservada à M2. GPU RTX 3060: diagnósticos v6 encerrados; par CPU/cuDSS startup v7 preparado e agendável após resolução do benchmark OMP8, peso oficial 0. Lock exclusivo `build/phase3/.eco_simulator.lock` mantém uma EDA pesada por host. Intervalo de 60 s após término.
- M1 status: `sram4x8-status.timer` atualiza `build/phase3/supervisor_4x8/status.html`, `status.md` e `status.json` a cada 30 s. HTML recarrega sozinho. `sram4x8-fetch.timer` consulta o ramo de evidências e o ramo independente `integration/phase3-4x8-worker2-status` a cada 300 s. A coleta reaudita somente mudanças nas árvores de evidência, quando o lock EDA está livre. Heartbeat ausente ou antigo não confirma atividade remota. O supervisor atualiza este plano e os cinco documentos de continuidade após auditorias/coletas concluídas.
- M2 CPU: supervisor publicado na branch `integration/phase3-4x8-worker2` (commit `cfd13628`). Na máquina física M2, instalar uma única vez com `cd ~/projetos/ueletronica/projeto-sram-worker2 && git pull --ff-only origin integration/phase3-4x8-worker2 && bash tools/phase3_worker2_install_supervisor.sh`. `sram4x8-worker2.timer` retoma atividades elegíveis a cada 60 s após término; `sram4x8-worker2-monitor.timer` publica heartbeat a cada 300 s, inclusive durante a EDA. Instalação na M2 confirmada pelo terminal do usuário em 06/12/2026 às 22h13:12 (dois timers habilitados, Linger=yes, serviços disparados). Autenticação inicial falhou em 22h13:13 (git push exit 128). M2 configurou GCM 2.8.0 e validou push não interativo; primeiro heartbeat publicado às 22h22:31 no SHA dde1e140e4514fba32ab43ff89303eaf7a6a0348, recebido pela M1 às 22h23:09. Monitoramento operacional. M2 apresentou BLOCKED_OPERATIONAL por FETCH_HEAD não rastreado na raiz. Usuário moveu o arquivo para backup ignorado em build/phase3/supervisor_4x8, confirmou checkout limpo e solicitou início do serviço às 22h26. Novo heartbeat pós-correção publicado às 22h27:36 e recebido pela M1 às 22h28:03; estado BLOCKED_PILOT_GATE, sem bloqueio operacional de checkout/autenticação. M2 ociosa com 8 threads e 15.972.484 KiB de RAM disponível. Gate original bloqueia 378 casos; revisão versionada dos pilotos ainda necessária. Não liberar por diagnóstico.
- Operação: manter WSL e Docker disponíveis nas duas máquinas. M1 com linger habilitado; M2 instalador tenta habilitar linger. Verificar com `systemctl --user list-timers 'sram4x8*' --no-pager`; logs `journalctl --user -u sram4x8-tick.service -n 50 --no-pager` (M1) e `journalctl --user -u sram4x8-worker2.service -n 50 --no-pager` (M2). Não executar filas manualmente enquanto supervisor ativo. Uma EDA pesada por host; status/heartbeat não iniciam EDA.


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

## Checkpoint — 2026-12-06T17:45:34-04:00 — perfil cuDSS, refatoração e fila exclusiva

- Replay sessão 64231 exit 0 (dois perfis), 12/12 soluções em cada perfil, mesma matriz capturada 14.317×14.317 / 117.217 não nulos, perturbação sintética por escala de coluna e referência SuperLU independente. Fatoração mediana 132,623 ms, solve+cópia 38,964 ms, total 172,857 ms; refatoração mediana 25,294 ms, solve+cópia 39,451 ms, total 65,988 ms (2,6195× no microbenchmark). Máximo erro normalizado 2,2151e−8 e 2,3403e−8; resíduos 2,0546e−17 e 1,9353e−17. Recibo `cd84622513a1130e7e6ddaa94b60a3188697cbe352b4bd1a093dabc4423b0623` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/factorization-profile-20261206/receipt.json`; fonte e executável pinados. Replay leve (container 1 CPU/1 GiB), simultâneo à WEb SS, sem outra simulação EDA pesada. Não inferir speedup transiente ou comparação CPU/GPU deste microbenchmark.
- Candidato refatoração ALG_1 compilado em plugin `5a540a41f2dd341103c7e15559045cb52fe4a2300e50acab5e24117169e740bd`, preflight `34d42acac7120d7e91c86f66c5f0f45dc22a3a578b91461ca5e2d12c341fc90c`, runner `2977e7aaadee553a5d1bf07545d8efb446fbc3cddc51e0c54305d7596a8210d5`. Sessão 56655 aguardando flock, PID runner 3572262/flock 3572285; não iniciou GPU (sem attempt). Após lock liberado, valida exit, hashes e 16/16 ownership/tDIS/tEN da WEb SS e 319 modelos antes do startup 2 ns com KLU shadow. Se o gate ou diagnóstico falhar, preservar logs e investigar. Depois comparar exit, 46 vetores, grade e tempos com referência CPU/ALG_1 anterior. Caso funcional CSb SS 166,95 ns exato preparado em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-full-alg1-20261206`, preflight `377d8e9ca13e7672731aa2f9a7c03c47bc5f012bc4bb23743b719244e949258e`; sem execução, mesmos seis inputs e referência CPU auditada. Revisar plugin a empregar após startup refatorado.
- M1 WEb SS ainda ativa sessão 28413, PID 3565632, runner 3565550, lock detido, às 17h44:57 progresso 14,7661 ns, CPU 94,7%, RSS 1.644.580 KiB, RAM disponível 6,6 GiB, swap 1,5/4 GiB. Nenhuma EDA duplicada. M2 remoto reconfirmado dede983d6d1b6e2d1a224f48fb7399a97b43cefc; 6/384 selados, 378 pendentes, estado vivo desconhecido. Próxima CPU M1-04 PVT após M1-03 auditada e diagnóstico exclusivo. Peso GPU zero até função e ganho de campanha comprovados; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 2026-12-06T17:41:15-04:00 — startup SRAM GPU ALG_1 auditado e WEb SS CPU

- Sessão 44397 exit 0, 844 solves cuDSS FP64 com solução aplicada ao integrador e KLU shadow obrigatório. 130 amostras, 46 vetores (22 tensões/24 correntes), grade temporal idêntica 0–2 ns. Diferença máxima V 1,96e−22 V, I 1,00e−15 A; erro normalizado de ondas máximo 8,3936e−5, limite 1 (reltol 1e−4, abs V 1e−8, abs I 1e−12). Máximo periódico de solve 2,64344e−5 normalizado; todos os solves passaram a verificação em runtime. Seis hashes de entrada, preflight, binário, plugin, fonte e recibo de replay conferidos; sem aborto. Onda GPU `b8b2a4dbef0e7e641a10a895ada9f50ced650bb7ea8d5c13a7c7ee232806bb59`, log `74e1388d3b378d670c0307aae783610a8b6f12e4e57aae248bd9667342e4a4cc`, recibo `db2b8616b6037eec8eeda4694f33e6093795c35d2628d34852b876b1b038f3af` em `build/phase3/gpu_experiment_20261206/ngspice44-gpu/sram4x8-ss-startup-alg1-20261206/comparison-receipt.json`. Modelos SKY130A congelados preservados. PASS_STARTUP_DIAGNOSTIC, ainda sem leitura/escrita funcional.
- CPU 186,88 s; GPU com shadow 375,52 s (2,0094× tempo CPU), cuDSS acumulado 169,046 s (0,2003 s/solve incluindo setup). Comparação de tempo diagnóstica, recursos de containers não idênticos e KLU redundante. Avaliar perfil de análise/fatoração/transferência/solve e refatoração cuDSS em candidato isolado; evitar remover detecção de singularidade/gmin KLU sem prova. Próximo teste funcional com deck original completo CSb SS de 166,95 ns e mesmos critérios elétricos; medir modo sem shadow com tolerâncias e fallback antes de peso oficial GPU. Peso atual zero.
- M1-03 WEb SS oficial iniciou sessão 28413, PID ngspice 3565632, runner 3565550 detém flock exclusivo. Preflight `4746b8416756224c8ac5b9eaade49a96bde7a26e4825107f14d998b1809501a4`, attempt `da1de258c7c02b0ce15fea5f4b8eb18a648507e6d014d87bdf792688f736ce27`; sem exit no momento. Auditar 16/16 métricas e ownership após conclusão. M2 remoto dede983d6d1b6e2d1a224f48fb7399a97b43cefc reconfirmado nesta rodada, 6/384 selados, 378 pendentes; estado vivo desconhecido. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 2026-12-06T17:33:10-04:00 — diagnóstico cuDSS com matriz SRAM capturada

- Sessão 15456 row-max exit 93, 172,48 s; erro na primeira solução permanece 14,5024 normalizado. Log `24cc2c6e87ba216d7b3aef772e40b98000fa9364affe936b689e2234c27a74f6`, matriz CSC/RHS/solução `a243775205acbb020838a081e3e4072db534a84aefdb4dfb827ac2b83f2a9067`. SuperLU independente reproduz KLU (índice 18 −6,447495815399676e−5), resíduo infinito 2,7756e−17; cuDSS row-max resíduo 3,2110e−9. Equilibração isolada insuficiente.
- Replay da matriz 14.317×14.317/117.217 não nulos (sessões 52516 e 30913 exit 0), seis configurações auditadas contra SuperLU: default erro normalizado 14,5024; eps14/eps16 falhas graves (1,3405e12/1,3429e12); IR10 PASS 2,8103e−5; reordering ALG_1 PASS 1,3676e−8, resíduo 8,6736e−18; ALG_2 PASS 1,8299e−8, resíduo 1,8648e−17. Recibo `b92516e7715525be80f46490933677b53807706e96fc0f18dbc86db99d7997d7`; fonte `809828ef623385531e9d0b8108d5fc7f357e70e04a403891cdc472ce19e58858`; plugin `943146ca34b29a7cb0e4b10f1b6a63273d14a33ee23f4a82eb6b0311a34946fe`. Preferir ALG_1 com epsilon default e 2 passos IR, sem relaxar tolerância; resultado válido para matriz isolada.
- Startup SRAM 4×8 2 ns com ALG_1 iniciado sessão 44397 sob lock exclusivo, preflight `1a01dcb00f095787c9af1ae9bc558a9066103ca7dbf18a201d0e18aec7f4842c`. Manter KLU shadow e critério por solve. Comparar exit, ondas e 46 vetores se completo; sem speedup oficial até validação funcional e benchmark sem shadow. M2 remoto dede983d6d1b6e2d1a224f48fb7399a97b43cefc, 6/384 selados; estado vivo desconhecido. WEb SS CPU próxima atividade. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 2026-12-06T17:28:13-04:00 — comparação CPU/GPU 4×8 SS

- Sessão 18520 concluída exit 93 (GPU). Entradas de ambos modos conferidas contra preflight; CPU oficial exit 0, 186,88 s, 130 amostras/46 vetores, onda `09c7854577439deedea01320f0e31efd003e7d2fe12c8a79b0ef667ab0fb6eb9`, log `06dc457f3394d2c0f7b4b2a7867880ced25df345eb074412fcfc94173030cdab`. GPU interrompida em 224,70 s na primeira solução (14.317 incógnitas/117.217 não nulos, dynamic gmin stepping), índice 18 CPU −6,4474958153996377e−5, GPU −6,4620917438285987e−5, erro abs 1,459592842896e−7, normalizado 14,5024 (limite 1). Log `b7fbf780ac08556024a54d143ba055f0e13ff85913fbdd2293a7d7286b3b10c9`. A CPU também registra singularidade inicial e recupera por sequência normal. GPU sem onda, sem speedup válido. Recibo `comparison-receipt.json` SHA `024f4f4318526b7eda9706c162e1eb0431f2de21c308a41c791db2ef24941195`.
- Hipótese técnica: KLU aplica escala máxima por linha (Common->scale=2) e cuDSS anterior recebe matriz sem equilibração. Candidato isolado `sram_cudss_rowscale.c` SHA `6ee9d42d1a250c0ff14b8ec1541747af6acf5e89beb7f08509d521556e8b0fb6`, plugin SHA `6b29b830908c5777150ed9a4d561448e9316f853f04a524d7edc5b0035da52bc`. Transformação D A x = D b por máximo absoluto de cada linha, mantém incógnitas, PDK, decks, tolerância de comparação e KLU shadow; captura CSC/RHS/solução original em first-matrix.bin para auditoria residual independente. Preflight `3a552c00cc80b7cab09fc17d036cac147dbd4a65e52c009e5a9e02573088e7bb`, sessão 15456 iniciada sob flock exclusivo com limite 600 s, após saída do diagnóstico anterior; auditar resultado e resíduos.
- M1-03 WEb SS permanece preparada e próxima atividade CPU oficial após diagnóstico. GPU peso oficial zero; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


## Checkpoint — 2026-12-06T17:20:44-04:00 — M1: OEb SS auditada e distribuição CPU/GPU

- M1-03 OEb SS sessão 84128 exit 0; 16/16 tDIS e tEN, 16/16 host_quiet/drive-before/release/drive-after. Máximos 895,9162115 ps e 2972,0766559 ps. Preflight `c4dedaa3a51e1f54e536c863102db0a9b78d38360b0cd8f6966aa6895f67406a`, audit `9558eb59e13740ff6486062c344ac98b1d6aafdde91f7e192143578b33754bc4`, onda `fb2313d9650dd0c71dfd1b82e840918f340fcf6b90f584f09870ebfa0f2fcfa0`, log `eb5adae47e49d0b2503682823851fb0f76e3215ae47d60a2f6c483063f99ae11`; hashes de seis inputs, attempt, onda e log conferidos; sem abort ou timestep too small. WEb SS continua próxima atividade CPU elegível.
- Diagnóstico startup 4×8 SS 2 ns: sessão 52800 exit 1 por nome incorreto `bench.sp` no runner, antes de executar ngspice. Preservado `run-diagnostic.failed-path.sh` SHA `c83291a26d9bf72a89680ad87d575a233f164b21346c1488aa3e87f27e8a6b62`; corrigidos os três caminhos para `bench.spice`, bash -n PASS, runner SHA `555e1656e39cb5f0692b92f0bbd8f94f25872808dfecb12bd0d35c00fcb02f53`. Sessão 18520 adquiriu flock exclusivo às 17:19:36, executa CPU de referência seguida de GPU sob o mesmo lock. Em 17:20 ngspice PID 3536202 ativo; RAM disponível 7,6 GiB antes do início. Preservar entradas e observar exit, hashes, comparação elétrica e tempos.
- Distribuição solicitada: medir tempo de parede por classe de caso com deck e opções idênticos, incluindo tempo de transferência/solve e auditoria; medir CPU M1, CPU M2 e GPU M1, após equivalência elétrica (mesmas classificações, métricas e ownership dentro dos critérios aprovados). Para cada classe, taxa efetiva = casos equivalentes/tempo total; peso normalizado = taxa / soma das taxas elegíveis. Priorizar lotes pesados na GPU somente quando a medição da classe justificar ganho, respeitando VRAM/RAM, dependências e capacidade compartilhada CPU/GPU. Usar previsão de custo e fila por tempo restante, reavaliada com recibos concluídos; não fixar percentuais sem medição. GPU permanece com peso oficial zero até prova funcional e benchmark sem KLU shadow. Antes de concorrência CPU+GPU M1, medir contenção e aprovar revisão do limite de uma EDA pesada por host. Não alterar propriedade dos 384 casos M2 sem checkpoint de transferência, confirmação de ausência de job ativo e atualização do ledger. M2 remoto dede983d6d1b6e2d1a224f48fb7399a97b43cefc reconfirmado; 6/384 selados, 378 pendentes, estado vivo desconhecido.
- P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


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

## 8. Atualização obrigatória a cada rodada

- M1 atualiza cabeçalho, tabelas de estado e histórico de rodadas abaixo; registra também o progresso M2 a partir dos recibos remotos e importações comprovadas. Atualiza os cinco documentos históricos com checkpoint curto e referência a este plano.
- M2 publica automaticamente recibo, ledger e evidência por job diagnóstico e por caso oficial conforme os runners respectivos; quando a sessão terminar ou ficar bloqueada, atualizar `exchange/phase3-4x8-worker2/rounds.md` com estado vivo, resultados, bloqueios e próximo passo, apenas com a fila parada. Preservar o histórico. A M1 consolida o plano canônico na próxima rodada.
- Cada registro inclui data/hora Manaus, host, branch/HEAD e remoto consultado, ID do lote/caso, proprietário, status anterior/novo, contagens por status, PID/lock se ativo, exit/recibo/hash quando concluído, caminho de evidência, pendências/retrabalho e próxima ação. Em caso de falha, registrar erro exato e prova da recuperação. Declarar o que não foi verificado.
- Publicar atualizações pelo Git em commits de documentação/evidência de escopo explícito conforme autorização; nunca versionar locks nem incluir arquivos alheios. Se push não estiver disponível, manter checkpoint local e informar a diferença local/remoto. Antes de sincronizar a worker2, confirmar que a fila está parada para evitar divergência ou interferência.
- Não recomeçar uma etapa marcada concluída sem uma divergência comprovada. Se sessão interrompida, o novo agente lê este plano, os recibos e os documentos, e retoma o primeiro trabalho elegível sem pedir decisões operacionais rotineiras.

### Histórico de rodadas

**2026-12-05T11:34:17-04:00 — M1 — criação do plano distribuído.** Git main 32bad925 (remoto 83d19301), worker remoto 69678e80, 0 recibos. Fila ADDR v3 ativa na última inspeção; cinco auditorias PASS com exit 0 e hashes conferidos. A máquina 2 confirmou anteriormente ambiente e inputs, mas a tentativa anterior parou em Docker top; correção já publicada, execução viva não confirmada. Próximo M1-01 e M2-01. Plano registrado localmente; sincronização Git deve ser confirmada separadamente.

**2026-12-05T11:36:02-04:00 — M1 — atualização e validação.** Main remoto 32bad925 sincronizado pelo usuário; worker remoto 69678e80, zero recibos publicados. Sexto refinamento TT ADDR1 fall hold +1000 ps PASS, exit 0, hashes de preflight/onda/log conferidos, audit SHA256 `b6a8cd1898d8a99063841614130ac4ff5ef6310b086a04f6907e5703ccabab05`. Fila continuou para SS ADDR0 fall setup +1000 ps, PID 1038599 observado, lock mantido. Ledger worker2 gerado de recibos e validado offline para zero casos, PASS/FAIL/INCONCLUSIVE e rejeição de manifesto adulterado. Próximos M1-01 e M2-01; alterações do plano/ledger ainda locais.

**2026-12-05T12:35:30-04:00 — M1 — retomada, coleta e diagnóstico.** Host DESKTOP-FQDJ09B, main HEAD/remoto `32bad92560544a11bdacccd71909a21c5de84bd1`; worker remoto e worktree de coleta `6fdf02569e2835a2870fe62e051b1d3f148ca8af`. M1: 10/18 refinamentos iniciais PASS (6 TT, 4 SS), exit 0 e SHA256 preflight/onda/log verificados. Último SS ADDR1 fall setup +1000 ps audit `e242c97d428de0fef69c6ce1c7f49a790ee11a99844c70dc2252d0279b47f142`. Relatório independente 12h29, `build/phase3/p5_addr_matrix_reaudit_20261205/refinement_20261205_122944_resume_readonly.json` SHA256 `e2ca6cc06c0a0df76edb9c854ee076c00b3a1f20305ec9930ee51edc8d38648f`, 9 brackets [-1000,+1000] ps, próxima bisseção 0 ps, nenhum ≤250 ps. Décimo resultado verificado após o relatório. Runner 904838, ngspice 1119662 SS ADDR1 rise hold +1000 ps; ambos locks mantidos.

M2: coleta exit 0 de 1/384 recibos (2328 inputs e 384 casos verificados); ADDR 1/48 INCONCLUSIVE, DATA 0/192, controles 0/144, 383 sem recibo. Caso `p5_write_addr_pilot_20261205/TT/ADDR0_rise_setup_+1000ps`, exit 0, 4/4 readbacks (55,3C,0F,F0), WL exclusiva, offset medido +1000 ps, sem oposição sustentada observada; ownership.isolated false devido a witness de carga ausente nos bits 1,2,4,7. Audit SHA256 `3e3ff43e3e08a9e8cb75a4c4f1cf0f4b6542516029bab0571266ac1a2511cbb8`, onda `d2142936b2dc0cdda04414b147112e829cffc2801875aac3ddc97f441ddc357c`, preflight `433ea4064a906ca0346b898d5d48c75c62071b0e5dc77254f8b5ddd5d3d046fd`, arquivo `dde42a0f2cd747b79bc72ed2f901f4b3870d8c61e776af8e49c3061fbeac6d42`. Diagnóstico offline `build/phase3/p5_write_addr_pilot_20261205/worker2_ownership_diagnosis_20261205.json` SHA256 `020a705bcedec307af9bc827561648f809e816e960beb251f7387b469c402d9d`: pads preexistentes 0x55 e alvo 0x3C deixam quatro lanes no mesmo rail; correntes transitórias sem excursão de 1,08 V exigida. Proposta de nova prova diagnóstica com precharge 0xC3 em janela isolada 247,85–248,40 ns, verificar gates/quiet suffix e witness de todas as lanes sem alterar limiares, preservar caso e manifesto originais. Não há execução dessa proposta; coordenar nova campanha com M2 após confirmar fila parada. DNS do host M2 não resolveu, sem alias SSH; estado vivo desconhecido, ref remota verificada às 12h35. Prosseguir M1-01 e trabalho offline M1-06/07, coletar novos recibos; sem duplicar EDA. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Atualizações locais ainda sem commit/push.

**2026-12-05T12:40:10-04:00 — M1 — segundo recibo e diagnóstico preparado.** Worker remoto e worktree `f61ef5b5ec2607ae168fd064095db7f7b35f93d2` (fast-forward sem conflito, coleta exit 0). 2/384 publicados/importados/reauditados, 2 INCONCLUSIVE, 0 PASS/FAIL; ADDR 2/48, DATA 0/192, controles 0/144; 382 pendentes. Segundo caso TT ADDR0 rise setup −1000 ps, exit 0, offset medido −1000 ps, 2/4 readbacks (linhas 0/1 falham, 2/3 passam), WL alvo não comprovada, ownership inconclusivo nos mesmos bits 1,2,4,7, gap de 30 amostras, sem oposição sustentada observada. Audit SHA256 `eefc4ade8f58c48114cdbefe9ba86493a615f5ea60dd23786e4076e50eff64e9`; onda `021f4e2b81fb5e7cfe2b26758cab3a1073b904a7fe9f693a62831b62f29ab321`; preflight `43089a11b9984af7f92ea11fe005f55ffd5925aebd34b6f67f5e73922f4f0aba`; recibo `8b74e615c14872bd92bc28c15ff2ace8e1da1b67f5e71d990bac3bb4694af087`. Ainda não é âncora FAIL válida porque fixture_valid=false. Ledger local da coleta atualizado a partir dos recibos.

Implementado `tools/phase3_p5_write_addr_precharge_v2.py` SHA256 `a0a9f7858cafd7186a2ad6a128222e3d87aa7e1fa43560d6b925a8a22bcb9c0d`; novo diretório `build/phase3/p5_write_addr_precharge_v2_20261205/TT/ADDR0_rise_setup_+1000ps`, preflight `334aa36fd171cdc8d1533f112b3b3935dd06dcb86050ed39fbbace646447f1ce`, deck `41841495bc263fb901a5149a1cdfb7ffafe2172f2e40b1bba00358d411c442ec`. Prepare e validate no container exit 0; diff prova alteração apenas de V_WPAY0–7; todos os inputs físicos/PDK/condições originais preservados. Teste offline com onda positiva original rejeitou witness complementar (safe_precharge=true, settled_suffix=null, 4/8 witnesses); auditor original mantido. Nova prova exige gates desabilitados/weak-on/strong-off, suffix quiet/rail ≥50 ps com amostras nativas e 8/8 complementos/witnesses, além do audit original. Estado PREPARED_DIAGNOSTIC; sem ngspice novo, sem alteração do manifesto M2. Às 12h39 M1 runner 904838/ngspice 1119662 continuavam ativos em SS ADDR1 rise hold +1000 ps (4m28s, CPU 99,9%, RSS 1,64 GiB); M2 estado vivo desconhecido. Próximo: coletar pilotos restantes, coordenar diagnóstico positivo com M2 livre, em caso de sucesso preparar par negativo em versão nova; continuar fila M1. Sem publicação dos documentos/scripts desta rodada.


### 2026-12-05T12:46:23-04:00 — M1-06: reconciliação nominal de ownership

- Relatório `build/phase3/p5_b_nominal_ownership_reconciliation_20261205_1247.json` SHA256 `4863dad59c45cbf600b26599b9412b4cddb8db09444641a48d3dcc95f07430f6`, exit 0, `MATCHED_HISTORICAL_P4_EVIDENCE_PENDING_B_REVIEW`. Recalculados hashes das três ondas, recibos exit 0, preflights, binding físico v6, auditor bruto, relatórios P4 e respectivos inputs imutáveis, decisão P2 e sete negativos históricos (7/7 rejeitados). Correspondência exata dos três eventos e 14 lanes: TT c2 bits 4/7, FF c2 bits 1/2/4/7 e FF c10 oito bits. Handoff bruto PASS, gates isolados, host forte on, fraco off, gap e quietude; witnesses históricos estáticos e read→write cobrem as janelas atuais. Preservados TT 17/18, SS 18/18, FF 16/18 brutos; aceite B pendente. Próximo: diagnóstico offline da ordem WL/SCLK e diferencial por arquitetura.
- M1 runner 904838/ngspice 1119662 ativo em SS ADDR1 rise hold +1000 ps (11m12s, CPU 99,7%, RSS 1,64 GiB, log 100,24 ns); ambos locks HELD, RAM disponível 5,1 GiB, swap 2,0/4 GiB. M1 10/18 PASS na rodada. M2 remoto f61ef5b5, 2/384 importados/reauditados INCONCLUSIVE, estado vivo não confirmado. Sem novo EDA ou publicação. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false.


### 2026-12-05T12:49:01-04:00 — M1-06: diagnóstico físico WL/SCLK

- Auditor offline `tools/phase3_p5_nominal_sense_order_diagnostic.py` SHA256 `b83640a5f5d236efc63d109c5a6d93d6f590f635dd04809401aa2a8350e3a33d`; relatório `build/phase3/p5_b_nominal_sense_order_diagnostic_20261205_1249.json` SHA256 `1be9d57c7d41554ca4692f2f4287412512d7d1a78a4a1a186b46bb90bf1a3183`, exit 0, DIAGNOSTIC_ONLY. Revalidados preflights, inputs, recibos exit 0, ondas, correntes e log, auditor bruto, mapeamento e cards de 8 tails/10 samplers/12 resets. 216 lanes (72/corner), bordas interpoladas com brackets nativos a 20/50/80%, diferencial assinado BL/BLB, sense e corrente tail StrongARM. Em bits nativos 0/1/2/4/5 o alias SCLK_SENSE aponta para o gate PFET sampler BL; o gate NFET tail está em `internals.json` (pnode8801/8768/8771/8780/8783). Nos StrongARM 3/6/7 o alias é o próprio gate tail. Os cruzamentos históricos e o delta 50 ps antes foram reproduzidos.
- Tail20 versus WL80: TT 24/72 gaps negativos, mínimo −51,742 ps, diferencial mínimo +18,136 mV; SS 0/72 negativos, mínimo +104,537 ps e +133,477 mV; FF 72/72 negativos, mínimo −107,562 ps, nove lanes com delta BL assinado negativo (8 nativas e 1 StrongARM), mínimo −12,860 mV. Tail50: 0/216 gaps ou deltas negativos, mínimos por TT/SS/FF +213,848/+473,338/+99,304 ps e +375,353/+550,501/+275,643 mV. Corrente tail StrongARM no cruzamento 20% em FF 0,010526–0,014543 µA; a 50%, 62,704–65,218 µA. Corrente tail nativa ausente da gravação. Estas observações não definem início físico de regeneração nem alteram critério B; preservar a lacuna de 24 TT/72 FF e solicitar revisão técnica da ordem/diferencial e domínio. Nenhuma alteração física.
- M1 runner 904838/ngspice 1119662 ativo em SS ADDR1 rise hold +1000 ps (13m50s, CPU 99,7%, RSS 1,64 GiB, log 132,28 ns); locks HELD. M1 10/18 PASS na rodada. M2 remoto f61ef5b5, 2/384 importados/reauditados INCONCLUSIVE, estado vivo não confirmado. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Sem novo EDA/publicação.

## 9. Documentos obrigatórios e referências

Ler integralmente antes de alterações SRAM (na retomada, recuperar os checkpoints mais recentes, inclusive os anexados ao fim):
1. [Plano de fechamento](phase3_plano_fechamento_20261124.md)
2. [Memória de continuidade](memoria_continuidade_sram_20261129.md)
3. [Plano geral da proposta](plano_finalizacao_proposta_20261129.md)
4. [Run state memory-ip](../memory/memory-ip/run_state.md)
5. [Run state physical design](../memory/pd/run_state.md)

Consultar memória persistente Codex do projeto quando disponível, [contrato de caracterização](phase3_characterization_contract.md) e [contrato temporal](../specs/sram_4x8_timing_contract.md). Runbook da worker2: `exchange/phase3-4x8-worker2/README.md` na branch worker2. Usar os documentos históricos para critérios e evidências detalhadas; este plano governa a divisão operacional atual.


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

### 2026-12-05T15:29:38-04:00 — M1-01: benchmark OpenMP concluído e reauditoria

- M1 DESKTOP-FQDJ09B, branch integration/phase3-danilo-ss, HEAD 32bad925. Benchmark TT ADDR0 fall setup +1000 ps finalizado às 14h46:20, exit 0, PASS, 832,050 s (13m52s), RSS pico 1.643.000 KiB. Referência histórica 980,339 s (16m20s), redução observada de 15,13%, fator 1,178; a referência inclui overhead de registro e não há repetição contemporânea de uma thread. Oito threads observadas durante a execução.
- Onda idêntica byte a byte, SHA256 `1cb91ae15acb834a0e418a3121925171968de248cf5915203e60c412b82c1195`, 9.775 linhas, horizonte 161,45 ns, desvio máximo 0 V nos vetores registrados, offset +1000 ps igual à referência. Inputs e hashes de preflight/onda conferidos nas duas tentativas. `build/phase3/p5_addr_openmp_benchmark_20261205/threads8/benchmark.json` SHA256 `ad923271f3005cb660ee65b2f100240b418b6aeca80903b128a15debf6ace490`; audit SHA256 `f7224852787b35cc1ba8e995730b5b09694b0ac0c1fae2b8ba91a86521fa4c27`. Escopo DIAGNOSTIC_ONLY, equivalência demonstrada para este caso.
- Às 15h28 nenhum ngspice/runner M1 ativo, locks livres, RAM disponível 6,4 GiB, swap 2,1/4 GiB. M1-01: 18/18 PASS em +1000 ps, 18 pontos 0 ps preparados, 0 brackets ≤250 ps. Próxima ação: execução multithread versionada e validação de desempenho/TT/SS/FF, preservando evidência anterior; nenhuma nova simulação lançada nesta consulta. M2 não reconsultada nesta rodada. P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Alterações locais.

### 2026-12-05T18:06:01-04:00 — Consulta M1 e coleta dos seis pilotos M2

- M1 DESKTOP-FQDJ09B, HEAD 32bad925, às 18h04 sem ngspice/Magic nem runner ativo, locks livres, RAM disponível 6,3 GiB, swap 2,0/4 GiB. M1-01 mantém 18 PASS e 18 pontos 0 ps preparados; execução multithread versionada ainda pendente. Benchmark anterior 832,050 s, exit 0, PASS diagnóstico.
- M2 remoto confirmado em `563ceef876ecbf5854b0a0a8f54c533a90bc83bf`; coleta fast-forward e reauditoria independente exit 0, 2328 inputs/384 casos verificados, 6/6 pilotos auditados (1 PASS, 3 FAIL, 2 INCONCLUSIVE), 378 âncoras sem recibo. CSb leitura TT fall setup: +1000 ps: FAIL, audit SHA256 `64faeb5a0254e5116e91264c426e4dbbcc63fcb91412618533ffd53ef85a48e9`, fixture_valid=True, mode_valid=False, function_valid=False, ownership_valid=False; -1000 ps: FAIL, audit SHA256 `4b9715e869f1760d5c9a7fd8231431b5a2d6c15996e35d90e0fdbb7d653ad09a`, fixture_valid=True, mode_valid=False, function_valid=False, ownership_valid=False. Revisão necessária antes da expansão. Estado vivo M2 não acessado.
- Próximos: implementação e validação multithread M1-01, revisão dos pilotos M2; P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED, signoff_achieved=false. Nesta consulta nenhuma nova simulação iniciada. Alterações locais.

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
