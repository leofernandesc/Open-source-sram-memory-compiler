# Memória de continuidade — Memory Compiler SRAM SKY130A

**Checkpoint:** 29/11/2026, 19h55, Manaus. **Estado:** IN_PROGRESS; electrical_qualification=NOT_CHARACTERIZED; signoff_achieved=false.

## 1. Retomar a sessão

- Repositório: `/home/danilo_cunha/projetos/ueletronica/projeto-sram`.
- Branch: `integration/phase3-danilo-ss`.
- HEAD de referência: `6179fee1dcfe5f71f1d81122a1ec333dae66fc0c`.
- No checkpoint inicial o checkout estava limpo e upstream local sincronizado. Às 19h55 havia 37 entradas de alterações locais e não rastreadas antes desta atualização, com HEAD acima. Não foi feito novo fetch.
- Plano principal: `docs/plano_finalizacao_proposta_20261129.md`. A seção 3 e a ordem da seção 4 foram consolidadas às 19h55; as atualizações ao final registram a evolução e os recibos. Consulte também `docs/phase3_plano_fechamento_20261124.md`, `memory/memory-ip/run_state.md` e `memory/pd/run_state.md`.
- Objetivo do usuário: continuar a implementação até concluir integralmente a proposta adaptada de 09/09/2026, usando o máximo de hardware viável para simulações, preservando as referências e evidências já fechadas.
- Trabalhar com saídas novas em `build/`, manifestos e SHA256. Não sobrescrever tentativas anteriores, layouts congelados da Fase 1/2 ou a referência v6. Não promover resultados exploratórios a sign-off nem inventar aceite da equipe. Não criar commits/push automaticamente.

### Commits consolidados

| Commit | Escopo |
|---|---|
| `959de181` | Decoder/harness com suporte 16×8 |
| `a8ee6636` | Exportação Verilog e candidatos públicos dimensionados |
| `2ad9dd7c` | Matrizes físicas, drivers e periféricos de coluna |
| `ba296d72` | Decoders físicos transistor a transistor |
| `eba78a2e` | Extração RC e correção de precisão |
| `c7c1e073` | SNM e Monte Carlo |
| `430653d6` | Referência física v6 preservada |
| `190efb29` | Plano de finalização e estados de execução |
| `6179fee1` | Ignora arquivos temporários `.run.lock` |

## 2. Critério de conclusão da proposta

Até **14/12/2026**, entregar 4×8, 8×8, 16×8 e 32×8 com GDSII, LEF, Verilog e Liberty simplificada coerentes, DRC/LVS limpos. Para 8×8 e 32×8, demonstrar acesso, potência dinâmica/estática e SNM, pelo menos 200 amostras de Monte Carlo no escopo previsto e corners TT/SS/FF. Até **19/12/2026**, manual, relatório, demonstração e reprodução independente. A varredura completa de tensão/temperatura foi dispensada na proposta; domínio nominal e condições de caracterização precisam de aceite da equipe. O escopo integral continua vigente.

## 3. Estado técnico consolidado

| Evidência | 4×8 | 8×8 | 16×8 | 32×8 |
|---|---|---|---|---|
| Verilog exportado, verificações | 15.619 | 19.187 | 30.931 | 72.851 |
| Matriz nua DRC/LVS nativo e stream | referência F2 | 384 MOS PASS | 768 MOS PASS | 1.536 MOS PASS |
| Matriz + drivers WL | referência F2 | 416 MOS PASS | 832 MOS PASS | 1.664 MOS PASS |
| Fabric com periféricos de coluna | v6 | 612 MOS PASS | 1.028 MOS PASS | 1.860 MOS PASS |
| Decoder físico isolado | folha v6, 33 MOS | 95 MOS PASS | 165 MOS PASS | 311 MOS PASS |
| RC da matriz nua | PEX v6 da macro | PASS | PASS | PASS |
| PEX pública | v6 PASS | PASS estrutural, 6.381 pares sem divergência | ativa, sem manifesto | pendente |
| Função elétrica pública em PEX | 72/72 bits por corner, PASS v6 | TT diagnóstico timeout, idle 1/1 | pendente | pendente |
| GDS macro pública DRC/LVS | v6 PASS, 1.785 MOS | PASS, 2.103 MOS | PASS, 2.661 MOS | PASS, 3.759 MOS |
| LEF macro pública | PASS | PASS | PASS | PASS |
| Pacote preliminar GDS/LEF/Verilog | PASS | PASS | PASS | PASS |
| Liberty qualificada | pendente | pendente | pendente | pendente |

**Limite:** PASS físico significa DRC zero e LVS único no escopo indicado. Os quatro pacotes têm interface GDS/LEF/Verilog conferida, 138.588 verificações comportamentais e signoff_achieved=false. A função elétrica da v6 é evidência da referência 4×8; a qualificação dos candidatos e Liberty permanece aberta. Decoder PDN RC PASS em 8/16/32, mas timing TT/SS/FF PASS/FAIL/PASS em 8/16 e FAIL/FAIL/PASS em 32, total 5/9 PASS_EXPLORATORY. SNM clamped não demonstra yield da macro.

### 4×8 v6 / Fase 3

- Referência híbrida: StrongARM nos bits 3, 6 e 7; cinco senses originais. C250 e regressão de 18 ciclos em TT/SS/FF concluídas, 72/72 bits lidos por corner; P4 tecnicamente fechado.
- P0 concluído; P1 localmente verificado, distribuição/reprodução por outra pessoa pendente; P2 e P4 tecnicamente fechados; P3 aguarda aceite coletivo. P5 provisório e P6 aberto.
- Baseline em `build/phase6_area_p6_20261129/baseline/`, 11/11 cópias verificadas, inventário separado do `pex_manifest.json`. SHA256 inventário `185b6e9dc2fac57889fbae369f4b438da88acced45f3951ee94e211a482a27f1`; PEX v6 `a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f`; GDS `315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37`.
- P5: 907 observações, 675 medidas, 232 sem valor; OEb tDIS 48/48 e tEN 32/48 (SS pendente); CSb tDIS 72/72 por corner e tEN somente FF; WEb pendente; ADDR0 baseline PASS e 42 decks preparados, perturbações ainda não executadas. Potência quieta TT/SS/FF 6/6; SNM nominal e mismatch local provisórios. Timing interno observado não substitui constraints públicas.

