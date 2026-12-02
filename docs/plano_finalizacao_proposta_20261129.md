# Plano de fechamento do Memory Compiler SRAM SKY130A até 19/12/2026

## Roteiro vigente — 02/12/2026, 14h33 (Manaus)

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


## Roteiro integrado histórico — 01/12/2026, 22h39 (Manaus)

O [roteiro de fechamento da Fase 3](phase3_plano_fechamento_20261124.md) reúne a sequência operacional vigente, os recibos e os critérios de saída das atividades 14–17. Marco 3 permanece aberto (`NOT_CHARACTERIZED`, `signoff_achieved=false`), com prazo original de 23/11 já transcorrido.

| Marco | Situação e próxima entrega |
|---|---|
| 3 — Caracterização | PEX estrutural 8×8 e 32×8 aprovada; 16×8 aguarda retry de precisão. Fixture reduzida 8×8 TT falhou na leitura; original 8×8 TT em execução. Quatro extremos ADDR0 TT auditados de 42 decks. P5 provisório (979/1.315 valores). Fechar função RC, timing, potência, SNM, Liberty e relatório. |
| 4 — Views (14/12) | Quatro candidatos com GDS/LEF/Verilog, DRC zero e LVS único; completar equivalência elétrica, caracterização e Liberty por configuração. |
| Entrega final (19/12) | Consolidar reprodução independente, manual, relatório e demonstração com resultados e limites verificados. |

Sequência imediata: concluir e auditar original 8×8 TT (job 7/8, observado em 43,7095/90 ns às 22h39); métricas condicionadas ao PASS. A fila complementar já aguarda, em ordem, diagnóstico 32×8 TT e retry PEX16. Depois, completar ADDR0, tEN SS e decoder, regressões elétricas TT/SS/FF e geração/validação de Liberty. Preservar filas e artefatos, serializar EDA pelo lock e auditar saídas, hashes e recibos. Os 50 MHz ensaiados na 4×8 correspondem a período de 20 ns nas condições registradas; a faixa de operação ainda requer caracterização. Os prazos da proposta permanecem como referência, sem novo compromisso de datas.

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


**Decisão proposta em 29/11.** Usar a 4×8 v6 como referência para fechar o método de caracterização. Em paralelo, levar o gerador físico a 8×8 e 32×8 desde já e reservar uma regressão própria para 16×8. A dependência que ameaça o prazo é a sequência **controle público e layout por profundidade → DRC/LVS → PEX funcional → caracterização → Liberty → reprodução**. Esperar o fim da caracterização da 4×8 para iniciar a expansão deixaria todas essas etapas para dezembro.

A referência de entrega é a proposta adaptada de 09/09, §§4–8. O Marco 3 venceu em 23/11. O Marco 4 pede, até **14/12**, quatro profundidades de largura 8, cada uma com GDSII, LEF, Verilog e Liberty simplificada, com DRC/LVS limpos. O relatório deve demonstrar acesso, potência dinâmica e estática e SNM com Monte Carlo de pelo menos 200 amostras para **8×8 e 32×8**, além dos três corners TT/SS/FF no escopo previsto. A proposta dispensa a varredura completa de tensão e temperatura. Manual, relatório e demonstração ao vivo vencem em **19/12**. [Especificação do projeto](../specs/technical_specification.md)

## Prioridade anterior de 01/12/2026 · histórico da Fase 3

O [plano da Fase 3](phase3_plano_fechamento_20261124.md) reúne o estado vigente das atividades 14–17, os responsáveis propostos e os critérios de saída. A 4×8 v6 fornece a referência funcional e o piloto de medição. A 8×8 precisa de regressão funcional na PEX pública e a 32×8 precisa concluir a extração antes da caracterização. O netlist RC 32×8 da tentativa de 30/11 está vazio. A 16×8 conserva uma divergência RC na primeira tentativa e o diretório de repetição esperado ainda está ausente. Os registros de fila e PIDs de novembro abaixo são históricos.

A campanha estatística existente já cobre 240 seeds de mismatch por modo e dimensão na célula central de 8×8 e 32×8. A próxima decisão é sobre a representatividade dos terminais ideais. As prioridades de cálculo são os controles e limites de setup/hold, a qualificação das macros públicas e suas medições de timing e potência. A entrega do Marco 3 segue pendente de relatório e Liberty gerada das medições. Os quatro pacotes do Marco 4 têm Liberty pendente.

## Posição histórica em 30/11

**Estado consolidado em 30/11, 02h19 (Manaus) — IN_PROGRESS.** Quatro candidatos físicos com GDS/LEF/Verilog e DRC/LVS aprovados. PEX pública 8×8 aprovada estruturalmente; primeira PEX 16×8 com erro de auditoria RC, repetição de precisão ampliada enfileirada; PEX 32×8 em execução. O caminho crítico passa pela auditoria PEX, diagnóstico e eventual ECO dos decoders, regressão funcional, caracterização, Liberty e reprodução independente. Os checkpoints históricos abaixo preservam a evolução das evidências.

| Atividades da proposta | Evidência disponível em 30/11 | Trabalho para encerrar |
|---|---|---|
| 1–4 · Ambiente e especificação | Toolchain documentado, especificação e Git em uso. A auditoria fornecida não encontrou registro dos tutoriais coletivos. | Localizar registro com a equipe ou declarar a lacuna histórica. Ratificar temperatura nominal, estratégia dos decoders e prioridade entre robustez, velocidade, potência e área. |
| 5–9 · Células | Seis famílias com esquemático, layout e DRC/LVS. O sense original apresentou quatro falhas extraídas a 5 mV. M1 atingido tecnicamente. | Preservar as seleções e registrar onde se aplica a margem observada. Revisar a utilização do sense nas novas dimensões. [Fechamento isolado](phase1_final_isolated_20261111.md) |
| 10–13 · Gerador inicial | M2 atingido tecnicamente em 11/11. Macro 4×8 de abutment direto, 32 bitcells, 540 × 380 µm, DRC zero, LVS aprovado e 1.740 verificações elétricas nominais. Uso inicial de placeholders sem comprovação na auditoria. | Preservar a referência da Fase 2 e a ressalva histórica. Reutilizar posicionamento e conectividade ao parametrizar as profundidades. [Fechamento da Fase 2](phase2_closure_20261111.md) |
| 14–17 · Caracterização e Liberty | Na geometria v6 4×8, três StrongARM nos bits 3, 6 e 7 e cinco senses originais. DRC/LVS/PEX e 18/18 operações com 72/72 bits lidos em cada corner. P0 concluído, P1 verificado localmente, P2/P4 fechados tecnicamente e P3 aguarda aceite coletivo. P5 permanece provisório: exportação CLK50 com 1.123 observações (819 com valor), 14/14 testes do exportador aprovados; seis preflights de controle e 42 decks ADDR0 preparados. | Aprovar o domínio, executar arcos e constraints, consolidar potência e SNM, gerar e validar Liberty. P1 ainda depende de distribuição e reprodução por outra pessoa. [Fechamento físico](phase3_p4_validacao_pex_v6_20261125.md) · [Checkpoint P5](phase3_plano_fechamento_20261124.md) |
| 18–20 · Views e quatro configurações | Quatro pacotes GDS/LEF/Verilog com interface aprovada, DRC zero e LVS único; 138.588 verificações digitais; 12/12 hashes das views e 12/12 vínculos a recibos conferidos. | Concluir PEX pública e equivalência funcional, caracterização e Liberty por dimensão. |
| 21–22 · Entrega acadêmica | Especificações, guias, relatórios, apresentações intermediárias e evidências. | Unificar manual e resultados da versão entregue, ensaiar a geração ao vivo e disponibilizar release reproduzível. [Guia de reprodução anterior](phase2_reproduction_guide.md) |

