# SRAM 4×8 — segunda máquina (Fase 3)

**Retomada de sessão:** leia o [plano distribuído](../../docs/phase3_4x8_plano_distribuido.md), o [ledger de progresso](progress.md) e o [histórico de rodadas](rounds.md). A versão canônica do plano está na branch principal. Atualize o histórico quando a fila parar; os recibos e o ledger acompanham cada caso publicado.

A branch `integration/phase3-4x8-worker2` contém 384 casos preparados a partir do PEX v6 selado: escrita ADDR (48), escrita DATA (192) e captura de controle (144). A máquina principal permanece em `integration/phase3-danilo-ss`, com a leitura ADDR, PVT, carga, slew e integração. A segunda máquina precisa do mesmo ambiente Docker e imagem; os modelos PDK não são enviados pelo Git.

## Inicialização na segunda máquina

No checkout original, execute:

```bash
git fetch origin integration/phase3-4x8-worker2
git worktree add -b integration/phase3-4x8-worker2 ../projeto-sram-worker2 origin/integration/phase3-4x8-worker2
cd ../projeto-sram-worker2
python3 tools/phase3_worker2.py check
python3 tools/phase3_worker2.py pilot
```

`check` materializa as entradas em `build/phase3` somente se ausentes, verifica os hashes, cria um container dedicado `sram-xschem-worker2` usando a imagem local selada e verifica o simulador e os 319 modelos por corner. A criação do worktree preserva o checkout original. Caso o worktree já exista, entre nele e execute `git pull --ff-only` antes de retomar (não execute pull durante uma campanha). Use somente uma máquina para executar esta branch. O host deve estar sem outro job Magic/ngspice. O script usa um lock de execução e os runners mantêm seus locks de simulador.

`pilot` executa os seis casos TT de referência (+1000 e -1000 ps, um par por campanha). Cada caso auditado é automaticamente publicado em um commit e push dedicado. Se houver falha operacional ou execução parcial, a fila para e preserva os artefatos; examine a causa antes de retomar. Uma falha elétrica é publicada como tal. Após os pilotos, execute:

```bash
python3 tools/phase3_worker2.py run
```

A fila exige PASS nos três pilotos positivos e ausência de INCONCLUSIVE nos seis pilotos; os resultados negativos continuam sujeitos à avaliação de brackets. O comando retoma sem repetir casos já publicados. Se o push falhar depois do commit, corrija a conectividade e repita o comando. Não apague os dados de execução nem force push.

## Recepção na máquina principal

No worktree local da branch worker2, execute:

```bash
git pull --ff-only origin integration/phase3-4x8-worker2
python3 tools/phase3_worker2.py collect --target /home/danilo_cunha/projetos/ueletronica/projeto-sram
```

O coletor confere entradas, recibos, partes de arquivo, hashes e conteúdo, restaura apenas os artefatos esperados de cada caso e reexecuta a auditoria elétrica no container principal `sram-xschem`. Ele recusa divergências locais. A coleta não executa ngspice. Execute quando houver memória suficiente para as auditorias. A aceitação das medidas permanece provisória e a qualificação elétrica continua `NOT_CHARACTERIZED` até o fechamento formal.

## Acompanhamento

Para consultar as contagens dos recibos locais sem executar EDA nem alterar arquivos: `python3 tools/phase3_worker2.py progress`. Cada publicação de evidência atualiza também `progress.md` no mesmo commit.

## Armazenamento

Os inputs são deduplicados por SHA-256. Cada resultado inclui recibo e auditoria legíveis e arquivo comprimido com waveform, log, código de saída e tentativa, dividido em partes de até 32 MiB. Assim o fluxo não requer Git LFS. O volume histórico pode crescer substancialmente; acompanhar espaço local e limites do remoto. Se o remoto rejeitar um push, os dados permanecem locais para recuperação. Nenhum merge automático na branch principal é necessário.

## Fila de diagnósticos e benchmark (06/12/2026)