### Matrizes, RC e SNM maiores

- `tools/phase6_array_physical.py`: tile 6T congelado, 17,25 × 14 µm. Resultados em `build/phase6_array_physical_20261129/{8x8_v2,16x8,32x8}`. Matriz nua 138 × 112/224/448 µm.
- `tools/phase6_array_row_drivers.py` e `_stream.py`: integração dos drivers; auditoria independente por linha. `build/phase6_array_row_drivers_20261129/`.
- `tools/phase6_column_fabric.py` e `_stream.py`: oito precharges, oito write drivers, cinco senses originais, três StrongARM, seis buffers e taps. Resultados `build/phase6_column_fabric_20261129/{8x8_v2,16x8,32x8}` mais diretórios `_stream`. Bbox 367,5 × 340/540/940 µm. Oito entradas v6 recuperadas e verificadas por SHA256 em `build/phase6_fabric_inputs_20261129/manifest.json`.
- RC: Magic 8.3.613 tem defeito reproduzido de dupla contagem de acoplamento. Usar Magic 8.3.703 otimizado em `/work/build/phase3/magic-8.3.703-opt/bin/magic` (SHA256 `0eecc12f6a4e7260ea5de81bb1651baf2e6ec8ec649f9f2175a06672c57e26d2`, 375 arquivos recuperados). A instalação anterior de 8.3.703 foi usada na auditoria inicial das matrizes. `tools/phase6_array_pex.py` recupera precisão do literal C-only a partir do `.ext` somente se as condições verificadas forem satisfeitas. Não alterar tolerâncias nem capacitâncias RC. Resultados aprovados `build/phase6_array_pex_703_precision_20261129/{8x8,16x8,32x8}`: 1.169/2.329/4.649 pares auditados, zero divergências; 67/67 testes RC. Diretórios anteriores `_pex_` e `_pex_703_` são tentativas históricas, não a referência aprovada.
- SNM: `tools/phase6_array_snm.py`, célula central extraída de 8×8 e 32×8 com BL/BLB clamped e WL ideal, 1,8 V, 27 °C. Nominal TT/SS/FF hold 690,561/708,021/670,959 mV e read 414,349/432,427/389,089 mV, 12/12 pontos. TT mismatch 240 seeds (20001–20240) por modo/dimensão, 960/960 válidas, nenhum zero. Médias hold/read em mV: 8×8 682,294/403,263; 32×8 682,062/402,489. Evidências `build/phase6_array_snm_20261129/{8x8,32x8}/{nominal,mismatch}/summary.json`. Não inferir yield da macro nem SNM distribuída completa.

### Decoder físico — piloto inicial

- `tools/phase6_decoder_devices.py`: NMOS W=1/2/3/4 µm, PMOS W=2 µm, L=0,15 µm. v2 DRC0 mas corpo desconectado; v3 `viagb 100` no gerador SKY130A corrige contato do guard ring. Cinco tipos DRC0 e LVS único. Saídas `build/phase6_decoder_devices_20261129/v3/{n1,n2,n3,n4,p2}`.
- `tools/phase6_decoder_physical.py`: predecoder baixo 33 MOS + lógica superior exata da função `circuit(depth)` em `tools/phase6_decoder_electrical.py`. v1 falhou M5 spacing/area; v2 DRC0 porém 91/95 MOS porque a folha F1 tinha 29 MOS; v3 recuperou a folha v6 correta, 33 MOS, SHA256 `7073e936176c2e0f887bee8b41dce13621860a23b3da937d9dcf61d0f858eb38`, 145896 bytes. Origem `../phase3_evidence_20261124/build/phase3/strongarm_triple_20261122/physical/fabric_v6/row_decoder.mag`, inventário externo verificado. Cópia `build/phase6_decoder_inputs_20261129/`.
- `tools/phase6_decoder_physical_stream.py` validou GDS reimportado, hierarquia, instâncias, posições, portas e W/L/body. Native+stream PASS, 51 hashes de artefatos verificados.

| Dimensão | Diretório nativo | Bbox µm | SHA256 GDS |
|---|---|---|---|
| 8×8 | `8x8_v3` | 878,2 × 204,74 | `4b24316a5b6f625b437ea75516ff1395522b10be02292ad440ccf0a7fdf859fd` |
| 16×8 | `16x8` | 1718,2 × 348,74 | `ea3f12c8d16785cf9bbfe79eaf752a408b88cba2509b34c7f74a322ef991ae45` |
| 32×8 | `32x8` | 3470,2 × 644,74 | `6697641883def90026ca4c36690f9da72a6aba3b17e33552f5ec6182825fe8aa` |

Raiz `build/phase6_decoder_physical_20261129/`, streams `8x8_stream`, `16x8_stream`, `32x8_stream`. O layout atual usa transistores em fila e barramentos horizontais M5 com escapes M4. É o piloto histórico de conectividade. As variantes compactas PDN já foram integradas aos candidatos públicos; ver checkpoints posteriores. Preservar esta versão como referência LVS.

### Circuitos públicos e simulação

- `tools/phase6_public_candidate.py` gera `build/phase6_public_20261129/{8x8,16x8,32x8}/core.spice`, referência estrutural com controle mapeado v6, captura de endereço superior, DATA tri-state e sense híbrido.
- `tools/phase6_public_fixture.py`: TT full preparado 36/68/132 ciclos; 730/1370/2650 ns. 8×8 TT parcial linhas 0/7, 12 ciclos, timeout 600 s em 39,0702/250 ns, sem onda; `build/phase6_public_fixture_20261129/8x8/TT_subset/receipt.json`. INCONCLUSIVO. Não repetir o mesmo teste sem mudar diagnóstico.
- Harness ideal 8×8 TT 128/128 bits PASS; 16×8 estrutura PASS, TT preparado; 32×8 TT parou em 214/1970 ns e diagnósticos sparse/KLU expiraram sem onda. Decoder elétrico isolado 16×8 TT/SS/FF 16/16 por corner, sem simultaneidade; Icarus 8/16/32 PASS.

## 4. Próximas tarefas, na ordem sugerida

