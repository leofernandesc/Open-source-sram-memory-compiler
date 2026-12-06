# Caracterização elétrica da candidate_480_v7

Checkout de origem `a75224789e92ffee3d1925f0137a41b55a862d1a`. PEX distribuído de 1.845 MOS, 13.329 R e 12.314 C, SHA-256 `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`. A preparação usa as vistas congeladas e o binding publicado. Esta etapa usa apenas Python, Git, Docker e leitura de arquivos.

## Ambiente e capacidade

| Recurso | Inventário |
|---|---|
| Host | Windows 11 Pro, build 26300. Intel i7-9750H, 6 núcleos físicos, 12 lógicos. RAM instalada 31,85 GiB, ~18,4 GiB livres na inspeção. Disco C: ~476 GiB, ~130 GiB livres antes de restaurar os lotes. |
| Docker | Linux x86-64, engine 29.8.2 em WSL2, 12 vCPU e 15,54 GiB de RAM. A única distribuição WSL registrada é `docker-desktop`. |
| Imagem | `isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8`. Python 3.10.12 e NumPy 1.26.4 no contêiner. Python 3.14 no Windows. O preparador novo roda com Python 3.10. Para os scripts legados que usam `hashlib.file_digest`, use Python ≥3.11 com NumPy. |
| EDA, pelo inventário da instalação | ngspice 44.2, Xschem 3.4.6 (`313acc8`), Magic 8.3.684 no contêiner histórico e 8.3.589 na imagem, Netgen 1.5.293, Icarus `25a84`, GTKWave 3.3.104, Yosys 0.44 e OpenROAD `ee97594`. O executável `sta` da imagem fica em `/opt/openroad/ee97594/bin/sta`. Versões foram lidas de registros, pacotes e paths. Git do Windows 2.55.0. A imagem tem gdstk 0.9.62 e matplotlib 3.10.8. |
| SKY130A | Snapshot `0fe599b2afb6708d281543108caf8310912f54af`. Os 319 arquivos declarados pelo recibo foram conferidos byte a byte na imagem pinada. Existem seções `tt_mm`, `ss_mm` e `ff_mm`. A bancada de SNM ainda precisa verificar os efeitos do modelo e da seed sobre a macro. |

Os lotes físico 01 (176 membros), referência 07b (31), auditoria funcional r2 (120), nominal, integrado `02-compacta` e SS condicionado estão em `build/phase3_char_inputs`. Os ZIPs foram conferidos contra seus sidecars e os membros usados contra manifestos e recibos internos. A restauração física fica em diretório isolado. A base versionada passou os 12 hashes de `base/SHA256SUMS`.

- **Dois workers inicialmente**, 1 thread e 3 GiB por worker. Afinidade nas vCPU 0 e 4, em núcleos físicos distintos na topologia Docker. O máximo observado foi 1,80 GiB de RSS por transiente. Colete um caso por vez se a análise coincidir com os dois transientes. O monitor limita cada arquivo a 512 MiB. O piso de espaço livre no volume de saída é 24 GiB.
- O primeiro transiente manual deve ser **TT 25 ps/5 fF**. Confira o recibo antes de preencher os dois slots com condições independentes. Compare tempo por ns simulado, RSS, tamanho de exportação e estabilidade térmica entre um e dois workers. Uma futura terceira vaga dependeria do ganho medido e de preservar espaço para a análise e para o Windows.
- Os transientes históricos de ~886 ns custaram **56,4–62,3 min** cada. A bateria tem 24 casos de 884,5 ns. Mesma ordem de custo implica **22,6–24,9 worker-horas** e **11,3–12,5 h** ideais com dois workers. Reserve **até ~17 h** com I/O e 30% de folga, recalibradas no piloto. O ZIP nominal de três casos tem ~209 MiB. Um teto conservador para 24 casos é 24 GiB de ondas e correntes usando o limite de 512 MiB por arquivo, além de entradas e ZIPs compactos. Reserve ~32 GiB de espaço de trabalho para a bateria completa.
- O orçamento histórico de 17,9–55,3 worker-h para o escopo base usava bancos curtos e amostragem por família. A grade integral de constraints parte de 1.404 subproblemas de 13 pinos × 2 sentidos × 2 constraints × 3 corners × 9 pares de slew, antes de modos, endereços e estados. Estime após o piloto com `grupos de teste × offsets médios × minutos por deck / workers`. Use 10–27 min/deck como referência histórica para 100–370 ns e registre a taxa de reutilização. Para SNM, o custo deve sair do piloto DC, fora da estimativa de transientes.
- As parcelas históricas do escopo base eram 7,5–22,5 worker-h para setup/hold, 2,5–9,6 para período/pulsos, 1–2 para estática e 2,4–10,8 para carga/confirmações. A expansão depende da quantidade de novos brackets e pontos de corner/estado. Para SNM, primeiro cronometre DC nominal e um lote de 10 seeds, em dois modos. Use tempo por seed válido e projete também o espaço das VTC nativas e a proporção de tentativas inválidas.