O comando abaixo é executado na M2 somente depois de terminar a execução manual ADDR
em andamento e sincronizar o código publicado. A fila diagnóstica é separada dos
384 casos selados. Não substitui os pilotos nem altera o gate oficial.

```bash
python3 tools/phase3_worker2_queue.py run
```

Ordem padrão, com um único ngspice por host:

1. `addr-existing`: reutiliza a execução ADDR com precharge complementar já preparada/rodada.
2. `csb-setup2000`: diagnóstico TT de captura de CSb fall setup com antecedência de 2000 ps;
   altera somente o estímulo CSb em relação ao piloto +1000 ps.
3. `addr-omp1`, `addr-omp4`, `addr-omp8`: benchmark ADDR no mesmo deck, variando apenas
   o número de threads do ngspice. Compara SHA256 da waveform, status, testemunho e tempo
   monotônico. O número de threads não será adotado nos casos selados até validação.

Para executar somente uma parte da fila, use, por exemplo,
`python3 tools/phase3_worker2_queue.py run --jobs addr-existing csb-setup2000`.
Cada resultado completo é reauditorado e publicado automaticamente em commit/push
de escopo explícito em `diagnostics/<job>/`, com recibo, auditoria, hashes do manifesto,
geradores, preflight, deck, onda e log, partes de até 32 MiB e ledger `diagnostics/progress.md`.
A duração da tentativa manual é aproximada pelo mtime do código de saída; as novas
tentativas medem tempo monotônico. A fila preserva tentativas parciais e para se houver
erro operacional, lock ocupado, hash divergente ou falha de Git. Repita o comando
após resolver o erro de commit/push: os recibos e tentativas completas são reaproveitados.
PASS/FAIL/INCONCLUSIVE diagnósticos são publicados, mas não abrem o gate oficial.
O checkout deve conter código versionado e sincronizado; não altere scripts durante a fila.

Status local na M2 (não inicia simulação):

```bash
python3 tools/phase3_worker2_queue.py status
```

Na M1, no worktree de coleta worker2, após sincronizar a branch e quando houver RAM
suficiente para auditoria, use:

```bash
python3 tools/phase3_worker2_queue.py collect --target ~/projetos/ueletronica/projeto-sram
```

A coleta verifica o pacote e reproduz a auditoria no container principal, preservando
arquivos existentes e recusando divergências. Materializa apenas os dois geradores
diagnósticos versionados se estiverem ausentes no checkout principal. A coleta não
executa ngspice. Qualificação permanece `DIAGNOSTIC_ONLY`, `NOT_CHARACTERIZED`,
`signoff_achieved=false`. O gate P5 exige revisão elétrica dos pilotos antes da
expansão dos 378 casos oficiais ainda pendentes.

## Recuperação dos pilotos — rodada 2026-12-06

Após os cinco diagnósticos publicados em 36762b87, a fila de recuperação
executa `addr-negative-precharge` (TT ADDR0 rise setup −1000 ps) e
`csb-setup1500` (TT read CSb fall setup +1500 ps), em série. O primeiro exige
fixture válida e testemunho de oito fontes; o segundo altera apenas V_CSb.
Os resultados têm escopo DIAGNOSTIC_ONLY.

Na M2, depois de atualizar a branch e conferir que a fila anterior encerrou:

```bash
python3 -u tools/phase3_worker2_pilot_recovery_queue.py run
```

Status: `python3 tools/phase3_worker2_pilot_recovery_queue.py status`.
Cada job publica automaticamente em `pilot_recovery_20261206/`.
Na M1, coletar a partir do SHA publicado usando a mesma fila com
`collect --target ~/projetos/ueletronica/projeto-sram`.
O gate oficial permanece bloqueado até a revisão dos pilotos.

## Revisão dos pilotos — rodada 2026-12-06

