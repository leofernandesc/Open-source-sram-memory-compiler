# Plano de fechamento do Memory Compiler SRAM SKY130A até 19/12/2026

**Decisão proposta em 29/11.** Usar a 4×8 v6 como referência para fechar o método de caracterização. Em paralelo, levar o gerador físico a 8×8 e 32×8 desde já e reservar uma regressão própria para 16×8. A dependência que ameaça o prazo é a sequência **controle público e layout por profundidade → DRC/LVS → PEX funcional → caracterização → Liberty → reprodução**. Esperar o fim da caracterização da 4×8 para iniciar a expansão deixaria todas essas etapas para dezembro.

A referência de entrega é a proposta adaptada de 09/09, §§4–8. O Marco 3 venceu em 23/11. O Marco 4 pede, até **14/12**, quatro profundidades de largura 8, cada uma com GDSII, LEF, Verilog e Liberty simplificada, com DRC/LVS limpos. O relatório deve demonstrar acesso, potência dinâmica e estática e SNM com Monte Carlo de pelo menos 200 amostras para **8×8 e 32×8**, além dos três corners TT/SS/FF no escopo previsto. A proposta dispensa a varredura completa de tensão e temperatura. Manual, relatório e demonstração ao vivo vencem em **19/12**. [Especificação do projeto](../specs/technical_specification.md)

## O que a equipe já tem

| Atividades da proposta | Evidência disponível em 29/11 | Trabalho para encerrar |
|---|---|---|
| 1–4 · Ambiente e especificação | Toolchain documentado, especificação e Git em uso. A auditoria fornecida não encontrou registro dos tutoriais coletivos. | Localizar registro com a equipe ou declarar a lacuna histórica. Ratificar temperatura nominal, estratégia dos decoders e prioridade entre robustez, velocidade, potência e área. |
| 5–9 · Células | Seis famílias com esquemático, layout e DRC/LVS. O sense original apresentou quatro falhas extraídas a 5 mV. M1 atingido tecnicamente. | Preservar as seleções e registrar onde se aplica a margem observada. Revisar a utilização do sense nas novas dimensões. [Fechamento isolado](phase1_final_isolated_20261111.md) |
| 10–13 · Gerador inicial | M2 atingido tecnicamente em 11/11. Macro 4×8 de abutment direto, 32 bitcells, 540 × 380 µm, DRC zero, LVS aprovado e 1.740 verificações elétricas nominais. Uso inicial de placeholders sem comprovação na auditoria. | Preservar a referência da Fase 2 e a ressalva histórica. Reutilizar posicionamento e conectividade ao parametrizar as profundidades. [Fechamento da Fase 2](phase2_closure_20261111.md) |
| 14–17 · Caracterização e Liberty | Na geometria v6 4×8, três StrongARM nos bits 3, 6 e 7 e cinco senses originais. DRC/LVS/PEX e 18/18 operações com 72/72 bits lidos em cada corner. P0 concluído, P1 verificado localmente, P2/P4 fechados tecnicamente e P3 aguarda aceite coletivo. P5 tem pilotos marcados como provisórios. | Aprovar o domínio, executar arcos e constraints, consolidar potência e SNM, gerar e validar Liberty. P1 ainda depende de distribuição e reprodução por outra pessoa. [Fechamento físico](phase3_p4_validacao_pex_v6_20261125.md) · [Checkpoint P5](phase3_plano_fechamento_20261124.md) |
| 18–20 · Views e quatro configurações | Modelo digital parametrizado com regressões nas quatro profundidades. GDSII e LEF disponíveis para 4×8. | Gerar Verilog por configuração, verificar o modelo exportado, completar o físico e produzir quatro pacotes coerentes. [Regressões digitais](../reports/digital/phase2_final_review/logs/) |
| 21–22 · Entrega acadêmica | Especificações, guias, relatórios, apresentações intermediárias e evidências. | Unificar manual e resultados da versão entregue, ensaiar a geração ao vivo e disponibilizar release reproduzível. [Guia de reprodução anterior](phase2_reproduction_guide.md) |