## Base auditada

O total de 1.170 linhas compreende 963 nominais (321/corner), 115 alternativas e 92 nulos históricos. As 963 incluem 789 observações originais, 63 com história SS condicionada, 24 tEN em janela de sonda estendida e 87 observações de estática e carga. Em cada corner o nominal contém 8 tACCESS, 64 CLK→DATA, 64 slews, 48 habilitações e 48 desabilitações sob sonda, além de potência/energia, estática e 28 bordas de capacitância. Preserve o vínculo de condição, ciclo, bit, polaridade, hash e veredito bruto. Condições alternativas são úteis como brackets e testemunhos, com registros independentes.

O PASS operacional a 50 MHz tem controles com 5 ns de antecedência programada, DATA válido ≥3 ns antes e ≥1 ns depois de CLK↑50 e transferência de propriedade testemunhada. SS c26 conjunto e FF c8 derivado estão fechados no domínio ensaiado. Os limites públicos continuam em aberto. O replay nominal é offline e os bits sem cruzamento e as janelas censuradas mantêm estados explícitos. Estática e carga efetiva do ponto nominal aplicam-se ao estado da fixture. tEN/tDIS existentes são sob 1 kΩ, 50 µA e janela sustentada. A folha isolada já tem 200 amostras válidas por modo em TT mismatch, e dois conjuntos SF auxiliares, com os seus próprios VDD e temperaturas.

O replay das três ondas nominais produziu 88 tREAD_INTERNAL com cruzamento resolvido e 176 janelas de cada uma das duas margens de saída, incluindo limites inferiores. O SS condicionado acrescentou 16 atrasos internos e 32 janelas por margem, em registros próprios. O lote integrado de 370 ns forneceu 216 pares WL50→SCLK50 aprovados, de nove ciclos de leitura por corner. O arquivo integrado tem outra sequência de operações. Use suas linhas nessa condição, com os endereços e estados registrados. As linhas que permaneceram sem cruzamento ou sem sonda mantêm ausência de valor.

## Matriz restante e dependências

Domínio inicial das tabelas **TT/SS/FF, 1,8 V, 27 °C, provisório conforme a especificação**. Grade proposta do ramo: rampas programadas de 25/50/100 ps (slew efetivo 20–80 medido no pino) e 5/10/20 fF por DATA. O envelope de VDD/temperatura definitivo, extremos e eixos industriais dependem da definição do domínio de publicação. Pontos adicionais entram como condições explícitas e não substituem TT/SS/FF. Ao longo das buscas, finalize brackets com resolução inicial de 25–50 ps em setup/hold e 100 ps em pulso/período. Refine apenas se a incerteza puder mudar uma decisão de STA ou funcional.