1. **Conferir a PEX16 em andamento.** Sessão 86375, PID Magic 151342, 33 min e 94% CPU às 19h55, sem manifesto final. Aguardar conclusão no lock compartilhado; conferir recibo, identidade GDS, hashes, auditoria RC e conectividade. PEX32 permanece pendente.
2. **Diagnosticar o decoder PDN.** Após liberar recursos, executar probe 32×8 SS, seguido de 32 TT, 16 SS e 8 SS, com pais verificados. Cinco de nove ensaios isolados passaram; quatro falharam. Usar formas de onda para decidir ECO, preservando folha v6 de 33 MOS, polaridade e janelas. Nova identidade exige DRC/LVS/PEX/LEF, integração e regressão. O piloto de distribuição RC indica hipótese de fanout, sem causalidade demonstrada.
3. **Diagnosticar a função pública 8×8.** Executar bancada TT linha 7 com redução capacitiva do nó flutuante (hipótese de carga livre zero) já preparada. Comparar com o recibo original e registrar checkpoints, progresso e ondas. A redução é diagnóstica; a PEX original permanece referência. Investigar resultados antes de escalar.
4. **Concluir PEX32 e função pública dimensional.** Compactação e integração inicial já concluídas para os candidatos 8/16/32. Validar PEX da identidade final, escrita, leitura, idle, Hi-Z e seleção em TT/SS/FF. Avaliar margens dos senses. Serializar tarefas pesadas neste host enquanto houver pressão de memória; distribuir lotes em máquinas independentes quando disponíveis.
5. **Fechar P5 v6.** Executar OEb/SS longo, WEb TT/SS/FF, CSb tEN TT/SS, extremos e refinamento dos 42 decks ADDR0, demais endereços, DATA e controles, slew/carga e potência. Obter aceite coletivo do domínio e reconciliar medidas ausentes.
6. **Caracterização dimensional e Liberty.** Medir acesso, potência estática/dinâmica e SNM de 8×8/32×8 pelo método aceito; aproveitar evidência nominal e mismatch clamped já disponível no escopo indicado. Qualificar quatro Liberty com identidade física final, parser/STA, pinos e comparação SPICE. Regressão também para 16×8.
7. **Reprodução e entrega.** Fechar quatro pacotes com GDS/LEF/Verilog/Liberty, manifestos dimensão × corner, relatório, manual, demonstração, P1 externo e P3 coletivo. Marco 4 em 14/12, entrega em 19/12. Coordenar PRs e revisões sem publicar automaticamente. Atualizar plano e run_states em cada checkpoint.

### Comandos de partida

```bash
cd /home/danilo_cunha/projetos/ueletronica/projeto-sram
git status --short --branch
git rev-parse HEAD
free -h
nproc
pgrep -a -x ngspice || true
pgrep -a -x magic || true
pgrep -a -x magicdnull || true
pgrep -af phase6_public_pex.py || true
```

Diagnóstico P5 já preparado, a executar quando não houver simulador pesado ativo (janela máxima 4 h; coletar progresso e recibo):

```bash
tools/sram-eda python3 tools/phase3_p5_control_pilot.py run /work/build/phase3/p5_control_long_probe_20261129/OEb/SS --timeout-s 14400
```

Para reproduzir um decoder em novo diretório, após conferir entradas e memória:

```bash
tools/sram-eda python3 tools/phase6_decoder_physical.py 8 build/phase6_decoder_physical_repro/8x8
tools/sram-eda python3 tools/phase6_decoder_physical_stream.py build/phase6_decoder_physical_repro/8x8 build/phase6_decoder_physical_repro/8x8_stream
```

Use `tools/sram-eda` para dependências EDA (host não tem gdstk). Na leitura de 29/11: 16 CPUs, RAM 6,7 GiB, 2,0 GiB disponível e swap livre 577 MiB; nenhuma saída de pgrep para ngspice/magic. Reavaliar no início da sessão. Serializar EDA pesado com `build/phase3/.eco_simulator.lock`; paralelismo leve de DC conforme RAM medida (4 workers usados anteriormente). Não apagar locks de processos ativos.

## 5. Portabilidade e evidências

O `.gitignore` exclui `build/phase3/`, `build/phase6_decoder_*/`, `build/phase6_harness_*/`, `build/phase6_functional_*/`, logs e arquivos `.run.lock` conforme padrões existentes. Os scripts do decoder foram commitados, mas a geometria e recibos ignorados estão locais. A reprodução em outra máquina depende da cópia verificada desses diretórios e da referência externa `../phase3_evidence_20261124/`; não presumir que git clone restaura tudo. O inventário externo foi localizado no host; o comando de P5 acima foi apenas conferido como preparado, não executado neste checkpoint. A documentação anterior contém os hashes completos das matrizes/fabrics e os resultados históricos. Preservar logs e ondas, com pacote externo e manifesto antes de transferir a outro host. A memória desta sessão é um handoff; não substitui o plano detalhado nem os recibos.

## 6. Atualização — integração física pública 8×8, 29/11

- Os decoders compactos sem stripes e suas campanhas RC/timing estão detalhados no plano de finalização. As falhas de janela em 8/16 SS e 32 TT/SS continuam abertas.
- O primeiro 8×8 roteado falhou PG. A versão com trunks M4 de 2,2 µm e LEFs corrigidos passou DRC/LVS nativo e stream nas três profundidades; placement 719×490, 725×765, 735×1290 µm. Raízes `build/phase6_decoder_pdn_20261129`, `build/phase6_decoder_pdn_abstract_20261129`, `build/phase6_decoder_place_20261129/*_pdn`.
- 8×8 corrigido: PG conectado, zero violações do roteador, DRC integral zero e LVS único do GDS reimportado; 2103 MOS, 17 portas, bbox 719×490 µm. `build/phase6_public_stream_20261129/8x8_v1/results.json`, SHA GDS `7c34e6df0786d222c5545690b3d03e2e4533fe0e5705b1b61019b2ae54e4ac7f`. Os 16 hashes do recibo conferem. `tools/phase6_public_stream.py` expande a referência independente e monta o GDS físico com fillers.
- `tools/phase6_public_pex.py` preparado para usar o auditor de RC completo e verificar portas com índices entre colchetes e quantidade de terminais de alimentação a partir do esquema. Ainda sem execução comprovada. Próximo: concluir PG/route/stream 16 e 32, extrair RC do 8×8 público e dos decoders com stripes, validar LEF pública e função elétrica.