Os diagnósticos ADDR0 com precharge (positivo PASS, negativo FAIL com fixture
válida) e CSb +1500/+2000 ps PASS já foram publicados e reauditorados.
A nova rodada testa a generalização para ADDR1 rise setup (+1000 e -1000 ps)
e refina o bracket de CSb fall setup de leitura em +1250 ps. Os três decks
foram preparados e validados na M1 com a imagem EDA selada e os modelos reais.
Nos ADDR, somente V_WPAY0..7 mudam; no CSb, somente V_CSb. Os critérios
elétricos, modelos, PEX, manifesto de 384 casos e recibos originais permanecem.
Os testes usam uma thread, mantendo a configuração de referência.

Na M2, após confirmar ausência de job EDA ativo:

```bash
cd ~/projetos/ueletronica/projeto-sram-worker2
git pull --ff-only origin integration/phase3-4x8-worker2
python3 tools/phase3_worker2.py check
python3 -u tools/phase3_worker2_pilot_revision_queue.py run
```

Status em outro terminal: `python3 tools/phase3_worker2_pilot_revision_queue.py status`.
A publicação automática usa `pilot_revision_20261206/` e a coleta M1 usa a
mesma fila com `collect --target ~/projetos/ueletronica/projeto-sram`.
Os resultados são DIAGNOSTIC_ONLY; o gate oficial continua bloqueado até a
revisão versionada da campanha, incluindo a validação do fixture de escrita
para os controles. Nenhum caso oficial é repetido ou promovido por esta fila.

## Supervisor persistente M2

Na máquina física DESKTOP-P4UHIV5, com a fila anterior parada:

```bash
cd ~/projetos/ueletronica/projeto-sram-worker2
git pull --ff-only origin integration/phase3-4x8-worker2
bash tools/phase3_worker2_install_supervisor.sh
```

O timer systemd de usuário verifica a fila a cada minuto, atualiza a branch por fast-forward somente quando o EDA está livre, preserva o gate de pilotos e publica estado local em `build/phase3/supervisor_4x8/status.json`. Um segundo timer publica heartbeat a cada 5 minutos em `integration/phase3-4x8-worker2-status:status.json`, inclusive durante uma simulação, sem mudar HEAD, índice ou branch de evidências. A publicação usa commits fast-forward, sem force push. Novos diagnósticos versionados precisam estar registrados no supervisor. A campanha selada só prossegue quando o gate original passar. A M1 coleta a evidência independentemente. Para acompanhar localmente, use `journalctl --user -fu sram4x8-worker2.service` ou `python3 tools/phase3_worker2_supervisor.py status`. O WSL precisa permanecer ativo; se Linger=no, habilite `loginctl enable-linger "$USER"` conforme permissões locais. Nenhum serviço é iniciado no checkout coletor da M1.

## Revisão dos controles de escrita

O supervisor executa automaticamente `phase3_worker2_write_control_revision_queue.py` para CSb TT setup ±1000 ps com precharge complementar, após os diagnósticos anteriores. O gate oficial permanece bloqueado até a revisão validada da campanha.

## Liberação versionada da família DATA — 2026-12-07

A revisão `data_gate_revision_v1.json` vincula a decisão ao manifesto selado e
às duas âncoras DATA TT reauditoradas pela M1 (+1000 ps PASS e −1000 ps FAIL,
fixture válida e ownership isolado). A família DATA tem 190 casos pendentes
em 192. O supervisor executa um caso por tick, em ordem TT, SS, FF, através
de `phase3_worker2.py run-data`. A execução para se houver recibo inconclusivo,
fixture inválida, ownership não isolado ou divergência de identidade/hash.
Os casos ADDR e controles continuam bloqueados pelo gate original. Os seis
recibos existentes, os 384 casos, os modelos, o PEX e os runners selados são
preservados. Cada caso publicado segue o procedimento de coleta e reauditoria
independente da M1. P5 PROVISIONAL, NOT_CHARACTERIZED, signoff_achieved=false.

## 2026-12-07 — revisão ADDR com precharge complementar