| Ordem | Família e cobertura | Critério e reaproveitamento |
|---|---|---|
| A0, offline | tREAD_INTERNAL, tWL_TO_SCLK, tOUT_SETUP, tOUT_HOLD. TT/SS/FF × 4 linhas × 8 bits × 2 polaridades/estados × nominal. | Reusar ondas nominais, SS condicionado e integrada conforme a identidade do ensaio. CLK↑50 → RAW em 20/80% até captura, WL selecionada ↑50 → SCLK local ↑50, janelas antes/depois do CLK local. RAW no extremo de entrada do mux sob RC, distinto de FF_D. Marcar limites inferiores quando a janela termina válida. Exportar as sondas que faltam apenas nas condições descobertas. |
| A1, primeira bateria | 24 novos pontos TT/SS/FF × 3 slew CLK × 3 cargas, com três pontos nominais reutilizados. 4 linhas × 8 bits × 2 polaridades. Inclui tACCESS, CLK↓→DATA50, slew de saída, quatro métricas internas, medidas sob sonda de CSb/OEb/WEb em dois níveis, energia bruta/incremental e idle pareado. | A fixture escreve e relê padrões complementares. Gates verificam endereço/modo/WL, captura, estabilidade, leitura da palavra nova, DIN antes de WE20, retenção, readback e isolamento. A energia integra apenas VDD da macro. Os tempos sob sonda nesta bateria complementam a evidência, com método explicitado. |
| A2, setup/hold público | TT/SS/FF × 3 slews CLK × 3 slews do pino. ADDR[1:0] em leitura/escrita, cada pino e sentido, todos os destinos e origens distinguíveis. CSb/OEb/WEb, cada borda sensibilizada contra os modos legal/inativo/inválido. DATA[7:0] em escrita, duas transições, quatro linhas, D anterior oposto, padrões uniforme, alternado e caminhante. Estado ativo dos demais controles declarado. Verificar cargas de leitura aplicáveis. | Começar em 50/50 ps, um pino por perturbação, brackets PASS/FAIL com variável oposta segura. Usar CLK↑50 e cruzamento público medido, preservar valor capturado, linha, DIN, operação suprimida quando devida, retenção/readback. Testar monotonicidade antes de bisseção e checar cantos da janela conjunta. Separar influência direta dos controles em DATA do caminho capturado. |
| A3, Fmax e CLK | TT/SS/FF × 3 slews CLK × 3 cargas × R→R, W→W, R→W, W→R, quatro linhas alternadas, dados contrastantes e guarda pública demonstrada em A2. Medir período, tHIGH e tLOW independentemente. | Encurtar a partir de 20 ns, fixar a meia fase oposta ao buscar largura, validar vários ciclos consecutivos, recuperação/pré-carga, handoff, captura e novo readback. Fmax resulta do período válido com duty/condição declarados. Se a guarda externa limita o teste, registrar essa dependência. |
| A4, tri-state e turnaround | TT/SS/FF × slew do controle 25/50/100 ps × DATA 5/10/20 fF × 8 bits × saída 0/1. Todas as transições sensibilizadas de CSb/OEb/WEb com READ_Q retido, mais CLK/READ_Q quando ele é a última condição. READ→WRITE e WRITE→READ com palavras opostas e coincidentes e cobertura das 4 linhas. | A1 fornece âncoras sob sonda. Bateria dirigida separa tEN, tDIS e transferência de propriedade por condutância/corrente, TE_B, ordem real de gates e ausência de oposição sustentada. Preservar piso, duração e carga integrada, e validar readback. Usar comparação de sinais sustentada, sem decidir por excursão numérica isolada. |
| A5, energia, potência e C | TT/SS/FF × slews/cargas da grade, leitura/escrita dos 4 endereços, padrões sem transição, 00↔FF, 55↔AA e bits caminhantes. Idle de clock pareado por estado. Estática com CLK parado alto/baixo nos estados estáveis alcançáveis e padrões uniformes e complementares. C efetiva das 14 entradas físicas, cada borda, slew do pino, estado relevante. DATA em entrada/alta impedância com carga externa de-embutida. | Reutilizar A1 e as 87 observações existentes. Usar `−VDD·I(VDD_SRC)`, janelas inteiras pareadas e corrente de host separada. Conferir dois platôs adjacentes para estática. Para C, integrar carga incremental assinada após subtrair baseline e dividir por swing. Medir condicionamento/asimetria e separar energia de macro de possíveis arcos `internal_power`. |
| S1, em paralelo após validar a bancada DC | Hold e Read SNM pós-layout, TT/SS/FF × 32 células × dois estados, polarizações de hold e leitura congeladas e padrões complementares/vizinhos. | Reutilizar borboleta DC e solver de `sims/run_bitcell_snm*`. Montar cópia derivada do PEX com corte de feedback identificado por célula e validar polarização elétrica WL/BL/BLB sob a topologia integrada. Calcular maior quadrado de cada lóbulo e publicar o menor. Conferir que intervenção DC não despolariza outras células. A evidência isolada não se repete. |
| S2, após S1 | Monte Carlo pós-layout, ≥200 seeds válidos por corner e modo de referência. Medir todos os 32 elementos por draw e cobrir as duas orientações estáveis declaradas. No mínimo 1.200 amostras macro-modo para 3 corners × 2 modos, com 38.400 observações célula-modo antes de orientações adicionais. | Confirmar seções locais de mismatch, efeito da seed, correlação espacial e modelo de variação global. Registrar seed, tentativas inválidas, convergência, lóbulo, percentis e mínimo espacial por draw. Agrupar apenas se não houver interação entre os cortes. Aumentar tentativas até obter o N válido, preservando inválidos. |
| A6, startup e modos | TT/SS/FF, rampas históricas de 1/5/10 ns e esperas/capturas inativas. Primeira leitura ou primeira escrita legal, quatro linhas, retenção, invalid/idle/disabled e CLK parado/retomado. | Reusar âncoras históricas e expandir as combinações do domínio final. Sem reset fictício ou expectativa de DATA conhecido antes de gravar. Separar procedimento demonstrado de limite garantido. |
| G, depois das medições | Revisão de qualificação B, mapeamento de arcos/condições, tabelas completas, um .lib por corner, conferência de nomes RTL/LEF e OpenSTA. 8×8 e 32×8 são entregas de caracterização próprias exigidas pelo §20 e dependem dos respectivos PEX. | Somente linhas medidas, elegíveis e funcionalmente aprovadas. CSV/JSON em SI, índices reais, `pg_pin`, arcos ativos e teste STA por direção/modo/polaridade. Sem inferir armazenamento, arcos ou yield das demais profundidades a partir da 4×8. |