- 16×8 e 32×8: roteamento/PG concluídos, `route_drc.rpt` vazio, 16 hashes conferidos; recibos `build/phase6_decoder_route_20261129/{16x8_pdn,32x8_pdn}/results.json`. Ainda requerem validação integral de stream. 8×8: LEF pública PASS, 17 pinos/60 retângulos, SHA256 `fffe651b6ee6fc1d4c586669d20aad3a2b26a7862be0a6c6157769e8e43d2d3a`, recibo `build/phase6_public_lef_20261129/8x8_v1/results.json`. Regressão RC 67/67 no ambiente EDA.

- 16×8 stream DRC0, LVS único, 2.661 MOS/18 portas, GDS SHA `7c69c1d4a8618fa5012801d9489c4c03529a57ab52ec40f9aeddfa98275dbdad`, 16 hashes conferidos, `build/phase6_public_stream_20261129/16x8_v1/results.json`. LEF 16×8 e stream/LEF 32×8 na sequência de execução (sessão 71546), aguardando lock enquanto PEX 8×8 (sessão 17956) roda.
- `tools/phase6_public_rc_fixture.py` criado e compilado; mapeamento dos gates físicos e binding bijetivo sem alteração de parâmetros testados em LVS 8/16. Suporte a grupos distribuídos e diagnóstico curto 90 ns em `phase6_public_fixture.py`. A execução exige recibo `PASS_PUBLIC_RC_STRUCTURE`.

## 7. Atualização — pacotes e checkpoints de simulação, 29/11

- Pacotes 4×8 e 8×8 em `build/phase6_candidate_package_20261129/{4x8,8x8}/manifest.json`, `PASS_CANDIDATE_VIEW_INTERFACE`, três views físicas/comportamentais verificadas e três rejeições negativas por dimensão. `liberty_status=PENDING_CHARACTERIZATION`, `electrical_equivalence=PENDING_QUALIFICATION`, `signoff_achieved=false`. Repetir 16/32 quando as respectivas LEFs passarem.
- Magic otimizado 8.3.703 recuperado de `../phase3_evidence_20261124/manifest.json`, 375 arquivos/6.223.767 bytes verificados, caminho `/work/build/phase3/magic-8.3.703-opt/bin/magic`. Binário SHA256 `0eecc12f6a4e7260ea5de81bb1651baf2e6ec8ec649f9f2175a06672c57e26d2`. Usar `--magic` em novas extrações. PEX 8×8 sessão 17956 continua ativa (PID 128667, `.res.ext` 472 KiB, sem recibo); sessão 71546 aguarda lock com LEF16 e sequência stream/LEF32. Não duplicar processos ativos. RAM disponível 1,8 GiB e swap livre 9 MiB na última conferência.
- `--checkpoints` implementado e permitido apenas com `--diagnostic`: capturas cumulativas em 26/46/66/86 ns, onda final 90 ns e hashes no recibo mesmo em timeout. Sete testes da bancada passaram, incluindo auditoria de prefixo válido e rejeição de prefixo truncado. `checkpoint_audit.json` mantém escopo `DIAGNOSTIC_ONLY` mesmo em timeout. Mecanismo validado em circuito RC sintético, `build/phase6_checkpoint_validation_20261129/manifest.json`, 3.673/3.676 amostras e desvio máximo interpolado 0,774 µV. Checkpoints mudam passos adaptativos; reservar ao diagnóstico. Após PEX aprovada, usar comandos do plano principal para TT linha 7.


## 8. Atualização — PEX pública 8×8 e pacote 16×8, 17h06

- PEX pública 8×8 `PASS_PUBLIC_RC_STRUCTURE`, 2.103 MOS, 21.365 R, 14.993 C, 17 portas, 1.794/1.805 terminais MOS VDD/VSS conectados, sem curto. Oito divergências iniciais resolvidas com 102 restaurações subatto da fonte nativa, 6.381 pares auditados e zero divergências. 12 hashes conferidos. Recibo `build/phase6_public_pex_20261129/8x8_v1/manifest.json` SHA `eb3cdafe3ad1b7161933ad519d181a23a84804318d7171d04594ac5b64c14cae`.
- TT diagnóstico linha 7 preparado em `build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7`, 90 ns, quatro ciclos, 218 vetores, checkpoints, cinco hashes conferidos. Executar com `tools/sram-eda python3 tools/phase6_public_rc_fixture.py run build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7 --timeout 3600` quando o lock estiver livre.
- LEF 16×8 PASS, 18 pinos, 88 retângulos. Pacote 16×8 PASS, 2.661 MOS e 30.931 verificações, `build/phase6_candidate_package_20261129/16x8/manifest.json`. Todos os hashes de arquivos conferidos. Sessão 71546 passou ao stream 32×8, após o qual executa LEF32. Próximo pacote 32×8 após recibos. O diagnóstico TT ainda não foi executado e Liberty/qualificação elétrica continuam pendentes.


## 9. Atualização — quatro pacotes preliminares, 17h15

- Stream 32×8 PASS, DRC0, LVS único, 3.759 MOS, 19 portas; GDS `a88fc27585e9ae074a16d00922e8de14893c742b7eced2187d01a4a3cf6588b8`, 16 hashes conferidos. LEF32 PASS 19 pinos/139 retângulos, 735×1290 µm, SHA `24b3b00a0f1ef5398aeecd102b5b65bbcfba7d8bbe2aaa2713ada07e041bdab4`. Sessão 71546 concluída código 0.
- Quatro pacotes GDS/LEF/Verilog em `build/phase6_candidate_package_20261129/{4x8,8x8,16x8,32x8}` PASS, 12 views e todos os recibos conferidos; 138.588 verificações comportamentais, testes negativos de direção, modelo e hash repetidos em 16/32. Liberty/qualificação elétrica pendentes.
- Diagnóstico 8×8 TT linha 7 iniciado, sessão 78782, ngspice PID 137721, timeout 3600 s. `build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7`. Sem veredito. Não duplicar processo; conferir checkpoints e recursos. Depois, reextrair decoders com trunks corrigidos, repetir timing e prosseguir com PEX dimensional e caracterização.


### Diagnóstico elétrico público 8×8 TT — 29/11, 19h08