- Gate versionado `addr_fixture_revision_v1/addr_gate_revision_v1.json` (SHA256 `0e244186e8c05a71427250b7038f21c4427ab77d26cdc27daf951fd94093a3d3`). Quatro âncoras ADDR TT reauditoradas independentemente com os oito witnesses, ADDR0/ADDR1 +1000 ps PASS e −1000 ps FAIL. Os inputs de simulação coincidem byte a byte com a revisão; os recibos históricos mantêm a identidade diagnóstica. O manifesto candidato contém 120 casos de escrita, 48 ADDR e 72 controles, mas o gate autoriza somente os 44 ADDR restantes. O manifesto original e seus recibos continuam intactos.
- O supervisor alterna um caso DATA selado e um ADDR revisado por tick, sem concorrência EDA; em inconclusivo pausa a respectiva família. `python3 tools/phase3_worker2_addr_revision_queue.py status` mostra os contadores separados. A fila publica recibos provisórios em `addr_fixture_revision_v1/results/`, com SHA da revisão, gate, runner, tentativa, audit, onda, log e witness; a M1 reaudita a onda independentemente.
- Validação offline: regeneração do manifesto, hashes das quatro âncoras, cinco rejeições de entradas alteradas, duas rejeições de casos históricos já cobertos, preflight do próximo TT/ADDR0_fall_hold_+1000ps na imagem EDA, teste sintético de empacotamento e rejeição de chunk adulterado, pausa em inconclusivo, check do supervisor e coleta de metadados na M1. Teste elétrico da primeira tentativa revisada ainda pendente; controles continuam bloqueados.


## Refinamento A3 FF — 17/12/2026

O supervisor v7 agora encadeia a rodada de refinamento de fronteira após todos os casos da alocação A3 FF anterior passarem. Os casos alteram separadamente tHIGH (7,5/8 ns), tLOW (10/7 ns) e o período com duty balanceado (7,5/7,5 ns). OMP1, um caso por tick; qualquer INCONCLUSIVE ou erro suspende a família para revisão. A fila `tools/phase3_worker2_v7_a3_ff_boundary_refine_queue.py` expõe `check`, `run` e `collect`. A M1 deve reauditar os recibos antes da alocação seguinte. Resultados são DIAGNOSTIC_ONLY e não qualificam Fmax.


## Estado do lote FF de 17/12

O lote `v7_a3_ff_boundary_refine_20261217` terminou nos três casos com PASS: 7,5/8, 10/7 e 7,5/7,5 ns. A M1 coletou e reexecutou independentemente o observador; sete gates verdadeiros por caso. M2 está ociosa. Os resultados são diagnósticos e não qualificam Fmax.


## A3 FF — midpoint high 8,46875 ns — 2026-12-17

Após a reauditoria PASS da alocação anterior, a próxima execução isolada reduz `tHIGH` de 8,5 para 8,46875 ns mantendo `tLOW=8 ns`. O lote tem um caso, OMP1, 319 modelos verificados no container pinado e handoff SHA `c324b209212fba30a3833f5279b9316422fd3f09b7a6c83fdc86a845e96052e6`. O supervisor só despacha após o refinamento anterior estar todo PASS; execução sequencial e somente diagnóstico. A coleta M1 exige reauditoria independente antes de qualquer nova fronteira.


## Rodada A3 v7 FF — 2026-12-17

O caso `FF-high8.46875ns-low8ns` foi publicado e reauditorado PASS no commit `97c023fdda5a3a944473e964db507dbc2c45a38e`. A alocação seguinte contém somente `FF-high7ns-low8ns` (OMP1), fixando tLOW=8 ns. O supervisor encadeia a fila após PASS da anterior. A evidência continua diagnóstica, sem qualificação de Fmax ou signoff. Consulte `progress.md` e `rounds.md` para hashes e status.

## Continuação A3 FF — 2026-12-18

