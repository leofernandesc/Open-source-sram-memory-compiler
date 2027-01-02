# SRAM 4×8 candidate_480_v7 — Liberty nominal preliminar

Branch `feature/phase3-infra-leonardo`, base `9405797c`, worktree separado. Macro `sram_4x8_wrapper`, 480 × 270 µm. PEX `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`. Nenhum layout, PEX, estímulo histórico ou veredito foi modificado.

## Dados aceitos

Foram conferidos três ZIPs da Release `sram4x8-phase3-transfer-20261203` pelos seus sidecars, os cinco recibos consolidados e os hashes das três ondas originais lidas diretamente do ZIP. A consolidação preserva 928 observações aceitas, os nulos, a condição e a origem por linha. As observações SS sob janela estendida e antecipação adicional permanecem separadas. O ownership integrado FF continua formalmente INCONCLUSIVO.

A análise offline refez 61 integrais de operação/idle com a função de Danilo de integração de −VDD·I(VDD_SRC), comparando-as com o arquivo consolidado. Também mediu a referência CLK↓50 nas ondas para decompor 22 tACCESS aceitos e obter o tempo até a palavra validada após a descida.

| Corner | CLK↓→palavra válida (ns) | CLK↓→DATA50 observado (ns) | E leitura bruta / incremental (pJ) | E escrita bruta / incremental (pJ) | Idle com clock (µW) |
|---|---:|---:|---:|---:|---:|
| TT | 0,590–0,618 | 0,510–0,565 | 10,208–10,843 / 7,152–7,699 | 9,631–11,555 / 6,834–8,760 | 139,74–160,96 |
| SS parcial | 0,876–0,912 | 0,765–0,841 | 10,324–11,015 / 7,232–7,754 | 8,284–9,674 / 5,444–6,836 | 141,88–163,07 |
| FF | 0,434–0,457 | 0,371–0,414 | 10,155–10,839 / 7,127–7,700 | 9,675–11,581 / 6,897–8,806 | 138,74–160,01 |

A tabela considera a fixture original e operações aprovadas. Janela de 20 ns com idle pareado por ciclo e estado. As energias são da macro, aferidas na fonte VDD da macro, incluindo atividade de clock e pré-carga no valor bruto. Potência incremental de operação e potência média permanecem no CSV/JSON. O idle tem clock ativo. Atribuir essas energias a um único arco de pino em `internal_power` criaria uma atribuição sem evidência.

A soma das capacitâncias extraídas que cruzam a fronteira da rede resistiva do pino indica 41,006 fF para CLK, 8,006–8,969 fF para ADDR, 2,880–3,422 fF para controles e 9,087–14,166 fF para DATA. Essa soma inclui acoplamentos geométricos e não mede carga efetiva dependente do estado, dos MOS e das transições vizinhas. A onda arquivada contém corrente DATA em série para ownership, mas as transações operacionais têm sobreposição de efeitos e não há correntes de todos os outros estímulos. Nenhum `capacitance` foi emitido.

O acervo SNM 07b mantém hold e read separados para a 6T esquemática isolada, tt_mm, 1,8 V, 27 °C com mismatch local. Cada modo tem 200 amostras válidas. Hold tem mínimo amostral 655,44 mV e média 684,74 mV. Read tem mínimo 381,60 mV, média 409,96 mV e seis tentativas inválidas. Não se combinam SF, temperaturas distintas, nominal determinístico, macro ou yield. Incluídos CSVs de amostras e tentativas e auditorias VTC.

## Liberty e OpenSTA

TT e FF contêm oito arcos CLK↓50→DATA50 sob condição pública de leitura, um por bit, com ambas as transições. Usado o maior valor observado entre os quatro endereços para cada tabela e polaridade, com a linha de origem em `audit.json`. O modo também depende da leitura registrada na subida anterior, exigida pelo protocolo e pela fixture. O ponto NLDM registra 0,03 ns para o slew de entrada 20–80% de uma rampa linear completa de 50 ps, e 0,01 pF de carga por bit. O slew de saída respeita os 20–80% / 80–20%. SS fica com a interface e sem arcos numéricos por falta de duas combinações de endereço/polaridade por bit na fixture original. Valores parciais e os dois pontos com antecedência adicional seguem disponíveis fora da Liberty.