A tentativa `build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7` terminou com código 124 (timeout configurado de 3.600 s; elapsed registrado 3.409,88 s). O último progresso do ngspice foi 33,5111 ns de 90 ns. O primeiro checkpoint contém o ciclo idle completo, aprovado em todos os oito bits, ownership e exclusividade das wordlines. Não há segundo checkpoint nem waveform final; escrita e leitura não foram qualificadas. Recibo SHA256 `2b2f38b23e92246ffa0426eed313742288ee3f37c4aa4fb4915fef75e2c09388`, auditoria SHA256 `7d37618b2878395fe94309fac27fefcc24f50a566a4a137c4d2699160a5ceb6a`; hashes do manifesto, log, checkpoint e vínculo da auditoria conferidos.

O auditor `tools/phase6_rc_passive_components.py` identificou 877 componentes resistivos, 876 com MOS ou porta e um condutor exclusivamente capacitivo, `m1_23120_13008#` (alias `rc11036` na bancada), com 21 capacitores incidentes (6 literais zero). Corresponde ao nó indicado pelo aviso de matriz singular na inicialização. A topologia e os valores extraídos foram preservados. Recibo `build/phase6_passive_components_20261129/8x8_v1.json`, SHA256 `c67ecee23a58ab1c6701d3fe2dd4e1a8f30517c6f0cee03d934595a99c63de48`.

Iniciada a reextração RC dos decoders com trunks corrigidos, seguida das nove tentativas isoladas de timing TT/SS/FF em `build/phase6_decoder_timing_20261129_pdn/`. Sessão 77069, sem resultado concluído no início. Manter a janela original e o lock exclusivo. A qualificação pública e a Liberty continuam pendentes.


### Decoders PDN e extração pública 16×8 — 29/11, 19h34

A sequência 77069 concluiu as nove simulações isoladas, com carga de 10 fF por saída, ciclo de 8 ns, 1,8 V e 27 °C. Os decoders com trunks M4 de 2,2 µm passaram `PASS_DECODER_RC_STRUCTURE` nas três profundidades, com zero divergências nos 1.789 pares capacitivos e 28 hashes verificados. Recibos em `build/phase6_decoder_rc_20261129/pdn_{8,16,32}/manifest.json`.

| Profundidade | MOS / R / C | Pares C | TT | SS | FF |
|---|---|---:|---|---|---|
| 8 | 95 / 558 / 599 | 309 | PASS | FAIL | PASS |
| 16 | 165 / 1.050 / 1.029 | 510 | PASS | FAIL | PASS |
| 32 | 311 / 2.157 / 1.964 | 970 | FAIL | FAIL | PASS |

O diagnóstico `build/phase6_decoder_timing_diagnostics_20261129/pdn_v2.json` (SHA256 `e56759db46c63b3d4c04f2b7857a5c689e472953288f298d689b708115116546`) preserva os nove vereditos originais, cinco `PASS_EXPLORATORY` e quatro `FAIL`. Não houve subidas ausentes ou platôs de precharge inválidos. Descidas fora da janela: 8 SS 1/8 (0,0635 ps de atraso), 16 SS 16/16 (até 170,1 ps), 32 TT 30/32 (até 110,8 ps), 32 SS 32/32 (até 405,9 ps, também 32 platôs de avaliação inválidos). Em 32 SS a tensão mínima selecionada foi −0,00732 V. Cargas incidentes extraídas L0/L1/L2/L3/PCLK chegam a 248/264/272/253/224 fF na profundidade 32. Investigar distribuição e dimensionamento dos buffers, com identidade física nova, repetindo as janelas originais. Esses valores são somas de capacitâncias incidentes, sem equivalência direta com carga efetiva.

Os 13 testes `test_phase6*.py` passaram no contêiner EDA, incluindo seis novos testes de diagnóstico; compilação Python e `git diff --check` passaram. PEX pública 16×8 em execução na sessão 86375, PID 151342, Magic 8.3.703, timeout 7.200 s. Última observação: extração resistiva, sem recibo, 11 min 50 s de processo. Não duplicar; 32×8 segue após liberar o lock. Qualificação elétrica e Liberty pendentes.


### Diagnósticos de nó flutuante e distribuição do decoder — 29/11, 19h47

A bancada pública TT de 8×8 linha 7 reduzida foi preparada em `build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7_floating_reduced`. O gerador `tools/phase6_public_floating_diagnostic.py` elimina somente o nó exclusivamente capacitivo com hipótese de carga livre inicial zero, pela transformação Cij=Ci*Cj/soma(C). Foram retirados 21 capacitores (seis zero), acrescentados 105 entre 15 vizinhos positivos; soma incidente 44,50759 fF. Permanecem os 2.103 MOS e 21.365 resistores, com 14.993→15.077 capacitores. O netlist original permanece preservado. Manifesto PREPARED, seis hashes conferidos, SHA256 `91a7f145a4f52104c4e78d56c80e07191266f9e5639d659007da20caa4d86f84`; redução SHA256 `e38c7cd4e71d0d2c19659bca546fba946bb71d82be18b223da7a4eb66c82d088`. Validação sintética ngspice 44.2 com 5.023 amostras por caso, erro interpolado máximo 1e-10 V e 1e-15 A, `PASS_SYNTHETIC_ZERO_CHARGE_DIAGNOSTIC`, seis hashes verificados, manifesto `build/phase6_floating_validation_20261129/manifest.json` SHA256 `bc699b26745fbd591e9f6ce27e10d68527ab61753cdbfa8656bcb861ef6f677c`. A hipótese e os resultados são diagnósticos; a macro pública reduzida ainda não foi simulada.

As quatro bancadas `build/phase6_decoder_internal_probe_20261129/{8x8/SS,16x8/SS,32x8/TT,32x8/SS}` têm 37/76/152/152 endpoints internos e preservam o RC, estímulo, carga, duração e critérios originais. O runner `tools/phase6_decoder_internal_probe.py` agora confere os hashes do manifesto, auditoria e ondas originais, e compara a bancada, permitindo apenas as sondas adicionais. Valida forma/finitude/ordem temporal/horizonte das duas ondas, igualdade dos tempos e contagem de amostras do log, registra extremos nos platôs e cruzamentos de 50% nas janelas fixas e preserva o veredito original. O hash do runner executado é registrado separadamente do gerador. As quatro proveniências foram verificadas; transientes internos ainda pendentes. As sondas de PCLK, grupo e lane observam terminais PFET específicos, enquanto os inversores incluem os dois gates.