O caso `FF-high7ns-low8ns` foi PASS e reauditorado independentemente pela M1. O ponto isolado seguinte é `FF-high6.5ns-low8ns`, OMP1, com tLOW mantido em 8 ns; o supervisor só o executa após PASS dos antecedentes. Estado e hashes estão em `progress.md` e `rounds.md`. Evidência continua diagnóstica, sem qualificação de Fmax ou signoff.


## Continuação A3 FF — 6,5/8 concluído; ponto 6/8 preparado — 2026-12-18T01:05:33-04:00

`FF-high6.5ns-low8ns` concluiu em M2 com exit 0, 319 modelos e observador PASS (sete gates). A M1 coletou o commit `821ab825bcb694b119a7a5024cd90d2a8517fe4f` e reexecutou o observador independentemente: PASS; recibo M1 `ebab6ab8d1e1fcd5ae6c1fca659f5e1cf3fc04ae2f37d9b74a437039575e2b4a`, observação `637a37000fc9ac19bb925acf5a3c46f9988a3b8c1a92fba16c303af36642db1a`.

A próxima execução isolada é `FF-high6ns-low8ns`, OMP1. Bundle com 278 arquivos, PEX e imagem pinados, 319 modelos verificados. Handoff SHA256 `089603f1062ad97f6a884b00f51878885cf6c730e6bf62b0ebf2538d26ea1ced`; receipt de preflight SHA256 `2b75e3ed593c8bb4cb371e1f49137df0d2f294861aa977e7145deaf717bbd577`. A M2 reportou `V7_A3_FF_WIDTH_COMPLETE`, EDA livre, heartbeat `2026-12-18T01:02:58-04:00`; a nova fila só executa após fast-forward e validação local pelo supervisor. Resultado continua DIAGNOSTIC_ONLY, sem Fmax ou signoff.


## Continuação A3 FF — 2026-12-18, 5/8 ns

O caso anterior `FF-high5.5ns-low8ns` foi publicado como PASS; a M1 coletou o SHA do checkout `c2d5e5c80e3e21858f6b0edaa14bffd9b926d137`. Próximo ponto isolado: `FF-high5ns-low8ns`, mantendo tLOW=8 ns. Preparação e preflight validaram PEX/imagem pinados e 319 modelos; OMP1. O supervisor executa este caso somente após PASS integral de 5,5/8 ns. O handoff segue diagnóstico: não qualifica Fmax nem signoff.


## Continuação A3 FF — 2026-12-18, 4,5/8 ns

O ponto `FF-high5ns-low8ns` terminou PASS em M2 e passou pela reauditoria independente M1 no checkout `5ce5f6d54e4e53a23ae207eec7699dfa4270b121`; recibo M1 `570a7bee6027754852def0d1f4d67b9ad54f1ba694ba34784b8f850120b340c5`, observação `7c3659db01132a5ff4369d85dc417f509f4bdf60f1a646abf67f3fb1283e6112`. Próximo diagnóstico isolado `FF-high4.5ns-low8ns`, OMP1, tLOW fixo em 8 ns. A preparação/preflight validaram PEX/imagem e 319 modelos. O supervisor executa após PASS da sequência anterior. Não qualifica Fmax nem signoff.

### Diagnósticos FF A3 de tHIGH — 18/12/2026

A sequência OMP1, com tLOW=8 ns, avançou até `FF-high4.5ns-low8ns`: M2 PASS e auditoria independente M1 PASS no SHA `0b3458503f9c08c3632088a945d30adea0aee4f2`. O lote seguinte, `FF-high4ns-low8ns`, foi preparado em pacote isolado (319 modelos, PEX e imagem pinados) e encadeado no supervisor após PASS anterior. Handoff SHA256 `ca34e0757c9c25c92de738ad0d50669a718f314c093d2a282b2957b2cc784da9`; ainda requer publicação fast-forward e heartbeat de adoção antes da execução. Pontos diagnósticos não qualificam Fmax nem signoff.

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