Os tempos tEN/tDIS arquivados são testemunhas de corrente sob sonda de 1 kΩ e limiar de 50 µA. O follow-up SS completou 24 tEN sob janela estendida. Essa instrumentação não caracteriza tabelas `three_state_enable/disable` para saída em carga nominal. Também ficam ausentes setup, hold, potência estática, potência interna por evento, capacitância de pinos, período mínimo e sweeps. Bibliotecas `dont_use`, para auditoria e integração preliminar.

OpenSTA 2.7.0 verificou a leitura da Liberty, o link dos 14 sinais funcionais, a borda e a condição, e reproduziu os maiores atrasos de cada bit na carga de referência. VDD/VSS descritos como `pg_pin`. A ausência de caminho SS foi verificada. O harness não estabelece margem da macro completa.

## Ensaios complementares preparados, aguardando liberação

Três decks, um por corner, 486,5 ns cada. Reutilizam o prefixo de inicialização, PEX, solver, modelos, carga e readbacks nominais. Após inicialização, CLK fica parado baixo e o chip desabilitado para a janela estática. Em seguida, um pulso isolado de subida e descida por pino (14 pares) sob condição desabilitada, com medidores de 0 V e DATA medido do lado da macro, excluindo os 10 fF de carga externa da integral de corrente. O histórico retoma o clock de 50 MHz para readback dos quatro endereços. A janela de clock parado é específica do diagnóstico.

Antes de aceitar resultados, exija onda a 486,5 ns, tensões estabilizadas e concordância entre as duas metades da janela estática, controles estáveis, barramento sem condução da macro durante os pulsos e os quatro readbacks corretos. Para C efetiva, subtraia nível estacionário de corrente de cada estado, integre a carga assinada e divida pelo swing real no pad. Confira carga e descarga, convergência ao aumentar a janela de integração e ausência de contenção. Reporte direção e estado. A medição estática proposta cobre um estado inicial concreto de retenção, sem alegar máximo sobre todos os estados. O dry-run validou os decks e dependências arquivadas sem simulador. A análise elétrica de aceitação e a integração com o runner precisam de validação antes de liberar esses decks.

Custo projetado dos três diagnósticos em série: 25–45 min por corner, 75–135 min no total, estimados pela razão de horizontes sobre as execuções de 886,5 ns de 56–62 min, com folga para elaboração e exportação. Reserve cerca de 2,5 GiB de RAM para o worker e 1,5 GiB de disco para ondas e pacotes, separados da regressão 8×8. As fases estática e sem comutação podem reduzir o custo real, ainda não medido.

Depois de validar a margem de dados e controles em SS nos dois lados da captura, preparar um único follow-up SS focado, com limite planejado de 690 ns e orçamento de 40–65 min. O arquivo `ss_nominal_followup_plan.json` lista os ciclos pendentes e as condições. O ensaio de lacunas continua bloqueado e sem deck executável até definir o ponto de timing. O ponto com antecipação adicional, se necessário, será uma condição distinta. Sem novas campanhas amplas.

## Reprodução offline

Baixe da Release o lote `07b-referencia-e-snm.zip`, o ZIP nominal consolidado e o ZIP nominal de acesso/IO/potência, cada um com seu `.zip.sha256`, no mesmo diretório. Python 3.11+.

```bash
python3 -B tools/compact_liberty/build.py build/liberty4x8_inputs build/liberty4x8_new
python3 -B -m unittest discover -s tools/compact_liberty -v
python3 -B tools/compact_liberty/prepare.py build/liberty4x8_inputs build/liberty4x8_diagnostics_new --dry-run
```

Para materializar os decks diagnósticos em um diretório novo, omita `--dry-run`. O pacote de auditoria contém decks e planos compactos. Binding, fabric, modelos e suas identidades vêm do ZIP selado quando se materializa a bancada. Para repetir OpenSTA, use `check.tcl` e `harness.v`, definindo `SRAM_LIB` e `SRAM_HARNESS`. Executável do contêiner pinado `isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8`, caminho `/opt/openroad/ee97594/bin/sta`. Grave os logs `opensta_tt.log`, `opensta_ss.log` e `opensta_ff.log` no diretório de resultados e rode `verify_sta.py` sobre ele.

A matemática de cruzamentos, interpolação e energia foi reutilizada de `d22b7846:tools/phase3_rc_characterization.py` de Danilo. O protocolo reaproveita a infraestrutura nominal do projeto. Nas refs locais de Danilo consultadas não foi encontrado um gerador Liberty da SRAM; o gerador deste pacote é novo. Nenhuma medida de outra geometria entrou nas tabelas.
