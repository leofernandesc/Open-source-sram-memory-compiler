# Memória de continuidade — Memory Compiler SRAM SKY130A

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


- 2026-12-03T10:31:08-04:00 — ECO físico público 8×8: placement e roteamento auditados, 8/8 hashes de cada recibo conferidos; route_drc.rpt vazio (0 violações de roteamento). Recibo placed SHA256=16af44d20f26fba3c03af9bc3af81575945054048f78f5364278ecc877fed329; routed SHA256=6cd2c87becd9548ffbe2777b9ce5e006bc4c7a6c2c855605fe2879d797eaaf43, estado ROUTED_GDS_VERIFICATION_PENDING. GDS final em verificação Magic, sessão 47444, lock PID 142814. DRC/LVS final e PEX/elétrica pendentes. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-03T10:33:50-04:00 — Fila P5 de arcos ADDR nominais v2 preparada e validada (sessões 25240 e 44983 exit=0, 36/36 âncoras com preflight revalidado). Corrigido isolamento de falhas de proveniência por ponto, remoção de classificação elétrica/bracket obsoletos e continuidade de arcos independentes; teste sintético PASS com erro de proveniência e refinamento de outro arco até [-250,0] ps. Este teste é de orquestração, sem resultado elétrico novo. Runner tools/phase3_p5_addr_matrix_queue_v2.py SHA256=82a944213987a3b05387d8d3bcb95d9b7a733a9c74d66796984c947432d20087; campanha build/phase3/p5_addr_matrix_20261203_v2/campaign.json SHA256=960bb3968f5bb206ddd62c11f4e5ef7f9e6a5a2e71315aad10765950cf19e6e4. Original preservado SHA256=b1740049e32372eaf69d2e839614baa9cd7df59f3ab66b40d56f06da69ac59a4. Simulações ainda não iniciadas, lock EDA em uso pelo ECO público. NOT_CHARACTERIZED; signoff_achieved=false.


- 2026-12-03T10:34:45-04:00 — ECO público 8×8: fluxo físico concluído, sessão 47444 exit=0, PASS_CAPTURE_PHYSICAL_FLOW. GDS final SHA256=99cc65564e5c0c9469daf1bd99e8a165f2554480f651d9b2b6854466273677cd; DRC final=0, LVS único, MOS esperado/extraído=2213/2213, portas=17; 16/16 hashes do stream conferidos. Recibo stream SHA256=60dd8e47b9242ab75b66874a3a52dab2fe595aef1f0093da932dd24477241d02, flow.json SHA256=39027d0e25e76bc0f0d3f9a8e9baddf8f7edb21a0b878cce53a8c86d92da9440. PEX real iniciada sessão 13936, Magic 8.3.703 portcache, CAD_ROOT explícito, destino build/phase6_public_capture_eco_20261203/8x8/pex. Validação elétrica integrada pendente. NOT_CHARACTERIZED; signoff_achieved=false.