| Macro | Verificação do modelo digital | Circuito e evidência elétrica | Entrega física e Liberty pendentes |
|---|---:|---|---|
| 4×8 | 15.619 verificações | Macro pública v6 aprovada funcionalmente em PEX TT/SS/FF. | GDS/LEF existentes. Fechar P5, exportar modelo e validar interface nos quatro formatos. |
| 8×8 | 19.187 | Decoder isolado TT/SS/FF, estrutura de 64 bitcells, fixture de fases ideais TT com 128/128 bits corretos. | Integrar controle público e periferia, gerar layout, DRC/LVS/PEX, qualificar e exportar. |
| 16×8 | 30.931 | Modelo comportamental. Falta implementar e verificar decoder de quatro bits de endereço e estrutura de 128 bitcells. | Exercitar o mesmo caminho de geração, verificação física, caracterização e exportação. |
| 32×8 | 72.851 | Decoder isolado TT/SS/FF e estrutura de 256 bitcells. Ensaio TT parou em 214 de 1.970 ns. Ensaios limitados às linhas 0/31 com sparse e KLU também expiraram sem onda. | Diagnosticar custo/convergência, validar função e integrar fisicamente. Produzir PEX, dados elétricos e views próprias. |

O harness 8/32 usa fontes de fase ideais e a folha de sense anterior. É preciso incorporar captura de endereço, controle de ciclo e ownership de DATA antes de ensaiar a interface pública. A equipe deve decidir a implementação de sense por dimensão com base em carga e margens. [Circuito e fixtures dimensionais](phase6_decoder_checkpoint_20261127.md)

## Como integrar o trabalho existente

Base de planejamento conferida com GitHub em 29/11, com **21 heads publicados**. O checkout estava limpo em `5484854fc33ccf823f3619f5ace74a5dad0871df`, sincronizado com `origin/integration/phase3-danilo-ss`. São 76 commits exclusivos dessa integração frente a `develop` (`eb9217ee`) e zero do lado de `develop`. `main` está em `edeeb0b6`. O alcance dos commits foi verificado por ancestralidade. Aprovação e testes de cada PR precisam ser conferidos na revisão. [Fluxo Git do projeto](../GITFLOW.md)