Cada bracket deve guardar o último PASS, o FAIL adjacente, condições seguras, intervalos de amostragem, critérios de degradação acordados e o motivo de censura. Agrupe offsets e padrões que possam compartilhar inicialização com restabelecimento verificável de estado. Use chave de caso com PEX, modelos, imagem, hashes de estímulo e observador, solver, condições e histórico. A agenda preserva arquivos originais, tenta análise offline antes de qualquer repetição e usa diretório independente para uma tentativa interrompida. A2–A6 e S1/S2 estão especificados para preparação posterior. A bateria presente implementa A0 nominal e A1.

## Execução manual da primeira bateria

O [wrapper PowerShell](../tools/phase3/compact_sweep.ps1) monta este worktree em `/work` e usa o [monitor já existente](../tools/strongarm_nominal/monitor.py). O [manifesto da bateria](../build/phase3/compact_sweep_004/manifest.json) enumera os casos e sela entradas e código. Comandos no PowerShell, na raiz do worktree:

```powershell
$runner = 'tools/phase3/compact_sweep.ps1'
powershell -NoProfile -ExecutionPolicy RemoteSigned -File $runner Check -Case TT-25ps-5ff
# O comando abaixo inicia SPICE manualmente e coleta o resultado ao terminar.
powershell -NoProfile -ExecutionPolicy RemoteSigned -File $runner Run -Case TT-25ps-5ff
# Em outro terminal.
powershell -NoProfile -ExecutionPolicy RemoteSigned -File $runner Status -Case TT-25ps-5ff
# Se o terminal do supervisor se fechar, recolha o mesmo contêiner.
powershell -NoProfile -ExecutionPolicy RemoteSigned -File $runner Collect -Case TT-25ps-5ff
```

Use dois terminais para dois casos distintos após revisar o piloto. O contêiner fica ativo se o terminal fechar. O ZIP por caso e `audit.zip.sha256` são gerados na coleta, que é idempotente. As ondas e correntes brutas ficam no diretório do caso com hashes no recibo. Se a simulação abortar, preserve sua pasta. Se a exportação foi completada, use `Collect`. Para uma tentativa nova, prepare outro diretório e rode somente o caso interrompido.

Após revisar o piloto, este comando manual percorre a bateria em pares. Uma retomada coleta contêineres existentes e começa somente os casos sem contêiner ou recibo.

```powershell
$batch = 'build/phase3/compact_sweep_004'
$cases = (Get-Content "$batch/manifest.json" -Raw | ConvertFrom-Json).cases.PSObject.Properties.Name
for ($i = 0; $i -lt $cases.Count; $i += 2) {
    $pair = @($cases | Select-Object -Skip $i -First 2)
    foreach ($case in $pair) {
        if (Test-Path "$batch/$case/audit.zip.sha256") { continue }
        $worker = ('compact-sweep-004-' + $case).ToLowerInvariant()
        $existing = @(docker ps -a --filter "name=^/$worker$" --format '{{.Names}}')
        if ($LASTEXITCODE -ne 0) { throw 'Falha ao consultar Docker.' }
        if (-not $existing.Count) {
            powershell -NoProfile -ExecutionPolicy RemoteSigned -File $runner Start -Case $case
            if ($LASTEXITCODE -ne 0) { throw "Falha ao iniciar $case." }
        }
    }
    foreach ($case in $pair) {
        powershell -NoProfile -ExecutionPolicy RemoteSigned -File $runner Collect -Case $case
        if ($LASTEXITCODE -ne 0) { throw "Coleta interrompida em $case." }
    }
}
```

