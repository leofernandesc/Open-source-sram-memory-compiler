# Memória de continuidade — Memory Compiler SRAM SKY130A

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


## Continuidade histórica — 01/12/2026, 22h39 (Manaus)

Retomar pelo [roteiro vigente da Fase 3](phase3_plano_fechamento_20261124.md) e pelo [plano integrado](plano_finalizacao_proposta_20261129.md). Branch `integration/phase3-danilo-ss`, HEAD `18ca1e25014ebd35b8df5e9e7f752dca27baddbe`, alterações locais preservadas. PEX32 v5 `PASS_PUBLIC_RC_STRUCTURE` (12.016 pares, zero divergências); PEX8 estrutural preservada; PEX16 retry pendente. Reduzida 8×8 TT `FAIL_PUBLIC_RC_REDUCED_DIAGNOSTIC` (3/4 ciclos, 4/8 bits); quatro extremos ADDR0 TT auditados, setup/hold −1.000 ps FAIL e +3.000 ps PASS. Exportação P5 `PROVISIONAL`, 979/1.315 medidas.

Fila de recuperação `build/phase3/p5_successor_retry_20261201/status.json`: `RUNNING`, job 7/8 `public_8tt_original`, ngspice PID 45081, holder 45058, 43,7095/90 ns na inspeção. Job 8 de métricas condicionado a PASS. Fila `build/phase3/phase3_followup_20261201/status.json`: `WAITING_FOR_PREDECESSOR`, ordem `public_32tt_diagnostic`, `pex16_precision`. Revalidar processos, lock, recibos e hashes ao retomar; preservar trabalhos em curso. Marco 3 aberto, `NOT_CHARACTERIZED`, `signoff_achieved=false`. Os dois run states contêm os recibos dos extremos ADDR0 e da PEX32.

## Retomada verificada de 01/12/2026, 18h23 (Manaus)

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