| Macro | Verificação do modelo digital | Circuito e evidência elétrica | Pacote candidato e pendências |
|---|---:|---|---|
| 4×8 | 15.619 | v6 híbrida: PEX funcional TT/SS/FF, 18/18 ciclos e 72/72 bits por corner. | GDS/LEF/Verilog PASS, DRC0/LVS único (1.785 MOS). P5 e Liberty pendentes. |
| 8×8 | 19.187 | PEX pública PASS_PUBLIC_RC_STRUCTURE (2.103 MOS, 21.365 R, 14.993 C; 6.381 pares RC, zero divergências). TT linha 7 expirou em 33,5111/90 ns; idle 1/1 PASS. Decoder PDN TT/FF PASS_EXPLORATORY, SS FAIL. | GDS/LEF/Verilog PASS, DRC0/LVS único. Bancada reduzida TT PREPARED, manifesto e 319 hashes PDK verificados; diagnóstico somente. Escrita/leitura, corners e Liberty pendentes. |
| 16×8 | 30.931 | Primeira PEX ERROR (2.661 MOS, 25.076 R, 18.763 C, 18 portas; 8.599 pares, uma divergência VDD/VSS: 23.612,99361 versus 23.613,3 fF). Repetição com precisão ampliada enfileirada. Decoder PDN TT/FF PASS_EXPLORATORY, SS FAIL; probe SS enfileirado. | GDS/LEF/Verilog PASS, DRC0/LVS único (2.661 MOS). Função e Liberty pendentes. |
| 32×8 | 72.851 | PEX pública ativa, sem manifesto final. Decoder PDN TT/SS FAIL, FF PASS_EXPLORATORY. Probe SS DIAGNOSTIC_ONLY: 12.755 amostras, repeat FAIL no platô de endereço 0, recuperação Row N com 24/64 cruzamentos na janela original; probe TT enfileirado. | GDS/LEF/Verilog PASS, DRC0/LVS único (3.759 MOS). PEX, função e Liberty pendentes. |

Os harnesses ideais são evidência histórica. Os candidatos públicos já integram captura de endereço, controle de ciclo, DATA tri-state e sense híbrido. Os quatro manifestos em `build/phase6_candidate_package_20261129/` registram PASS_CANDIDATE_VIEW_INTERFACE, electrical_equivalence PENDING_QUALIFICATION, Liberty PENDING_CHARACTERIZATION e signoff_achieved=false. A equipe ainda precisa validar carga e margens dos senses por dimensão. [Circuito e fixtures dimensionais](phase6_decoder_checkpoint_20261127.md)

## Como integrar o trabalho existente

Base histórica de planejamento conferida com GitHub em 29/11, com **21 heads publicados**. O checkout estava limpo em `5484854fc33ccf823f3619f5ace74a5dad0871df`, sincronizado com `origin/integration/phase3-danilo-ss`. São 76 commits exclusivos dessa integração frente a `develop` (`eb9217ee`) e zero do lado de `develop`. `main` está em `edeeb0b6`. O alcance dos commits foi verificado por ancestralidade. Aprovação e testes de cada PR precisam ser conferidos na revisão. [Fluxo Git do projeto](../GITFLOW.md)

