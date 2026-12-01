# Plano de fechamento do Memory Compiler SRAM SKY130A até 19/12/2026

**Decisão proposta em 29/11.** Usar a 4×8 v6 como referência para fechar o método de caracterização. Em paralelo, levar o gerador físico a 8×8 e 32×8 desde já e reservar uma regressão própria para 16×8. A dependência que ameaça o prazo é a sequência **controle público e layout por profundidade → DRC/LVS → PEX funcional → caracterização → Liberty → reprodução**. Esperar o fim da caracterização da 4×8 para iniciar a expansão deixaria todas essas etapas para dezembro.

A referência de entrega é a proposta adaptada de 09/09, §§4–8. O Marco 3 venceu em 23/11. O Marco 4 pede, até **14/12**, quatro profundidades de largura 8, cada uma com GDSII, LEF, Verilog e Liberty simplificada, com DRC/LVS limpos. O relatório deve demonstrar acesso, potência dinâmica e estática e SNM com Monte Carlo de pelo menos 200 amostras para **8×8 e 32×8**, além dos três corners TT/SS/FF no escopo previsto. A proposta dispensa a varredura completa de tensão e temperatura. Manual, relatório e demonstração ao vivo vencem em **19/12**. [Especificação do projeto](../specs/technical_specification.md)

## Prioridade de 01/12/2026 · caracterização da Fase 3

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