A análise passiva `tools/phase6_decoder_wire_diagnostic.py` usa os pares MOS RC/C-only e a matriz de condutâncias para medir resistência equivalente entre cada terminal de saída do transistor driver e todos os gates de carga, mantendo caminhos paralelos. Para PCLK a fonte é a porta. Os 28 hashes de entrada PEX foram reconferidos. Recibo `build/phase6_decoder_wire_diagnostics_20261129/pdn.json`, SHA256 `29db4c4d8d48404fe993684e51ef0ca665c7878a0b8033f3ad4136a6eff5564a`.

| Linhas | PCLK R máxima (Ω) | Lane R máxima (Ω), NFET/PFET | Grupo R máxima (Ω), NFET/PFET | C lane máxima (fF) |
|---|---:|---:|---:|---:|
| 8 | 0 | 742,33 / 842,79 | 712,33 / 830,06 | 82,32 |
| 16 | 745,58 | 770,49 / 870,95 | 734,54 / 852,27 | 144,45 |
| 32 | 921,15 | 823,74 / 924,20 | 776,95 / 894,68 | 271,68 |

O zero de PCLK em 8 indica coincidência dos gates e porta no nó do modelo RC extraído. As resistências excluem a resistência dinâmica do MOS e as capacitâncias incidentes não representam diretamente carga efetiva. A amplitude de crescimento das capacitâncias dos lanes sugere investigar fanout e comprimento de roteamento em conjunto com os transientes internos, antes de escolher ECO físico. Não há mudança de critérios nem de macro.

Regressão no ambiente EDA: 21/21 testes `test_phase6*.py`, incluindo integridade das ondas, cruzamentos equivalentes ao scan completo, circuitos resistivos série/paralelo e rejeição de topologias inválidas. Compilação Python e `git diff --check` OK. PEX pública 16×8 continua sessão 86375, PID 151342, 23 min 29 s na última checagem, arquivo resistivo 416 KiB e log de extração de resistência sem recibo. Lock ocupado, 1,0 GiB RAM disponível e 24 KiB swap livre. Não iniciar extrações/transientes pesados concorrentes.

Comandos de retomada após liberação do lock e conferência de RAM, em diretórios novos para tentativas posteriores:

```bash
tools/sram-eda python3 tools/phase6_decoder_internal_probe.py run build/phase6_decoder_internal_probe_20261129/32x8/SS --parent build/phase6_decoder_timing_20261129_pdn/32x8/SS --timeout 1800
tools/sram-eda python3 tools/phase6_public_rc_fixture.py run build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7_floating_reduced --timeout 3600
```

Conferir o recibo da PEX16, repetir os outros três probes com o `--parent` correspondente e prosseguir para PEX32. A qualificação elétrica e a Liberty seguem pendentes.


### Consolidação de continuidade — 29/11, 19h55 (Manaus)

PEX16 segue ativa (sessão 86375, PID 151342, 33 min, 94% CPU, RSS 259.388 KiB); `phase3_rc_flat.res.ext` 416 KiB, última escrita 19h41, log na extração de resistência e manifesto ausente. RAM disponível 2,4 GiB e swap livre 78 MiB. Não há evidência de conclusão ou falha. PEX32, probes internos e bancada reduzida seguem pendentes. Nenhuma nova EDA iniciada nesta atualização.

Ordem operacional após liberar o lock: validar PEX16, probes internos 32 SS → 32 TT → 16 SS → 8 SS, decidir ECO com evidência, diagnóstico RC reduzido 8 TT, PEX32 e função pública, P5 e caracterização/Liberty. Comandos preparados (diretório raiz do projeto):

```bash
tools/sram-eda python3 tools/phase6_decoder_internal_probe.py run build/phase6_decoder_internal_probe_20261129/32x8/SS --parent build/phase6_decoder_timing_20261129_pdn/32x8/SS --timeout 1800
tools/sram-eda python3 tools/phase6_public_rc_fixture.py run build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7_floating_reduced --timeout 3600
```

Os demais probes usam os diretórios correspondentes de dimensão/corner. O plano preserva os marcos de 14/12 e 19/12 e o escopo integral; contingências dependem de aceite coletivo. Os resultados continuam NOT_CHARACTERIZED, signoff_achieved=false.


### Revalidação P5 e fila PEX/decoders — 30/11, 02h13 (Manaus)

Checkout `integration/phase3-danilo-ss`, HEAD `9c7820a048fb5922fb36e6f245ecd2b0ba7c329e`, oito commits à frente da referência upstream local, com alterações de trabalho preservadas.

A exportação `build/phase3/p5_metrics_export_20261130_clk50/metrics.csv` foi recontada: 1.123 observações, 819 com valor e 304 sem valor. SHA-256 `f1a68e2f82efc83ce75f1c6ccf2abe317a3ccfa8c9a73479983b2216f5b9728a`. Os 304 campos vazios compreendem 144 observações sem transição (72 de atraso e 72 de slew), 144 de habilitação CSb TT/SS e 16 de habilitação OEb SS. Os pilotos WEb TT/SS/FF ainda não integram essa contagem. Foram conferidos os seis hashes de entrada de cada um dos seis preflights pendentes (OEb SS longo, CSb TT/SS, WEb TT/SS/FF), todos PREPARED e sem tentativa. Os três testes de leitura CLK50 passaram; compilação dos dois módulos Python e `git diff --check` sem erros. O relatório de leitura `build/phase3/p5_read_arcs_v6_20261130.json` possui SHA-256 `2f430306545f4c6af304b1e4a23e4fe87d7f051d9d287cae7c202007b46d2f51`. P5 permanece provisório.

A primeira PEX pública 16×8 terminou ERROR em `build/phase6_public_pex_20261129/16x8_v1/manifest.json` (SHA-256 `9739eacc079aad75fe36d862d44202405c14e7da164a02531fe26ab80232cd6d`). São 2.661 MOS, 25.076 R, 18.763 C e 18 portas; 8.599 pares auditados e uma divergência remanescente VDD/VSS (23.612,99361 versus 23.613,3 fF). A repetição com precisão de capacitância resistiva ampliada está aguardando o lock (PID 214038); patch `tools/magic-8.3.703-res-cap-precision.patch`, SHA-256 `fdc54528eeb7e1be9475b062a56f9e3b558a18bb5ea009800f047acf72e475e6`. A correção ainda precisa demonstrar conservação dentro dos critérios existentes.