| Trabalho publicado | Relação com o candidato e encaminhamento |
|---|---|
| [PR #7 · seis células](https://github.com/leofernandesc/Open-source-sram-memory-compiler/pull/7) | Aberto, de `integration/phase1-six-cells` (`a27dd1e5`) para `develop`. A ponta já é ancestral de `5484854f`. Revisar o manifesto selecionado e integrar a Fase 1 primeiro. |
| [PR #8 · primeira macro](https://github.com/leofernandesc/Open-source-sram-memory-compiler/pull/8) | Rascunho, de `integration/phase2-4x8` (`3d148806`) para `integration/phase1-six-cells`. Após #7, alinhar a base com `develop`, conferir o diff e completar a revisão. O fechamento por abutment em `release/phase2-acceptance-20261111` (`89901e7e`) é posterior à ponta do #8 e já integra o candidato. Incluir esse delta em revisão própria. |
| [PR #9 · experimento Monte Carlo](https://github.com/leofernandesc/Open-source-sram-memory-compiler/pull/9) | Aberto para `develop`, `feature/mc-inverter-exp` (`66fe035e`), de Ícaro. Mede inversor. Revisar como contribuição metodológica independente. Para SNM da SRAM, usar VTCs, geometria, seeds e resultados da bitcell. |
| Infraestrutura, digital e abutment | As pontas `feature/phase3-infra-leonardo` (`8e1d961d`), `feature/phase2-digital` e `feature/phase2-direct-abutment` já estão no histórico do candidato. Reutilizar os scripts e atribuir revisões aos autores. |
| RC e timing de Danilo | `feature/phase3-rc-timing-danilo` (`42f0b512`) diverge da integração em 11 commits exclusivos da feature e 41 da integração. Comparar extração, correções e relatórios com a reconstrução v6. Registrar para cada delta relevante se foi incorporado, substituído ou se ainda precisa de PR. |
| Folhas e análises paralelas | `feature/peripherals`, `investigation/sense-pex-small-signal` e `verification/phase1-final-isolated` são ancestrais. Há commits exclusivos em `feature/bitcell`, `feature/sense-precharge`, `feature/sense_amp`, `analysis/phase3-bitline-differential-20261111` e nas duas `review/*`. Pedir aos autores que identifiquem dados ou correções ainda aplicáveis e vincular a decisão ao PR da frente. |

**Trabalho novo.** Combinar com cada autor o SHA-base e o que ainda está apenas no checkout pessoal. Usar branches curtas por entrega para P5, gerador físico e exportação, a partir da base comum que contém a v6. Revisar os deltas em uma integração temporária enquanto #7/#8 avançam. Na passagem para `develop`, comparar o diff acumulado desde o último marco aceito, preservar a história compartilhada e rodar a regressão na árvore resultante. Após reprodução, propor PR de `develop` para `main` e tag no SHA aceito. Cada PR deve apontar configuração, SHA do código, identidade física, comando, resultado e localização recuperável dos artefatos grandes.

**Checkout local em 30/11, 02h19:** branch `integration/phase3-danilo-ss`, HEAD `9c7820a048fb5922fb36e6f245ecd2b0ba7c329e`, oito commits à frente da referência upstream local e alterações locais presentes. A publicação das alterações atuais não foi verificada.

## Frentes, responsáveis propostos e critérios de conclusão

A distribuição aproveita a divisão registrada em novembro. Os nomes são encaminhamentos para a equipe confirmar. As datas abaixo são alvos de planejamento condicionados ao tempo medido das campanhas. [Divisão de trabalho registrada](phase3_plan_to_20261123.md)

| Frente | Quem conduz e quem revisa | Próxima ação e critério de conclusão |
|---|---|---|
| Decisões de projeto e preservação | Equipe e orientador. Danilo reúne a evidência física. | Registrar v6, estratégia dos decoders maiores, VDD/temperatura, slew, carga, período, pinos, bordas, polaridades, janelas, critérios de passe e tolerância SPICE × Liberty. Preservação P6 concluída localmente com 11/11 hashes e README atualizado; manter a cópia auditada. Aceite com decisão datada, matriz de medições e 11/11 hashes da cópia. |
| P5 · Timing e potência | Danilo conduz. André revisa leitura e controle do barramento. | Rodar diagnóstico OEb/SS com janela estendida, depois WEb isolado TT/SS/FF e CSb TT/SS. Registrar tDIS e tEN por sentido, bit e condição, incluindo ausências de transição. Voltar ao período aprovado para obter limites publicáveis. Executar extremos dos 42 decks ADDR0, localizar pares PASS/FAIL, refinar a fronteira e expandir a endereços, DATA de escrita e controles aplicáveis. Varrer slew/carga acordados. Revisar energia de leitura/escrita e as janelas de idle e estática. Concluir com matriz do domínio coberta, unidades e traço até PEX/onda. |
| P5 · SNM | Ícaro conduz. Danilo revisa geometria e André revisa condições de leitura. | Validar com o orientador o método Hold/Read com MOS extraídos e terminais ideais. O piloto 4×8 já tem 240 amostras válidas por modo em TT com mismatch e nominal TT/SS/FF. Para 8×8/32×8 a célula central extraída clamped tem 12/12 pontos nominais e 960/960 resultados TT mismatch (240 seeds por modo/dimensão). Aceite metodológico ainda pendente. Documentar representatividade e selecionar a célula e as condições a partir da PEX de cada macro exigida. Entregar, para 8×8 e 32×8, curvas, distribuição, seeds, corner, tentativas e falhas, com N≥200 e método aprovado. |
| P6/D1 · Circuito e layout | Leonardo conduz a parametrização. André conduz a revisão elétrica da periferia. Danilo apoia PEX e validação física. | Quatro candidatos DRC/LVS e interfaces concluídos. Auditar a PEX32 e a repetição PEX16 após emissão dos recibos. Comparar o probe 32 SS com 32 TT, 16 SS e 8 SS enfileirados; decidir ECO do decoder com base nas ondas e nas janelas originais. Repetir DRC/LVS/PEX/LEF e integração para cada identidade alterada. Executar diagnóstico RC reduzido 8×8 e regressões públicas TT/SS/FF com escrita, leitura, idle, seleção e Hi-Z. |
| Exportação e Liberty | Leonardo conduz. Ícaro confere as tabelas e Danilo compara com SPICE. | Preparar já a interface Python de geração por profundidade. Gerar GDSII, LEF, módulo Verilog e Liberty por corner com nomes, buses, direções e alimentação coerentes. Aceitar apenas medições qualificadas da identidade física correspondente. Conferir unidades, bordas, polaridades, condições de tri-state e tabelas de constraints/potência. Carregar a biblioteca em STA e comparar os arcos com pontos SPICE de referência dentro da tolerância acordada. Validar com Icarus o Verilog efetivamente exportado. |
| Reprodução e entrega acadêmica | Um integrante diferente do autor reproduz cada frente. Equipe apresenta. | Em checkout limpo, restaurar arquivos grandes por manifesto, executar o gerador e reproduzir as verificações selecionadas com PDK e ferramentas identificados. Registrar SHA, comandos, duração, resultados, divergências e sua resolução. Entregar relatório por dimensão/corner, manual desde instalação até as quatro views e demonstração ao vivo. |

O CSV CLK50 em `build/phase3/p5_metrics_export_20261130_clk50/metrics.csv` tem **1.123 observações, 819 com valor e 304 sem valor**. As 304 incluem 144 sem transição (72 de atraso e 72 de slew), 144 tEN de CSb TT/SS e 16 tEN de OEb SS. WEb e constraints aguardam execução e ficam fora desse denominador. SHA-256 do CSV: `f1a68e2f82efc83ce75f1c6ccf2abe317a3ccfa8c9a73479983b2216f5b9728a`. O tACCESS máximo público CLK50 é 10,627/10,926/10,465 ns em TT/SS/FF a 1,8 V, 27 °C, rampa CLK de 50 ps trilho a trilho (30 ps entre 20% e 80%) e carga de 10 fF/bit. Seis preflights de controles estão PREPARED, com seis hashes por caso e modelo PDK conferidos, sem tentativa de simulação. ADDR0 baseline PASS e 42 decks preparados, ainda pendentes de execução. Os 14/14 testes P5, py_compile e git diff --check foram aprovados no checkpoint. O manifesto continua em `PROVISIONAL`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. [Leitura CLK50 v6](phase3_p5_leitura_clk50_v6_20261130.md)

A colisão histórica do inventário P6 foi corrigida na cópia `build/phase6_area_p6_20261129/baseline/`; 11/11 hashes conferem e o README registra P4. Preservar a cópia e os limites de P5.

## Ordem operacional e critérios de avanço — 30/11

| Prioridade | Ação e evidência necessária para avançar |
|---|---|
| 1 · PEX pública | Concluir a extração 32×8 e a repetição 16×8 com precisão ampliada; auditar manifestos, identidade física, conectividade e RC, exigindo zero divergências nas tolerâncias vigentes. |
| 2 · Decoders | Comparar os probes 32 SS (diagnóstico disponível), 32 TT, 16 SS e 8 SS. Definir eventual ECO com base nas ondas; repetir as verificações DRC/LVS/PEX e timing nas janelas originais. |
| 3 · Função pública | Executar a bancada reduzida 8×8 TT para diagnosticar nós flutuantes. Qualificar escrita, leitura, idle, seleção e Hi-Z em PEX pública auditada, TT/SS/FF, para cada profundidade; a bancada reduzida tem finalidade diagnóstica. |
| 4 · P5 | Executar os seis pilotos de controles e os 42 decks ADDR0, refinar as fronteiras e ampliar a matriz para endereços, DATA e controles. Completar slew/carga e potência no domínio aprovado. |
| 5 · Caracterização dimensional | Medir timing, potência dinâmica/estática e SNM de 8×8/32×8, TT/SS/FF conforme escopo, com N≥200 no Monte Carlo previsto, método e domínio aceitos. Resultados de células centrais clamped são evidência preliminar; documentar a representatividade. |
| 6 · Liberty | Completar as quatro bibliotecas simplificadas com medições qualificadas por identidade física. Validar parser, STA × SPICE, Verilog exportado no Icarus e coerência GDS/LEF/Verilog/Liberty. |
| 7 · Aceite e entrega | Fechar P1 com reprodução externa, P3 com aceite coletivo, P5/P6 com evidências completas. Consolidar manual, relatório, demonstração, matriz por dimensão/corner, SHA e manifestos. |

**Recursos e fila em 30/11, 02h19 (Manaus).** PEX32 em execução (PID 207026, Magic 208052, cerca de 1h39 de execução do filho, 74,6% de CPU acumulada); PEX16 de precisão e probes 32 TT e 16 SS aguardam o lock, com 8 SS previsto após 16 SS no mesmo launcher. A ordem de aquisição do lock é indeterminada. O host tem 16 CPUs, cerca de 995 MiB de RAM disponível e 721 MiB de swap livre. Manter uma carga EDA pesada por vez nesse host, sem remover o lock ou duplicar processos. Atividades leves de documentação, revisão e exportação podem prosseguir; usar máquinas independentes para campanhas paralelas após validar PDK, versões e hashes.

## Calendário e decisões de contingência

| Data-alvo | Entrega observável | Decisão com base na evidência |
|---|---|---|
| 29–30/11 | Confirmar responsáveis, branches e trabalho local. Revisar v6, domínio, SNM e estratégia dimensional. Corrigir inventário e abrir as revisões em sequência. | Medir tempo por deck, RAM, espaço para ondas, máquinas e horas disponíveis. Estimar cada lote como nº de pontos × tempo medido ÷ executores independentes, com reserva para falhas. Começar com um PEX por vez no host do checkpoint. Distribuir lotes em outras máquinas após conferir hashes. |
| 01–04/12 | Auditar PEX32 e repetição PEX16 conforme os recibos; concluir os probes de decoder e o diagnóstico reduzido 8×8. Executar os seis pilotos P5 e iniciar as fronteiras dos 42 decks ADDR0, respeitando os recursos medidos. | **04/12:** reestimar horas de ECO, extração, função e caracterização até 14/12. Se o prazo for insuficiente, apresentar ao orientador a contingência dimensional prevista e seu impacto. Qualquer corte exige aceite registrado. |
| 05–09/12 | ECO do decoder quando sustentado por evidência, com regressão física; PEX e função das macros maiores avançadas, caracterização iniciada e primeira Liberty 4×8 comparada com SPICE. | **09/12:** reavaliar horas por dimensão/corner. Submeter eventual contingência TT à equipe se necessária; registrar risco de entrega parcial se a função continuar inconclusiva. |
| 10–14/12 | Fechar DRC/LVS, PEX e função; entregar GDSII, LEF, Verilog e Liberty simplificada para as quatro profundidades. Revisar timing, potência e SNM de 8×8/32×8, TT/SS/FF conforme escopo e Monte Carlo N≥200. Executar a matriz final de views. | **14/12, M4:** comparar cada pacote com os critérios do PDF. Declarar escopo integral, contingência aprovada ou entrega parcial, identificando cada lacuna. Gerador funcional e DRC/LVS limpos permanecem obrigatórios nos dois cortes. |
| 15–19/12 | 15–16 reprodução em segundo ambiente e correções. 17 relatório/manual e ensaio ao vivo. 18 revisão do candidato e preparação da release. 19 demonstração com geração por parâmetro e consulta aos resultados elétricos. | Encerrar com SHA da versão apresentada, pacotes e hashes acessíveis à equipe, tabela do escopo cumprido e aceite registrado. Reservar cópia dos resultados demorados para consulta durante a demonstração. |

**Critério final.** Outra pessoa deve conseguir escolher a profundidade, executar o gerador a partir da versão entregue e localizar as quatro views coerentes e seus relatórios. A tabela de entrega deve ter uma linha por dimensão e corner, com DRC, LVS, identidade PEX, regressão funcional, origem das medições, validação da Liberty e caminho do pacote. Para 8×8 e 32×8, incluir timing, potência e SNM medidos. Uma célula sem resultado recebe estado e motivo explícitos. Até a deliberação da equipe, o compromisso continua sendo o escopo integral da proposta.

**Limite desta revisão.** Foram confrontados o PDF, a auditoria fornecida, os documentos e logs do checkout, a identidade dos manifestos, as referências Git e os PRs abertos. Os resultados físicos e elétricos citados são os registrados nos artefatos existentes; os processos e recursos do host foram reconferidos em 30/11 às 02h19. Os prazos são alvos condicionados ao progresso e à capacidade disponível. Não houve reexecução das campanhas EDA, alteração de branches da equipe ou aprovação de arquitetura, cronograma e contingências.

## Execução local — 29/11/2026, 11h52 (Manaus)

Base de trabalho `5484854fc33ccf823f3619f5ace74a5dad0871df`, integração local, sem aprovação coletiva registrada. O diagnóstico acima permanece como histórico; as seguintes entregas avançaram desde a revisão.

| Frente | Evidência nova | Situação |
|---|---|---|
| Preservação P6 | `build/phase6_area_p6_20261129/baseline/`, 11/11 cópias verificadas, `pex_manifest.json` separado do inventário (SHA256 do inventário `185b6e9dc2fac57889fbae369f4b438da88acced45f3951ee94e211a482a27f1`). README atualizado. | Concluído localmente |
| Decoder 16×8 | `build/phase6_decoder_20261129/16x8/{TT,SS,FF}/audit.json`, seleção 16/16 em cada corner, sem sobreposição; regressão Icarus 8/16/32 PASS. | PASS exploratório isolado |
| Estrutura 16×8 | `build/phase6_harness_20261129/16x8/`, 128 bitcells, 16 drivers/qualificadores, oito canais; fixture ideal TT preparada. | Estrutura PASS; função pendente |
| Verilog | `build/phase6_verilog_20261129/{4x8,8x8,16x8,32x8}/manifest.json`, 15.619/19.187/30.931/72.851 verificações no módulo efetivamente exportado, total 138.588. | PASS comportamental; vínculo físico e Liberty pendentes |
| Interface pública | `build/phase6_public_20261129/{8x8,16x8,32x8}/`, esquemáticos com controle v6, captura de endereço, decoder dimensional e DATA tri-state; 64/128/256 bitcells. | PASS estrutural; função elétrica e físico pendentes |
| Simulação pública | `build/phase6_public_fixture_20261129/`, TT parcial 8×8 (linhas 0/7, 12 ciclos, 250 ns) e TT completo 8/16/32 (36/68/132 ciclos) preparados. Parcial em execução serial, PID 54408, 4min22s, RSS 1,82 GB, log ainda vazio às 11h52. | Resultado pendente; não inferir sucesso |
| P5 | OEb SS janela longa preparado em `build/phase3/p5_control_long_probe_20261129/OEb/SS`. | Aguardando execução serial; demais pendências P5 preservadas |

A escolha inicial da periferia híbrida v6 nas dimensões maiores é experimental e requer validação por carga e revisão coletiva. As quatro views completas continuam pendentes. Próximo passo físico é qualificar a matriz de armazenamento por dimensão com o tile selecionado, incluindo DRC/LVS após reimportação GDS, antes de integrar e verificar a periferia. Com cerca de 1 GiB de RAM disponível e 497 MiB de swap livre durante o ensaio, manter cargas EDA pesadas em série.

### Matrizes físicas e diagnóstico público — 12h00

O ensaio público parcial 8×8 TT encerrou com código 124 (timeout configurado 600 s), último progresso 39,0702 ns de 250 ns, sem waveform. Recibo em `build/phase6_public_fixture_20261129/8x8/TT_subset/receipt.json`. Função pública continua INCONCLUSIVA; não é uma falha funcional observada.

O gerador `tools/phase6_array_physical.py` reaproveita a bitcell 6T qualificada e verifica Magic/Netgen na geometria nativa e após reimportação do GDS. A primeira tentativa 8×8 teve DRC zero e falhou no parser que lia apenas a primeira linha da declaração SPICE; corrigida a leitura de linhas de continuação em `tools/run_direct_abutment.py` e preservada a tentativa original.

| Matriz de armazenamento | GDS (µm) | MOS / nós de armazenamento | DRC nativo / stream | LVS nativo / stream | Contatos entre tiles |
|---|---:|---:|---|---|---:|
| 8×8 | 138 × 112 | 384 / 128 | 0 / 0 | Único / único | 392 |
| 16×8 | 138 × 224 | 768 / 256 | 0 / 0 | Único / único | 816 |
| 32×8 | 138 × 448 | 1536 / 512 | 0 / 0 | Único / único | 1664 |

Evidência: `build/phase6_array_physical_20261129/{8x8_v2,16x8,32x8}/` (recibos nativo e stream, GDS, netlists e LVS). GDS SHA256 respectivamente `934380bfe3efbeb8711fe6e85c2b161a588fb1c18f364cd97f172ec26917c158`, `d6038ce1f257472e63897dc57eb8efafdd10b35afeb5a2bc575499cb53e51a2a`, `302524f2e318c1c7a785fc3de59a84449662e38e47dee14a58d36d6a836c415f`. O escopo é exclusivamente a matriz de armazenamento com WL/BL/BLB e alimentação. Integração de decoder, drivers, sense, captura e controle, PEX da macro pública e caracterização continuam abertas.

### Extração RC das matrizes — 14h53

As três matrizes passaram pela extração distribuída com os terminais de alimentação conectados, mas a auditoria de conservação de capacitâncias ficou em ERROR: 25 pares em 8×8, 33 em 16×8 e 49 em 32×8, inclusive após recuperar valores subatto omitidos. Em 8×8 as diferenças são entre VSS e os sinais públicos WL/BL/BLB/VDD. A causa ainda está sob investigação; a tolerância original foi mantida. Recibos, netlists e auditorias CSV em `build/phase6_array_pex_20261129/{8x8,16x8,32x8}/`. A extração não está qualificada e não deve alimentar tabelas Liberty.

### Correção da extração RC e SNM nominal — 29/11

O diagnóstico reproduziu o defeito de dupla contagem de capacitância do Magic 8.3.613 documentado em `docs/phase3_danilo_rc_timing_progress_20261115.md`. Reutilizada a instalação local Magic 8.3.703 previamente auditada. Em 8×8 restou uma diferença exclusivamente de arredondamento de saída: VDD–VSS 297,00528 fF no RC contra 297,01 fF no C-only; a tabela nativa `.ext` registra 297006 aF (297,006 fF). A restauração do literal C-only a partir dessa fonte, condicionada à resolução decimal do cartão e ausência de acoplamento explícito, reconciliou o par sem alterar os resistores, as capacitâncias RC ou as tolerâncias. Os resultados antigos permanecem preservados.

| Matriz | MOS | R | C | Pares auditados | Divergências finais |
|---|---:|---:|---:|---:|---:|
| 8×8 | 384 | 2.030 | 1.679 | 1.169 | 0 |
| 16×8 | 768 | 3.978 | 3.380 | 2.329 | 0 |
| 32×8 | 1.536 | 8.660 | 7.430 | 4.649 | 0 |

Recibos `build/phase6_array_pex_703_precision_20261129/{8x8,16x8,32x8}/manifest.json` com PASS_ARRAY_RC_STRUCTURE, trilhos sem curto e conectividade de todos os terminais esperados. A distribuição espacial de RC, o desempenho elétrico e a integração física da macro pública permanecem em aberto. A regressão `tools/sram-eda python3 -m unittest discover -s tests -p 'test_phase3_rc*.py' -q` passou 62/62 antes da alteração local de precisão.

`tools/phase6_array_snm.py` seleciona a célula central (linha 4/16, bit 4, índices zero-based), valida os 6 MOS pela conectividade e dimensões independentes do GDS reimportado e preserva os parâmetros extraídos. SNM nominal clamped 8×8 e 32×8: 12/12 medições válidas, ambas 690,561/708,021/670,959 mV (Hold TT/SS/FF) e 414,349/432,427/389,089 mV (Read TT/SS/FF), 1,8 V e 27 °C. Os valores coincidem para as duas células de geometria idêntica. Campanha TT mismatch pré-declarada de 240 seeds/modo/dimensão em andamento, saída `build/phase6_array_snm_20261129/`. Método local com terminais ideais, sem qualificação da macro completa.

### Integração de drivers, periféricos de coluna e Monte Carlo — 29/11

Os três arrays com drivers de WL passaram no DRC integral nativo e reimportado (zero violações) e no LVS único com dimensões W/L e terminais de corpo. A auditoria independente reconstruiu os dois estágios de cada driver e sua ligação aos 16 MOS de acesso da linha. Totais 416/832/1664 MOS para 8/16/32×8. Recibos em `build/phase6_array_row_drivers_20261129/`. Regressão RC atualizada: 67/67 testes, incluindo os cinco testes de recuperação de precisão e unicidade.

O arquivo de evidências externo `../phase3_evidence_20261124/manifest.json` permitiu recuperar oito entradas da geometria v6. Todas as oito cópias foram conferidas por tamanho e SHA256; inventário em `build/phase6_fabric_inputs_20261129/manifest.json` (SHA256 `5604d173a0344fdbe4f20f9335717538f5e4982ece421809252ec281e9a2e5fb`). O gerador `tools/phase6_column_fabric.py` integra as matrizes dimensionadas e os drivers às colunas v6 com oito precharges, oito write drivers, cinco senses originais, três StrongARM e seis buffers com seus taps. A referência independente é a expansão transistor a transistor de `leaf_fabric` do circuito público, excluindo apenas a instância do decoder. A primeira tentativa foi preservada; a versão 8×8_v2 remove chamadas de posicionamento residuais da geometria anterior. O verificador `tools/phase6_column_fabric_stream.py` confere todas as posições e transformações de instâncias, os pinos, DRC e LVS após reimportação.

| Fabric com entradas ROW externas | Bbox (µm) | MOS | DRC nativo / stream | LVS nativo / stream | GDS SHA256 |
|---|---:|---:|---|---|---|
| 8×8 | 367,5 × 340 | 612 | 0 / 0 | Único / único | `d0b1c3a49085d89c13f90d0eb86c82d414c6001f1a436d025a0b515572402bbe` |
| 16×8 | 367,5 × 540 | 1028 | 0 / 0 | Único / único | `feb011e21689d32be8a0ad94344e5f1f99211ec663ce775c6f95c448ee9bbda9` |
| 32×8 | 367,5 × 940 | 1860 | 0 / 0 | Único / único | `1120aee6d999c9590b0dce1f70bc34055757d9473a179613c51321a8838885d6` |

Artefatos `build/phase6_column_fabric_20261129/{8x8_v2,16x8,32x8}` e respectivos diretórios `_stream` (8×8 em `8x8_stream`). Os hashes de todos os artefatos listados nos seis recibos foram reconferidos. O fabric ainda recebe ROW, PRECH, SCLK, WE e dados diretamente. Falta implementar o decoder físico e integrar o controle público, PEX, regressão funcional e LEF/Liberty coerentes da macro completa.

Monte Carlo TT mismatch (1,8 V, 27 °C) concluído nas células centrais extraídas de 8×8 e 32×8: 960/960 medições válidas, seeds 20001–20240 para cada dimensão e modo, nenhum SNM nulo, todos os hashes dos decks, logs e VTC conferidos. Resultados em mV:

| Dimensão | Modo | N | Média | Desvio amostral | Mínimo | Máximo |
|---|---|---:|---:|---:|---:|---:|
| 8×8 | Hold | 240 | 682,294 | 8,598 | 655,367 | 700,845 |
| 8×8 | Read | 240 | 403,263 | 11,369 | 364,359 | 432,459 |
| 32×8 | Hold | 240 | 682,062 | 8,726 | 649,719 | 700,559 |
| 32×8 | Read | 240 | 402,489 | 11,356 | 372,709 | 427,442 |

Recibos e estatísticas em `build/phase6_array_snm_20261129/{8x8,32x8}/mismatch/`. A campanha excede as 200 amostras por modo, mas representa a célula local com terminais clamped, sem demonstração de rendimento da macro nem qualificação elétrica distribuída. A condição de contingência e o escopo da proposta permanecem inalterados.

### Decoder físico dimensionado — 29/11

Os cinco dispositivos exatos NMOS W=1/2/3/4 µm e PMOS W=2 µm, L=0,15 µm, passaram individualmente em DRC integral e LVS único, incluindo os quatro terminais. Em `build/phase6_decoder_devices_20261129/v2`, o DRC era zero, mas o corpo não estava conectado; a versão v3 usa o parâmetro `viagb 100` do gerador SKY130A para contato no guard ring. As tentativas anteriores foram preservadas.

O piloto `tools/phase6_decoder_physical.py` integra o predecoder inferior de 33 MOS e a lógica superior transistor a transistor da referência elétrica. A tentativa 8×8_v1 revelou espaçamento/área mínimos em M5; a v2 corrigiu DRC, mas a célula congelada da Fase 1 tinha 29 MOS, quatro keepers a menos que a referência. A entrada correta de v6 foi recuperada do inventário externo `../phase3_evidence_20261124/manifest.json`, com 145896 bytes e SHA256 `7073e936176c2e0f887bee8b41dce13621860a23b3da937d9dcf61d0f858eb38`; cópia e recibo em `build/phase6_decoder_inputs_20261129/`. A versão v3 usa essa geometria sem alterar a Fase 1. O verificador `tools/phase6_decoder_physical_stream.py` confere instâncias, coordenadas, DRC integral, portas e LVS após reimportar GDS.

| Decoder | MOS | DRC nativo / stream | LVS nativo / stream | Bbox (µm) | SHA256 GDS |
|---|---:|---|---|---|---|
| 8×8 | 95 | 0 / 0 | Único / único | 878,2 × 204,74 | `4b24316a5b6f625b437ea75516ff1395522b10be02292ad440ccf0a7fdf859fd` |
| 16×8 | 165 | 0 / 0 | Único / único | 1718,2 × 348,74 | `ea3f12c8d16785cf9bbfe79eaf752a408b88cba2509b34c7f74a322ef991ae45` |
| 32×8 | 311 | 0 / 0 | Único / único | 3470,2 × 644,74 | `6697641883def90026ca4c36690f9da72a6aba3b17e33552f5ec6182825fe8aa` |

Recibos em `build/phase6_decoder_physical_20261129/{8x8_v3,16x8,32x8,8x8_stream,16x8_stream,32x8_stream}/`; todos os 51 hashes de artefatos conferidos. A geometria é um piloto de conectividade com barramentos M5 horizontais e escapes M4 verticais. A área e o comprimento dos barramentos exigem otimização e extração RC antes da qualificação elétrica. Integração ao fabric, controle público, PEX, timing e Liberty ainda pendentes.

### Decoder compacto, PEX e integração do controle público em 29/11

O layout agrupa inversores de endereço, seleção de grupos e estágios finais por linha. As saídas DEC ficam espaçadas de 25 µm, o mesmo passo dos drivers de WL. A referência elétrica dos transistores é a mesma do piloto em fila. Magic e Netgen confirmaram DRC integral zero e LVS único com W/L e terminais nas três dimensões, antes e depois da reimportação do GDS. O teste de stream conferiu os tipos, as quantidades e a posição de cada instância.

| Decoder | MOS | Bbox compacto (µm) | Redução de área da bbox frente ao piloto | Pares de C auditados | Soma de C entre redes distintas (fF) |
|---|---:|---|---:|---:|---:|
| 8 linhas | 95 | 152,30 × 332,08 | 71,87% | 309 | 1.047,82 |
| 16 linhas | 165 | 158,70 × 607,08 | 83,92% | 510 | 2.018,25 |
| 32 linhas | 311 | 168,30 × 1.132,08 | 91,48% | 970 | 4.277,51 |

A área é a do decoder isolado. Na extração distribuída dos compactos com Magic 8.3.703, os 1.789 pares de capacitância conferiram com a exportação C-only e as duas alimentações alcançaram a quantidade de terminais prevista no esquema. No original de 8 linhas a soma foi 2.359,91 fF com 403 pares aprovados. A reextração dos originais de 16 e 32 linhas deixou respectivamente 3 e 25 divergências após as recuperações de precisão admitidas pelo projeto. Os recibos dessas duas referências continuam em ERROR.

O ensaio de PCLK usou RC do GDS, alimentação de 1,8 V, 27 °C, endereço sequencial, ciclo de 8 ns e 10 fF por DEC. A tabela registra o maior atraso de subida/descida medido a 50% nas ondas aprovadas. O verificador exige pré-carga, seleção exclusiva, níveis de platô e cruzamentos dentro das janelas da bancada.

| Decoder compacto | TT (ns) | SS | FF (ns) |
|---|---|---|---|
| 8 linhas | 0,686 / 0,611 | FAIL na descida de DEC7 | 0,543 / 0,476 |
| 16 linhas | 0,897 / 0,737 | FAIL na janela de descida | 0,709 / 0,580 |
| 32 linhas | FAIL na janela de descida | FAIL no platô de avaliação do endereço 0 | 0,999 / 0,752 |

Em 8 linhas/SS, DEC7 cruza 0,9 V cerca de 0,839 ns após a descida de PCLK e ultrapassa o fim da janela em 0,014 ns. Em 32 linhas/SS a violação de nível já ocorre na avaliação. As nove ondas e logs foram produzidos e devem ser preservados para investigar a carga dos sinais de grupo e do predecoder. O piloto original de 8 linhas também falhou em TT no platô do endereço 2. Na primeira tentativa de compacta 8×8 TT, o ngspice carregou o arquivo de inicialização pessoal de outro PDK e o auditor recusou o log. A campanha v2 usou `ngspice -n -b` e o modelo SKY130A do deck. O atraso medido é interno ao decoder. O tACCESS público depende do top completo.

Os seis LEFs de roteamento de bloco foram obtidos do metal Li1–M5 e cortes dos GDS verificados. As portas M4/M5 derivam da conectividade extraída por Magic e foram verificadas contra o metal físico antes de subtrair suas formas das obstruções. O OpenROAD leu cada LEF. O gerador usa o esquema público v6 expandido para posicionar os dois blocos, os flip-flops de endereço, as portas `DEC & PCLK → ROW`, a cadeia de fase e a interface de DATA. A colocação detalhada passou em 8/16/32 linhas, com die experimental de 711 × 490, 717 × 765 e 727 × 1.290 µm. Os arquivos Liberty de interface usados na colocação têm somente os pinos dos blocos. A entrega da Liberty caracterizada continua aberta.

Evidências locais em `build/phase6_decoder_compact_20261129/`, `build/phase6_decoder_rc_20261129/`, `build/phase6_decoder_timing_20261129_v2/`, `build/phase6_decoder_abstract_20261129_v3/` e `build/phase6_decoder_place_20261129/`. Os recibos identificam entradas, GDS e saídas por SHA256. Para repetir um caso em diretórios novos, a partir da raiz do projeto:

```bash
d=build/phase6_decoder_repro_compacto
tools/sram-eda python3 tools/phase6_decoder_physical.py 8 "$d/native" --compact
tools/sram-eda python3 tools/phase6_decoder_physical_stream.py "$d/native" "$d/stream"
tools/sram-eda python3 tools/phase6_decoder_pex.py "$d/native" "$d/stream" "$d/rc"
tools/sram-eda python3 tools/phase6_decoder_rc_timing.py "$d/rc" TT "$d/TT"
```

### Integração pública 8×8 e correção da alimentação — 29/11

O primeiro roteamento 8×8 (`build/phase6_decoder_route_20261129/8x8_v1`) terminou sem violações do roteador, mas a auditoria PG identificou desconexões de VDD/VSS do decoder. O layout com `--power-stripes` desloca os trunks contínuos M4 de 2,2 µm para a esquerda e expõe esses trunks no LEF. Os três decoders corrigidos passaram DRC/LVS nativo e reimportado. O placement com os novos abstracts passou em 8×8, 16×8 e 32×8, com die de 719 × 490, 725 × 765 e 735 × 1.290 µm, respectivamente. A verificação de conectividade PG tornou-se requisito do roteamento.

A macro pública 8×8 corrigida terminou o roteamento com VDD e VSS conectados e zero violações do roteador. A integração com 17.240 fillers gerou GDS de 719 × 490 µm. A reimportação independente em Magic, flatten, DRC integral e LVS Netgen contra o esquema público expandido confirmaram **DRC 0, LVS único, 2.103/2.103 MOS e 17 portas públicas**. SHA256 GDS: `7c34e6df0786d222c5545690b3d03e2e4533fe0e5705b1b61019b2ae54e4ac7f`. Recibo `build/phase6_public_stream_20261129/8x8_v1/results.json`, status `PASS_PUBLIC_STREAM_DRC_LVS`; 16 hashes conferidos, além de 51 dos decoders corrigidos, 30 dos abstracts, 24 dos placements e 8 do roteamento. Qualificação elétrica, PEX completo, LEF pública e Liberty seguem abertas. O timing isolado anterior precisa ser repetido na identidade com os novos trunks.

### Roteamento dimensional e LEF pública 8×8 — 29/11

Os roteamentos corrigidos de 16×8 e 32×8 terminaram com `PUBLIC_PG_DONE`, `PUBLIC_ROUTE_DONE`, todas as formas VDD/VSS conectadas e relatórios `route_drc.rpt` vazios. Recibos `build/phase6_decoder_route_20261129/{16x8_pdn,32x8_pdn}/results.json`, ambos `ROUTED_GDS_VERIFICATION_PENDING`; os 16 hashes conferem. A validação integral do GDS reimportado é a etapa seguinte.

O LEF público de 8×8 passou `PASS_PUBLIC_GEOMETRY_ABSTRACT`: 719 × 490 µm, 17 pinos lógicos, 60 retângulos físicos, obstruções derivadas do metal e cortes do GDS e leitura pelo OpenROAD. Recibo `build/phase6_public_lef_20261129/8x8_v1/results.json`, três hashes conferidos. LEF SHA256 `fffe651b6ee6fc1d4c586669d20aad3a2b26a7862be0a6c6157769e8e43d2d3a`, ligado ao GDS SHA256 `7c34e6df0786d222c5545690b3d03e2e4533fe0e5705b1b61019b2ae54e4ac7f`. O auditor RC mantém 67/67 testes passando no ambiente `tools/sram-eda`.

A macro 16×8 passou na reimportação integral, com DRC 0, LVS único, 2.661/2.661 MOS e 18 portas públicas. GDS SHA256 `7c69c1d4a8618fa5012801d9489c4c03529a57ab52ec40f9aeddfa98275dbdad`, recibo `build/phase6_public_stream_20261129/16x8_v1/results.json` (16 hashes conferidos). LEF dimensional e PEX ainda pendentes.

A bancada `tools/phase6_public_rc_fixture.py` usa a assinatura física da PEX, renomeia nós bijetivamente sem alterar parâmetros e resolve as equivalências da extração para todos os terminais de gate de ownership (10 MOS por sinal) e de WL (16 MOS de acesso por linha). O auditor verifica os grupos distribuídos de terminais. O diagnóstico curto tem quatro ciclos (idle/write/read/idle, 90 ns), com a temporização da bancada original. A resolução e o binding foram verificados nos netlists LVS físicos de 8×8 e 16×8; a preparação e execução sobre RC auditado continuam pendentes.

### Pacotes preliminares e diagnóstico de simulação — 29/11

O gerador `tools/phase6_candidate_package.py` reúne GDS, LEF e Verilog por profundidade, confere os hashes dos recibos e arquivos, nome do master, labels físicos, dimensões, pinos, direções e usos do LEF e o modelo comportamental especializado. Os pacotes 4×8 e 8×8 passaram `PASS_CANDIDATE_VIEW_INTERFACE` em `build/phase6_candidate_package_20261129/{4x8,8x8}/manifest.json` (16/17 pinos, 1.785/2.103 MOS, 540×380/719×490 µm). Três ensaios negativos por dimensão rejeitaram direção LEF, modelo e hash alterados. A Liberty está pendente e a equivalência elétrica permanece em qualificação.

Para a extração RC, a instalação otimizada Magic 8.3.703 foi recuperada da evidência externa `../phase3_evidence_20261124/manifest.json`, com 375 arquivos e 6.223.767 bytes conferidos antes e depois da cópia. Binário `build/phase3/magic-8.3.703-opt/bin/magic`, SHA256 `0eecc12f6a4e7260ea5de81bb1651baf2e6ec8ec649f9f2175a06672c57e26d2`; `--version` confirmou 8.3.703. Pode ser selecionado com `--magic /work/build/phase3/magic-8.3.703-opt/bin/magic` em novas extrações, mantendo a auditoria RC integral. A extração 8×8 já em execução usa a compilação anterior; em 29/11 às 16h55, ainda estava na extração de resistências, com `.res.ext` de 472 KiB e sem recibo final. LEF 16×8 e stream/LEF 32×8 continuam na sequência em execução, aguardando o lock.

O diagnóstico público RC agora aceita `--diagnostic --checkpoints` para gravar ondas cumulativas após 26, 46, 66 e 86 ns e retomar o transiente até 90 ns. O recibo registra os hashes das capturas existentes, inclusive em timeout. A auditoria final continua exigindo a onda completa. Sete testes unitários passaram, incluindo auditoria de captura completa e rejeição de captura truncada. O arquivo `checkpoint_audit.json` preserva resultados de prefixos válidos como `DIAGNOSTIC_ONLY`, mesmo quando o simulador expira. Um circuito RC sintético no ngspice 44.2 com KLU/Gear confirmou que todas as quatro capturas são prefixos exatos da onda final, com 3.673 amostras sem pausas e 3.676 com pausas. O desvio máximo interpolado foi 0,774 µV e o desvio final foi zero. Evidência `build/phase6_checkpoint_validation_20261129/manifest.json`. As pausas alteram os pontos adaptativos e ficam restritas ao diagnóstico; a qualificação requer a execução sem checkpoints.

Após o recibo `PASS_PUBLIC_RC_STRUCTURE` da 8×8, executar em diretório novo:

```bash
tools/sram-eda python3 tools/phase6_public_rc_fixture.py prepare build/phase6_public_pex_20261129/8x8_v1 build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7 TT --rows 7 --diagnostic --checkpoints
tools/sram-eda python3 tools/phase6_public_rc_fixture.py run build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7 --timeout 3600
```

Concluir pacotes 16×8 e 32×8 após os respectivos recibos de stream/LEF. Reextrair os decoders com trunks corrigidos e repetir timing TT/SS/FF, preservando as janelas de teste. PEX pública, função elétrica, caracterização e Liberty permanecem abertas.


### PEX pública 8×8 e pacote 16×8 — 29/11, 17h06

A extração pública 8×8 terminou com `PASS_PUBLIC_RC_STRUCTURE`, ligada ao GDS `7c34e6df0786d222c5545690b3d03e2e4533fe0e5705b1b61019b2ae54e4ac7f`. Magic 8.3.703, 2.103 MOS, 21.365 resistores, 14.993 capacitores, 17 portas. Os trilhos VDD/VSS alcançam 1.794/1.805 terminais MOS, conforme o esquema, sem curto resistivo. Oito divergências brutas de capacitância foram resolvidas pela restauração de 102 valores subatto a partir de `.res.ext`; nenhuma correção de precisão C-only foi necessária. Auditoria final: 6.381 pares, zero divergências, tolerâncias preservadas. Os 12 hashes do recibo foram conferidos. `build/phase6_public_pex_20261129/8x8_v1/manifest.json`, SHA256 `eb3cdafe3ad1b7161933ad519d181a23a84804318d7171d04594ac5b64c14cae`; netlist RC restaurada SHA256 `55396aa258d5b5ba987756cf82f9fa20fe2108cbdd976833724e28bd10be1d88`.

A bancada TT de diagnóstico da linha 7 foi preparada com a PEX auditada, 4 ciclos, 90 ns, 218 vetores e checkpoints. `build/phase6_public_rc_fixture_20261129/8x8/TT_diag_r7/manifest.json` SHA256 `e23bd3f661a8768f2aac12dd3165799d2ad18ecf0a01d5367e9043cd9db3c595`. Os hashes dos cinco arquivos de entrada conferem. A execução aguarda a conclusão do stream/LEF 32×8 para respeitar o lock.

LEF 16×8 `PASS_PUBLIC_GEOMETRY_ABSTRACT`, 18 pinos, 88 retângulos, 725×765 µm; SHA256 `5fc023a5d93f1d89a70f802b49b88de5789067c6ee131d296977b5a801e4cc60`. Pacote GDS/LEF/Verilog 16×8 `PASS_CANDIDATE_VIEW_INTERFACE`, 2.661 MOS, 30.931 verificações comportamentais; recibo `build/phase6_candidate_package_20261129/16x8/manifest.json` SHA256 `3aa0242f9fd9420e783e3722c49bcf9be3aa0f3b2fa4092e80c7af042b48a569`. Todos os hashes de arquivos do pacote e LEF conferidos. A PEX 8×8 está estruturalmente auditada; a função elétrica dimensional, caracterização e Liberty continuam pendentes.


### Quatro pacotes de views e execução RC pública — 29/11, 17h15

O stream 32×8 passou `PASS_PUBLIC_STREAM_DRC_LVS`, DRC integral zero e LVS único, 3.759/3.759 MOS, 19 portas, GDS SHA256 `a88fc27585e9ae074a16d00922e8de14893c742b7eced2187d01a4a3cf6588b8`. Os 16 hashes do recibo em `build/phase6_public_stream_20261129/32x8_v1/results.json` conferem. LEF 32×8 `PASS_PUBLIC_GEOMETRY_ABSTRACT`, 19 pinos e 139 retângulos, 735×1.290 µm, SHA256 `24b3b00a0f1ef5398aeecd102b5b65bbcfba7d8bbe2aaa2713ada07e041bdab4`; os três hashes do recibo `build/phase6_public_lef_20261129/32x8_v1/results.json` conferem.

| Dimensão | MOS | Portas | Dimensão física (µm) | Verificações do modelo | Pacote de três views |
|---|---:|---:|---|---:|---|
| 4×8 | 1.785 | 16 | 540×380 | 15.619 | PASS |
| 8×8 | 2.103 | 17 | 719×490 | 19.187 | PASS |
| 16×8 | 2.661 | 18 | 725×765 | 30.931 | PASS |
| 32×8 | 3.759 | 19 | 735×1.290 | 72.851 | PASS |

Os quatro diretórios `build/phase6_candidate_package_20261129/{4x8,8x8,16x8,32x8}` passaram `PASS_CANDIDATE_VIEW_INTERFACE`; todos os hashes das 12 views e dos recibos referenciados foram reconferidos. Os ensaios negativos de direção LEF, modelo Verilog e SHA alterados foram repetidos em 16/32×8, três rejeições por dimensão. As 138.588 verificações do modelo são comportamentais. Liberty permanece `PENDING_CHARACTERIZATION`, equivalência elétrica `PENDING_QUALIFICATION` e `signoff_achieved=false` nos quatro manifestos.

A sequência de stream/LEF terminou com código 0. Iniciado o diagnóstico RC distribuído TT 8×8 linha 7, sessão 78782 (PID ngspice 137721), timeout 3.600 s. Às 17h15 o processo estava ativo sem waveform/recibo. A execução usa o lock exclusivo; acompanhar os checkpoints e o consumo de RAM antes de iniciar outras cargas EDA.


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