```powershell
$src = 'build/phase3_char_inputs'
$image = 'isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8'
docker run --rm --pull never --network none --mount "type=bind,src=$pwd,dst=/work" -w /work --entrypoint python3 $image -B tools/phase3/compact_sweep.py prepare build/phase3/compact_sweep_005 --archive "$src/archives/phase3_candidate_480_v7_nominal_acesso_io_potencia.zip" --pex "$src/physical/build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/extracted_rc.spice"
powershell -NoProfile -ExecutionPolicy RemoteSigned -File $runner Run -Batch build/phase3/compact_sweep_005 -Case TT-25ps-5ff
```

Em um host Linux ou WSL com CLI Docker e o checkout montável, o mesmo worker pode ser supervisionado em background. Use uma CPU distinta no segundo caso e mantenha o limite de dois.

```bash
batch=build/phase3/compact_sweep_004
case_id=TT-25ps-5ff
run="$batch/$case_id/TT"
worker=compact-sweep-004-tt-25ps-5ff
image=isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8
offline() {
  docker run --rm --pull never --network none --mount "type=bind,src=$PWD,dst=/work" \
    -w /work --entrypoint python3 "$image" -B tools/phase3/compact_sweep.py "$@" "$batch" --case "$case_id"
}
offline check
# O comando abaixo inicia SPICE manualmente.
docker run -d --pull never --init --network none --cpus 1 --cpuset-cpus 0 \
  --memory 3g --memory-swap 3584m --name "$worker" --label sram.campaign=compact-sweep \
  --mount "type=bind,src=$PWD,dst=/work" -w /work --entrypoint python3 "$image" \
  -B tools/strongarm_nominal/monitor.py "$run"
nohup bash -c '
  docker wait "$1" &&
  docker run --rm --pull never --network none --mount "type=bind,src=$PWD,dst=/work" \
    -w /work --entrypoint python3 "$2" -B tools/phase3/compact_sweep.py analyze "$3" --case "$4"
' monitor "$worker" "$image" "$batch" "$case_id" >> "$run/collect.log" 2>&1 < /dev/null &
watch -n 10 "tail -n 1 '$run/progress.jsonl'; docker stats --no-stream '$worker'"
```

## Verificação offline

- Vinte e quatro planos conferidos quanto a PEX, hashes, horizonte de 884,5 ns, cargas e vetores em ordem idêntica no save/export. Preflight de modelos concluído em TT, SS e FF.
- Cinco testes do novo fluxo verificaram a grade, os estímulos, a substituição de PWL, os cruzamentos e limites censurados e a coleta empacotada de uma tentativa simulada por mock. O mock do launcher verificou a escolha de CPU distinta e a recusa da terceira vaga. O bloqueio exclusivo foi verificado na montagem Windows/Docker com Python.
- Na regressão legada da Fase 3, 122 dos 123 testes passaram na primeira execução com a referência da Fase 2 apontada para o hash do contrato. O teste restante passou em nova execução com um executável fictício no PATH para exercitar a versão e mocks para os resultados PASS, FAIL e ERROR. Nenhuma ferramenta EDA foi chamada nessa verificação.
- O [ZIP de auditoria offline](../build/phase3/compact_sweep_004/offline-audit.zip) e o [SHA-256](../build/phase3/compact_sweep_004/offline-audit.zip.sha256) registram o replay. A primeira validação do deck com o solver fica a cargo do piloto manual.

## Referências de trabalho

[Especificação](../specs/technical_specification.md) · [Contrato de caracterização](phase3_characterization_contract.md) · [Contrato temporal](../specs/sram_4x8_timing_contract.md) · [Transferência](transferencia_sram_4x8/CONTINUIDADE.md) · [Base nominal](../characterization/phase3/sram4x8_nominal/base/database.json) · [Fechamento funcional](transferencia_sram_4x8/FECHAMENTO_FUNCIONAL_50MHZ.md)