O probe interno 32×8 SS concluiu com 12.755 amostras e código 0, `DIAGNOSTIC_ONLY`, repetição do auditor FAIL por platô de avaliação inválido no endereço zero. Os três hashes de saída e o vínculo ao manifesto conferem. Recibo `build/phase6_decoder_internal_probe_20261129/32x8/SS/diagnostic.json`, SHA-256 `0998054d99fcded4dc03d9bc81eb186775103d83fe0424b244a94915c65dae17`.

| Sonda | Cruzamento de avaliação após início nominal (ns) | Cruzamentos de liberação na janela original |
|---|---:|---:|
| PCLK no PFET de grupo | 0,028–0,029 | 32/32 |
| Grupo N no inversor | 0,143–0,148 | 64/64 |
| Grupo no PFET final | 0,716–1,012 | 32/32 |
| Lane no PFET final | 1,018–1,239 | 32/32 |
| Row N no inversor | 1,287–1,510 | 24/64 |

O atraso e a recuperação incompleta no estágio final justificam comparar os outros probes antes de escolher um ECO. A qualificação elétrica continua NOT_CHARACTERIZED.

PEX pública 32×8 em andamento (PID 207026, filho Magic 208052, 1h33min de processo pai), extração resistiva sem manifesto final. Probe 32×8 TT (PID 208126) e PEX 16×8 de precisão (PID 214038) aguardam o mesmo lock. Enfileirados probes 16×8 SS e 8×8 SS em sequência, sessão 14772 (launcher 229815, primeiro runner 229825). Com aproximadamente 1,6 GiB RAM disponível e 681 MiB de swap livre na última leitura, manter uma única carga EDA pesada. A ordem de aquisição do lock entre os processos já enfileirados depende do sistema operacional. Após os recibos, conferir conservação, proveniência e diagnóstico; executar bancada pública reduzida 8×8 TT e pilotos P5 pendentes quando o lock estiver livre. Liberty, qualificação elétrica dimensional, aceite coletivo e reprodução externa permanecem abertos. `signoff_achieved=false`.

Revalidação complementar: 14/14 testes P5 passaram. Os 12 hashes das views GDS/LEF/Verilog e os 12 vínculos aos recibos dos quatro pacotes conferem, totalizando 138.588 verificações comportamentais já registradas. Os seis preflights de controle foram validados também no ambiente EDA, com fechamento dos modelos PDK conferido. A bancada pública reduzida 8×8 TT passou a validação de manifesto, fixture diagnóstica e 319 hashes dos modelos PDK; permanece PREPARED.


### Handoff para nova sessão — 2026-11-30 02h25 (Manaus)

**Base Git conferida:** `integration/phase3-danilo-ss`, HEAD `ebf51d94ad3a565c082b4e1fdc0461f138784fea`, igual à referência upstream local. Os quatro commits abaixo foram efetivamente criados e constam do histórico. O status antes deste handoff apresentava apenas `build/phase6_public_pex_20261130/` como não rastreado. A consulta ao remoto não foi repetida.

| SHA | Entrega |
|---|---|
| 38fd10fd | Arcos de leitura CLK50, slew de DATA, testes e exportador P5 |
| 40632f0c | Patch Magic 8.3.703 de precisão da capacitância resistiva |
| 6ad5f83e | Exportação parametrizada dos candidatos e recibos de validação |
| ebf51d94 | Plano atualizado, prioridades e checkpoints de continuidade |

**Estado técnico:** quatro candidatos 4/8/16/32×8 GDS/LEF/Verilog PASS_CANDIDATE_VIEW_INTERFACE, DRC0/LVS único, 138.588 verificações comportamentais. Liberty 0/4; equivalência elétrica pendente nos manifestos. A 4×8 v6 passou PEX funcional TT/SS/FF (18/18 ciclos e 72/72 bits por corner). PEX pública 8×8 PASS estrutural; TT linha 7 expirou a 33,5111/90 ns, apenas idle 1/1. PEX16 inicial ERROR por uma divergência RC VDD/VSS, repetição com precisão ampliada aguardando. P5 permanece provisório: CLK50 1.123 observações, 819 com valor, 304 vazias, 14/14 testes; seis preflights de controle e 42 decks ADDR0 preparados. SNM clamped 8/32×8: 12/12 nominal, 960/960 TT mismatch, método pendente de aceite. P1 reprodução externa, P3 aceite coletivo, P5 e P6 abertos. `NOT_CHARACTERIZED`, `signoff_achieved=false`.

**Processos observados às 02h24:** PEX32 PID 207026/Magic 208052 (cerca de 1h44 de Magic, 74,9% CPU), em `build/phase6_public_pex_20261130/32x8_v1`, sem manifesto final; arquivo resistivo de 944 KiB. PEX16 precisão PID 214038 em `build/phase6_public_pex_20261130/16x8_precision`; probe 32 TT PID 208126; launcher 229815, runner 229825 para 16 SS seguido de 8 SS (sessão anterior 14772). Estes aguardavam o lock. RAM disponível 1,3 GiB, swap livre 556 MiB. Revalidar PIDs, logs, recibos, lock e recursos ao retomar: PIDs e disponibilidade podem mudar. Manter uma carga EDA pesada por vez; não remover lock nem duplicar tentativas. A ordem efetiva de aquisição do lock depende do sistema.

**Retomada:**
1. Ler este handoff e o topo de `docs/plano_finalizacao_proposta_20261129.md`, seguido dos checkpoints recentes em `memory/memory-ip/run_state.md` e `memory/pd/run_state.md`. Conferir checkout, processos e recibos atuais antes de executar.
2. Auditar PEX32 e PEX16 precisão, exigindo zero divergências RC nas tolerâncias existentes. Preservar artefatos intermediários e resultados concluídos; não versionar a PEX em execução.
3. Comparar 32 SS (DIAGNOSTIC_ONLY, auditor FAIL, Row N 24/64 liberações) com 32 TT, 16 SS e 8 SS. Decidir ECO com evidência, mantendo critérios originais. Repetir DRC/LVS/PEX e timing para identidades modificadas.
4. Executar bancada 8×8 TT reduzida de diagnóstico após lock livre; qualificar função pública original TT/SS/FF em cada dimensão. Usar os seis pilotos de controles e 42 decks ADDR0 para completar P5.
5. Fechar caracterização timing/potência/SNM 8×8 e 32×8, gerar quatro Liberty qualificadas e verificar parser/STA × SPICE, Icarus e coerência de views. Completar reprodução externa, aceite coletivo, manual, relatório e demonstração.
6. Atualizar plano após cada evidência. Marco M4 14/12/2026, entrega final 19/12/2026; escopo integral mantido, contingências dependem de aceite. Não repetir experimentos concluídos, preservar Fases 1/2 e alterações independentes. Usar paralelismo conforme recursos, inclusive máquinas independentes após validar PDK e hashes.

