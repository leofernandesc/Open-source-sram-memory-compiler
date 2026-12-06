# Transferência da SRAM 4×8 e fechamento da Fase 3

O [fechamento funcional a 50 MHz](FECHAMENTO_FUNCIONAL_50MHZ.md) registra SS c26 conjunto, FF c8 derivado e o envelope operacional. Os resultados históricos abaixo preservam seus escopos.

O [fechamento nominal de baixo custo](FECHAMENTO_NOMINAL.md) atualiza o item 15.
Estática, capacitância e o conjunto nominal com histórico SS condicionado estão
consolidados. Os itens 15–17 continuam parciais no escopo integral da especificação.
As seções seguintes preservam os resultados e comandos de transferência anteriores.


Branch de entrega `feature/phase3-infra-leonardo`. A organização da Fase 3 passa ao próximo responsável. O projeto e os resultados arquivados continuam sendo a fonte de evidência.

## Identidade e validação

| Vista | Checkpoint e escopo |
|---|---|
| Baseline | `build/phase3/strongarm_uniform_physical_20261202/{macro_r05,pex_verified}`, 540 × 380 µm, 1.845 MOS. C250 TT/SS/FF PASS e regressão de 18 ciclos com fechamento complementar de ownership documentado separadamente. |
| Congelado | `build/phase3/strongarm_area_l1_20261203/candidate_480_v7` e `pex_480_v7/verified`. 480 × 270 µm, 129.600 µm² contra 205.200 µm² (−36,84%). DRC 0, LVS único, LVS DC do PEX único. |
| Fallback | `build/phase3/strongarm_area_l1_20261203/candidate_500_precharge`, 500 × 290 µm, DRC 0 e LVS único. Preservar caso seja necessário reabrir a decisão física. |
| PEX congelado | `extracted_rc.spice`, SHA-256 `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`, 1.845 MOS, 13.329 R, 12.314 C. `manifest.json` vincula GDS, LEF e recibos. |

A matriz 6T, dimensões, oito StrongARM, buffers, taps e contrato de pinos foram preservados na compactação. Reposicionaram-se matriz, pré-carga e drivers WL, com ajuste de roteamento e alimentação. O escalonamento localizado de StrongARM evita os conflitos da fileira única. A capacitância de SCLK passou de 179,43661 para 179,43320 fF. O desequilíbrio extraído de BL/BLB melhorou em sete colunas e passou de 0,20268 para 0,84352 fF na coluna 7. A resistência DC efetiva caiu de 388,28–392,74 para 382,28–386,74 Ω em VDD e de 20,19–24,33 para 16,94–21,24 Ω em VSS.

Revalidação compacta em TT/SS/FF, 1,8 V, 27 °C, estímulos históricos. C250 teve 6 escritas, 48 pares Q/QB e 32 caminhos aprovados por corner. A integrada de 370 ns teve 9 leituras, 6 escritas com readback, 72 caminhos e recuperações e 48 pares Q/QB aprovados por corner. SS e TT fecharam ownership (TT com complemento em c2). **FF é INCONCLUSIVO**, com 17/18 após complemento. O ensaio localizado confirmou readback nos quatro perfis. O bit 6 perdeu a rejeição nas malhas refinadas e o bit 0 apresentou uma única amostra incompatível na malha deslocada. Isso sustenta sensibilidade numérica observada, sem fechar formalmente o handoff e sem qualificar a geometria eletricamente. Detalhes nos [resultados](../phase3_candidate_480_v7_revalidacao_20261203.md) e no [plano estendido](plano_estendido.md).

## Checklist obrigatório, itens 14–17

- [x] **14 — Extração pós-layout 4×8.** Fechado para a geometria congelada. Preservar binding, `physical_probes.json`, PEX distribuído, recibos DRC/LVS, GDS e LEF.
- [ ] **15 — Timing e potência TT/SS/FF. Parcial.** Começar em 1,8 V, 27 °C, slew 50 ps, 10 fF/bit, CLK de referência de 20 ns e duty 50%. Consolidar acesso CLK↑ até palavra válida e CLK↓ até DATA por direção e bit com checks de captura. Medir setup e hold em torno de CLK↑ para ADDR, controles capturados e DATA de escrita, usando brackets e readback. Medir energia de leitura/escrita via integral de −VDD·I(VDD_SRC), potência estática em platô com CLK parado e idle pareado com clock. Para os arcos publicados, obter slew de saída, capacitâncias de entrada, enable/disable e min pulse width/período se forem declarados. O período de 20 ns é ponto de referência. Registrar condições específicas do controle direto versus capturado. Evidência de FF c8 não autoriza arco de handoff irrestrito.
  **Atualização:** a [consolidação nominal](NOMINAL_RESULTADOS.md) registra TT/FF PASS, o SS original NOT_CHARACTERIZED, as 24 medições complementares de tEN e os dois pontos de escrita SS aprovados com +1/+2 ns. No segundo ponto, c26 de preparação no endereço 3 (temporização original) invalida idle c30 e energia c31. Caracterizar **setup e hold públicos antes** de completar a energia de escrita SS. Nenhum ponto adiantado substitui uma lacuna nominal.