| Trabalho publicado | Relação com o candidato e encaminhamento |
|---|---|
| [PR #7 · seis células](https://github.com/leofernandesc/Open-source-sram-memory-compiler/pull/7) | Aberto, de `integration/phase1-six-cells` (`a27dd1e5`) para `develop`. A ponta já é ancestral de `5484854f`. Revisar o manifesto selecionado e integrar a Fase 1 primeiro. |
| [PR #8 · primeira macro](https://github.com/leofernandesc/Open-source-sram-memory-compiler/pull/8) | Rascunho, de `integration/phase2-4x8` (`3d148806`) para `integration/phase1-six-cells`. Após #7, alinhar a base com `develop`, conferir o diff e completar a revisão. O fechamento por abutment em `release/phase2-acceptance-20261111` (`89901e7e`) é posterior à ponta do #8 e já integra o candidato. Incluir esse delta em revisão própria. |
| [PR #9 · experimento Monte Carlo](https://github.com/leofernandesc/Open-source-sram-memory-compiler/pull/9) | Aberto para `develop`, `feature/mc-inverter-exp` (`66fe035e`), de Ícaro. Mede inversor. Revisar como contribuição metodológica independente. Para SNM da SRAM, usar VTCs, geometria, seeds e resultados da bitcell. |
| Infraestrutura, digital e abutment | As pontas `feature/phase3-infra-leonardo` (`8e1d961d`), `feature/phase2-digital` e `feature/phase2-direct-abutment` já estão no histórico do candidato. Reutilizar os scripts e atribuir revisões aos autores. |
| RC e timing de Danilo | `feature/phase3-rc-timing-danilo` (`42f0b512`) diverge da integração em 11 commits exclusivos da feature e 41 da integração. Comparar extração, correções e relatórios com a reconstrução v6. Registrar para cada delta relevante se foi incorporado, substituído ou se ainda precisa de PR. |
| Folhas e análises paralelas | `feature/peripherals`, `investigation/sense-pex-small-signal` e `verification/phase1-final-isolated` são ancestrais. Há commits exclusivos em `feature/bitcell`, `feature/sense-precharge`, `feature/sense_amp`, `analysis/phase3-bitline-differential-20261111` e nas duas `review/*`. Pedir aos autores que identifiquem dados ou correções ainda aplicáveis e vincular a decisão ao PR da frente. |

**Trabalho novo.** Combinar com cada autor o SHA-base e o que ainda está apenas no checkout pessoal. Usar branches curtas por entrega para P5, gerador físico e exportação, a partir da base comum que contém a v6. Revisar os deltas em uma integração temporária enquanto #7/#8 avançam. Na passagem para `develop`, comparar o diff acumulado desde o último marco aceito, preservar a história compartilhada e rodar a regressão na árvore resultante. Após reprodução, propor PR de `develop` para `main` e tag no SHA aceito. Cada PR deve apontar configuração, SHA do código, identidade física, comando, resultado e localização recuperável dos artefatos grandes.

## Frentes, responsáveis propostos e critérios de conclusão

A distribuição aproveita a divisão registrada em novembro. Os nomes são encaminhamentos para a equipe confirmar. As datas abaixo são alvos de planejamento condicionados ao tempo medido das campanhas. [Divisão de trabalho registrada](phase3_plan_to_20261123.md)

| Frente | Quem conduz e quem revisa | Próxima ação e critério de conclusão |
|---|---|---|
| Decisões de projeto e preservação | Equipe e orientador. Danilo reúne a evidência física. | Registrar v6, estratégia dos decoders maiores, VDD/temperatura, slew, carga, período, pinos, bordas, polaridades, janelas, critérios de passe e tolerância SPICE × Liberty. Corrigir em nova cópia a colisão de nomes em P6 e atualizar o README da v6. Aceite com decisão datada, matriz de medições e 11/11 hashes da cópia. |
| P5 · Timing e potência | Danilo conduz. André revisa leitura e controle do barramento. | Rodar diagnóstico OEb/SS com janela estendida, depois WEb isolado TT/SS/FF e CSb TT/SS. Registrar tDIS e tEN por sentido, bit e condição, incluindo ausências de transição. Voltar ao período aprovado para obter limites publicáveis. Executar extremos dos 42 decks ADDR0, localizar pares PASS/FAIL, refinar a fronteira e expandir a endereços, DATA de escrita e controles aplicáveis. Varrer slew/carga acordados. Revisar energia de leitura/escrita e as janelas de idle e estática. Concluir com matriz do domínio coberta, unidades e traço até PEX/onda. |
| P5 · SNM | Ícaro conduz. Danilo revisa geometria e André revisa condições de leitura. | Validar com o orientador o método Hold/Read com MOS extraídos e terminais ideais. O piloto 4×8 já tem 240 amostras válidas por modo em TT com mismatch e nominal TT/SS/FF. Documentar representatividade e selecionar a célula e as condições a partir da PEX de cada macro exigida. Entregar, para 8×8 e 32×8, curvas, distribuição, seeds, corner, tentativas e falhas, com N≥200 e método aprovado. |
| P6/D1 · Circuito e layout | Leonardo conduz a parametrização. André conduz a revisão elétrica da periferia. Danilo apoia PEX e validação física. | Usar 8×8 para completar um percurso inteiro. Em paralelo, instrumentar elaboração, ponto inicial, avanço de tempo, RSS e gravação de onda da 32×8. Comparar com 8×8 no mesmo fixture, isolar decoder/matriz/periferia, testar troca de grupo e linhas extremas e voltar ao ensaio completo de 512 bits. Implementar 16×8 pelo mesmo código. Em cada dimensão verificar seleção exclusiva, leitura/escrita com readback, idle e turnaround sob controle público. Aceite físico por GDS/LEF, DRC zero, LVS único e PEX ligada ao GDS e à referência. |
| Exportação e Liberty | Leonardo conduz. Ícaro confere as tabelas e Danilo compara com SPICE. | Preparar já a interface Python de geração por profundidade. Gerar GDSII, LEF, módulo Verilog e Liberty por corner com nomes, buses, direções e alimentação coerentes. Aceitar apenas medições qualificadas da identidade física correspondente. Conferir unidades, bordas, polaridades, condições de tri-state e tabelas de constraints/potência. Carregar a biblioteca em STA e comparar os arcos com pontos SPICE de referência dentro da tolerância acordada. Validar com Icarus o Verilog efetivamente exportado. |
| Reprodução e entrega acadêmica | Um integrante diferente do autor reproduz cada frente. Equipe apresenta. | Em checkout limpo, restaurar arquivos grandes por manifesto, executar o gerador e reproduzir as verificações selecionadas com PDK e ferramentas identificados. Registrar SHA, comandos, duração, resultados, divergências e sua resolução. Entregar relatório por dimensão/corner, manual desde instalação até as quatro views e demonstração ao vivo. |

O CSV local v3 tem **907 observações, 675 com valor e 232 sem valor**, e os hashes das **35 fontes** e do CSV conferem. Os 232 incluem 72 observações sem transição de DATA, 144 tEN de CSb TT/SS e 16 tEN de OEb SS. WEb e constraints ainda por executar ficam fora desse denominador. As medidas nominais existentes servem de referência para regressão. Por exemplo, tACCESS máximo é 10,651/10,951/10,490 ns em TT/SS/FF a 1,8 V, 27 °C, slew de 50 ps e carga de 10 fF/bit. O manifesto continua em `PROVISIONAL`, `NOT_CHARACTERIZED`, `signoff_achieved=false`. [Checkpoint elétrico e condições](phase3_plano_fechamento_20261124.md)

Na cópia local de P6, o campo `pex_manifest.copied_to` do arquivo `build/phase6_area_p6_20261125/baseline/manifest.json` aponta para o próprio inventário. As onze fontes originais e dez dos onze destinos conferem. Preservar o original, copiar o manifesto PEX com caminho distinto e verificar todos os destinos antes do próximo pacote de reprodução. O [README](../README.md) ainda informa que a regressão integrada da v6 está pendente. A atualização deve citar o fechamento P4 e manter os limites de P5.

## Calendário e decisões de contingência

| Data-alvo | Entrega observável | Decisão com base na evidência |
|---|---|---|
| 29–30/11 | Confirmar responsáveis, branches e trabalho local. Revisar v6, domínio, SNM e estratégia dimensional. Corrigir inventário e abrir as revisões em sequência. | Medir tempo por deck, RAM, espaço para ondas, máquinas e horas disponíveis. Estimar cada lote como nº de pontos × tempo medido ÷ executores independentes, com reserva para falhas. Começar com um PEX por vez no host do checkpoint. Distribuir lotes em outras máquinas após conferir hashes. |
| 01–04/12 | P5 com controles exercitados e primeiras fronteiras ADDR0. P6 com circuito público 8×8 e primeiro layout para DRC/LVS. Diagnóstico discriminante 32×8. Exportador com contrato de entradas e saídas. | **04/12:** se 8×8 ainda não chega a DRC/LVS ou a projeção de horas excede 14/12, apresentar ao orientador custo e impacto do primeiro corte previsto, concentrando entrega em 8×8 e 32×8. Registrar a decisão e seu efeito sobre 4×8/16×8. |
| 05–09/12 | 8×8 com PEX funcional e caracterização iniciada. 32×8 com função verificada e layout em DRC/LVS. 16×8 em regressão física se mantido o escopo completo. Primeira Liberty 4×8 comparada com SPICE. | **09/12:** verificar horas restantes por dimensão/corner. Se o corte dimensional aprovado ainda for insuficiente, submeter o segundo corte do PDF, caracterização apenas em TT, registrando SS/FF como limitação. Se a 32×8 seguir inconclusiva, registrar risco de entrega parcial mesmo sob contingência. |
| 10–14/12 | Fechar DRC/LVS, PEX, função, dados e exportação para todas as dimensões aprovadas. Revisão cruzada da caracterização 8×8/32×8. Executar a matriz final de views. | **14/12, M4:** comparar cada pacote com os critérios do PDF. Declarar escopo integral, contingência aprovada ou entrega parcial, identificando cada lacuna. Gerador funcional e DRC/LVS limpos permanecem obrigatórios nos dois cortes. |
| 15–19/12 | 15–16 reprodução em segundo ambiente e correções. 17 relatório/manual e ensaio ao vivo. 18 revisão do candidato e preparação da release. 19 demonstração com geração por parâmetro e consulta aos resultados elétricos. | Encerrar com SHA da versão apresentada, pacotes e hashes acessíveis à equipe, tabela do escopo cumprido e aceite registrado. Reservar cópia dos resultados demorados para consulta durante a demonstração. |

**Critério final.** Outra pessoa deve conseguir escolher a profundidade, executar o gerador a partir da versão entregue e localizar as quatro views coerentes e seus relatórios. A tabela de entrega deve ter uma linha por dimensão e corner, com DRC, LVS, identidade PEX, regressão funcional, origem das medições, validação da Liberty e caminho do pacote. Para 8×8 e 32×8, incluir timing, potência e SNM medidos. Uma célula sem resultado recebe estado e motivo explícitos. Até a deliberação da equipe, o compromisso continua sendo o escopo integral da proposta.

**Limite desta revisão.** Foram confrontados o PDF, a auditoria fornecida, os documentos e logs do checkout, a identidade dos manifestos, as referências Git e os PRs abertos. Os resultados físicos e elétricos citados são os registrados nos artefatos existentes. Não houve reexecução das campanhas EDA, alteração de branches da equipe ou aprovação de arquitetura, cronograma e contingências.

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