Os dados volumosos locais podem estar ignorados pelo Git; em outro host, restaurar artefatos conforme os manifestos e verificar SHA antes de simular. Os processos acima pertencem ao host atual. Nenhuma campanha nova foi iniciada neste handoff.

## Retomada da Fase 3 em 01/12/2026

Às 15h28 de Manaus o ngspice executava OEb/SS da 4×8 v6. Cinco controles aguardavam em fila serial. Consultar `build/phase3/p5_remaining_controls_queue_20261201.json` e os recibos de cada caso. PEX32 de novembro interrompida com SPICE RC vazio e sem manifesto. PEX8 estrutural, função pública de leitura/escrita em aberto. PEX16 de precisão sem novo recibo. O replay CLK50 reproduziu 1.123 observações, 819 com valor. SNM 8×8 e 32×8 conferida em célula extraída com terminais ideais. M3 em aberto, `NOT_CHARACTERIZED`. [Plano vigente e comandos](phase3_plano_fechamento_20261124.md)

### Revalidação de execução — 01/12/2026, 16h18 (Manaus)

Checkout confirmado em `integration/phase3-danilo-ss`, HEAD `ebf51d94ad3a565c082b4e1fdc0461f138784fea`, igual a `origin/integration/phase3-danilo-ss`. Alterações locais já existentes foram preservadas.

A fila real está em `WEb/TT` (`build/phase3/p5_control_isolated_20261128_v2/WEb/TT`): processo ngspice 17599 ativo, horizonte 166,95 ns, log avançou de 103,3 ns às 16h15 para 115,3 ns às 16h17. O controlador `p5_remaining_controls_queue_20261201.py` tem cinco casos: WEb TT/SS/FF e CSb TT/SS. O worker `p5_successor_jobs_20261201.py` aguarda o estado terminal da fila e o lock EDA; depois agenda reexportação de métricas, PEX 32×8 com Magic 8.3.703, diagnóstico 8×8 TT reduzido, quatro decks ADDR0 TT e diagnóstico 8×8 TT original/métricas. Não iniciar EDA concorrente nem duplicar esses destinos.

Recibos consultados nesta retomada: replay CLK50 M3 continua `PROVISIONAL`, 1.123 observações e 304 ausentes; piloto de leitura Liberty `EXPERIMENTAL_PILOT_NOT_QUALIFIED`; fixtures públicas 8×8 TT/TT linha 7/SS/FF seguem `PREPARED`. A extração de recuperação 8×8 tem `DIAGNOSTIC_ONLY`, não qualifica a função. Recursos observados: 5,0 GiB disponíveis e 2,1 GiB de swap em uso. P5 e P6 permanecem abertos; `NOT_CHARACTERIZED`, `signoff_achieved=false`.

Próximo passo ao retomar: conferir primeiro o status/recibo WEb TT e o estado da fila; deixar a sequência serial existente prosseguir. Só depois de a fila e o lock liberarem, auditar cada resultado sucessor, atualizar as métricas e selecionar o próximo gate ainda não tentado. Preservar os resultados e o plano corrente; não promover piloto a Liberty ou signoff.

### Resultado P5 — WEb/TT — 01/12/2026, 16h27 (Manaus)

`build/phase3/p5_control_isolated_20261128_v2/WEb/TT` concluiu com ngspice 44.2, returncode 0 e 10.192 amostras. Auditoria `PROVISIONAL`: tDIS 16/16 (máximo 769,985 ps), tEN 16/16 (máximo 1.868,697 ps), 319 hashes de modelos. SHA-256 conferidos diretamente: preflight `f64d602a…e89e`, waveform `289e9b09…03871` e log `ff828dca…fe60b`, todos iguais aos valores da auditoria. A fila serial avançou para WEb/SS (índice 2/5); o worker sucessor continua aguardando a fila e o lock. Nada disso altera `NOT_CHARACTERIZED` ou fecha P5.

### Resultado P5 — WEb/SS e execução WEb/FF — 01/12/2026, 16h52 (Manaus)

`build/phase3/p5_control_isolated_20261128_v2/WEb/SS` concluiu com returncode 0. SHA-256 do preflight, waveform e log conferem com a auditoria. tDIS: 16/16 bit-polaridades, máximo 1.074,202 ps. tEN: 0/16, sem valor medido; não classificar como aprovação nem falha elétrica. Auditoria `PROVISIONAL`, elétrica `NOT_CHARACTERIZED`. A fila está em WEb/FF, índice 3/5, com ngspice ativo e log chegando a aproximadamente 70 ns; próximo continuam CSb/TT e CSb/SS. O worker sucessor ainda aguarda a fila e o lock.

### Fila P5 concluída e PEX 32×8 em execução — 01/12/2026, 17h24 (Manaus)

A fila serial `p5_remaining_controls_queue_20261201.json` terminou `COMPLETE`. Cobertura resumida por caso: WEb/TT tDIS/tEN 16/16; WEb/SS 16/16 e 0/16; WEb/FF 16/16; CSb/TT 16/16; CSb/SS 16/16 e 0/16. Os pares indicam cobertura de tDIS/tEN nessa ordem; todas as auditorias são `PROVISIONAL`. O reexport `build/phase3/p5_metrics_pos_controles_20261201/` terminou com returncode 0, status `PROVISIONAL`.

O worker `p5_successor_jobs_20261201.py` está na etapa `pex32_precision`: `tools/phase6_public_pex.py` executa a PEX 32×8 em `build/phase6_public_pex_20261201/32x8_v2`, com Magic 8.3.703. Magic estava ativo no lock; ainda sem manifesto/recibo final da PEX. Próximo após essa etapa: diagnóstico 8×8 TT reduzido, quatro decks ADDR0 TT e bancada pública 8×8 TT original/métricas. Continuar sem executar carga EDA paralela ou duplicar destinos. P5/P6 permanecem abertos e `NOT_CHARACTERIZED`.