- [ ] **16 — SNM/Monte Carlo. Parcial.** Reusar os CSVs e scripts `sims/run_bitcell_snm*.py` e o acervo nominal do lote 07b. O Monte Carlo provisório `tt_mm` da folha canônica a 1,8 V e 27 °C tem 200 resultados válidos em hold e 200 em read; read preserva seis tentativas inválidas. Mínimos amostrais: 655,44 mV em hold e 381,60 mV em read, sem inferir yield da macro. `bitcell_hold_snm_mismatch_sf_1p62_minus40.csv` e `bitcell_read_snm_mismatch_sf_1p62_125.csv` têm 200 linhas de dados cada, para célula isolada nos respectivos domínios SF/1,62 V e temperaturas indicadas. Conferir identidade da célula, seeds, método, falhas, condições e domínio. `postfreeze_snm_tt.csv` tem dois pontos nominais, sem equivaler a Monte Carlo. Se o requisito acordado for estatística da macro ou outros modos, marcar cobertura parcial e fechar somente a lacuna necessária ou registrar aceitação formal do recorte.
- [ ] **17 — Liberty gerada e OpenSTA. Pendente.** Implementar gerador Python a partir de CSV/JSON elegíveis, um `.lib` por corner, com identidade, `pg_pin`, buses, estados, arcos, índices/unidades, condições e bordas corretas. Usar dados medidos e deixar lacunas explícitas. Validar `read_liberty` e um harness com `read_verilog`, `link_design`, clock e caminhos de entrada/saída, conferindo arcos, direção, restrições e números contra recibos. Finalizar relatório com escopo nominal, resultados e limitações.

**Opcionais para fechar a 4×8:** grade ampla de slew/carga, mais VDD/temperaturas, Fmax industrial, outras profundidades, refinamento de área e novos estudos de ownership. A [matriz](matriz.csv) e a [estimativa](custo.csv) descrevem expansão planejada, não pré-requisitos do fechamento nominal. Priorizar o nominal nos três corners; evitar cruzar a grade inteira antes do piloto.

## Restaurar em outro computador

```bash
git clone --branch feature/phase3-infra-leonardo --single-branch \
  git@github.com:leofernandesc/Open-source-sram-memory-compiler.git sram-leonardo
cd sram-leonardo
gh release download sram4x8-phase3-transfer-20261203 \
  -R leofernandesc/Open-source-sram-memory-compiler --dir ../sram-artefatos
(cd ../sram-artefatos && sha256sum -c -- *.zip.sha256)
```

Use o [índice de lotes](LOTES.md) e restaure cada ZIP com `python3 tools/phase3_transfer/archive.py /caminho/lote.zip --restore .`, exceto os lotes de referência 07 e 07b, que devem ir para `../Open-source-sram-memory-compiler` em diretório **dedicado**. O verificador confere todos os membros antes de restaurar, recusa colisões com conteúdo diferente e não executa scripts do ZIP. Não restaure lotes em um checkout ativo do Danilo. Os manifests de simulações registram paths antigos como proveniência. A produção usa o repositório de Leonardo montado em `/work`, PDK em `/opt/pdks/sky130A` e o executável embarcado no container; não use paths de logs para invocar processos. A dependência irmã existe para observadores C250 e comparação de legado. O lote de referência replica a superfície de leitura, sem ser uma branch a modificar. Alguns geradores históricos de geometria exigem checkpoints físicos adicionais; o caminho nominal parte do binding e PEX congelados.

O lote 03 guarda os alvos dos dois links do replay C250. O ZIP não carrega links simbólicos. Após restaurá-lo, recrie os links somente se ainda estiverem ausentes.

```bash
b=build/phase3/strongarm_uniform_physical_ff_20261202_tentativa2
test -e "$b/TT" || ln -s ../strongarm_uniform_physical_tt_ss_ff_20261202/TT "$b/TT"
test -e "$b/SS_replay" || ln -s ../strongarm_uniform_physical_tt_ss_ff_20261202/SS_replay "$b/SS_replay"
```

Ambiente: Linux x86-64, Git, Python ≥3.11 com NumPy, Docker, acesso à imagem EDA pinada nos manifests, e OpenSTA para a futura validação Liberty. Checar espaço e RAM. Um worker usou até ~1,84 GiB de RSS; reservar ~2,5 GiB por worker, 8 GiB RAM para uso confortável e pelo menos 15 GiB livres para restaurar os lotes e gerar ondas. Preferir uma thread por transiente e medir throughput no novo host. A estimativa ampliada não é a do fechamento nominal.

```bash
python3 -B tools/strongarm_compact_revalidation/campaign.py --check
python3 -B tools/strongarm_compact_revalidation/review_completed.py > /tmp/sram-review.json
```

Esses comandos são offline. Não reexecute a regressão para fechar o nominal. Os monitores e supervisores existentes fazem preflight, telemetria, análise e recibos da campanha já selada. Quando autorizado a reproduzir uma nova tentativa com diretório de saída próprio, o padrão é `nohup python3 -B <supervisor> --run >> campaign.log 2>&1 < /dev/null &`, `tail -F campaign.log` e `find <run> -name progress.jsonl -exec tail -n 1 {} +`. Contêiner ativo pode ser supervisionado novamente; onda concluída pode ser analisada sem simular. Interrupção antes de exportar exige nova tentativa do corner com diretório e nome Docker distintos, preservando o parcial. Não usar as opções de execução da campanha fechada como se fossem um runner de caracterização.

**Já implementado:** runner e contrato `tools/run_phase3.py` e `tools/phase3/`, fixture nominal, monitores, observadores StrongARM, revalidação e ferramentas de convergência. **A desenvolver:** benchmarks paramétricos nominais sobre o PEX congelado, busca de offsets de setup/hold, medição de potência em estados pareados, exportação de tabelas Liberty e harness OpenSTA. Reusar `measure_phase3_access_disable.py`, `phase3_rc_characterization.py` e os scripts de setup/hold do decodificador como metodologia, sem transferir seus valores. O [contrato](../phase3_characterization_contract.md) define unidades, medições e gates. Nenhum valor ausente deve virar zero ou tabela inventada.
