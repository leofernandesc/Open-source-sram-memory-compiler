# Handoff da SRAM 4×8 — macro_r05

## Fechamento funcional a 50 MHz — 2026-12-05

A `candidate_480_v7` tem **PASS no domínio operacional ensaiado**. Para
a escrita, o envelope testemunhado usa CSb/WEb com 5 ns de antecedência
programada e DATA válido ≥3 ns antes e ≥1 ns depois de CLK↑50, com o host
isolado até a liberação do DUT. SS c26 conjunto confirmou FF→00, as
capturas e o readback. FF c8 tem PASS derivado. Os recibos anteriores
continuam com os vereditos de origem. Veja o
[contrato operacional e evidências](docs/transferencia_sram_4x8/FECHAMENTO_FUNCIONAL_50MHZ.md).
As seções históricas a seguir permanecem como proveniência.

## Continuidade da caracterização elétrica — Danilo

Danilo assume as caracterizações elétricas restantes, com **cobertura
completa conforme a especificação técnica e o contrato de caracterização**.
As limitações computacionais do notebook de Leonardo não reduzem o escopo.
Evitar refinamentos de malha ou precisão que não melhorem a decisão técnica.

- Caracterizar setup/hold de ADDR, controles e DATA, com validação de
  captura, escrita, retenção, readback e handoff. Determinar Fmax, período
  mínimo e largura dos pulsos nas condições devidas.
- Completar tri-state/turnaround, os arcos e condições restantes de timing,
  energia, potência e SNM/Monte Carlo conforme a especificação. Distinguir
  os resultados da folha isolada dos resultados da macro. A cobertura de
  projeto inclui as profundidades exigidas, com caracterização pelo menos
  de 8×8 e 32×8.
- Consolidar as bibliotecas Liberty definitivas e verificá-las em OpenSTA
  depois que as tabelas e a validação funcional correspondentes estiverem
  disponíveis. Manter origens, condições e lacunas históricas separadas.

Use a [base elétrica versionada](characterization/phase3/sram4x8_nominal/base/database.json),
o [índice dos lotes](docs/transferencia_sram_4x8/LOTES.md) e o
[guia de restauração](docs/transferencia_sram_4x8/CONTINUIDADE.md).
A release da 4×8 preserva o lote físico 01, o PEX e os modelos pinados, os
lotes nominais e de SNM, os dois ensaios c26 e a auditoria funcional.
Restaure em diretório isolado e confira o sidecar SHA-256 e o manifesto
antes de usar os decks, ondas, sondas ou recibos. Para 8×8, 16×8 e 32×8,
reaplique as verificações de antecedência dos controles, seleção de
escrita e isolamento às suas próprias bancadas.

## Marco nominal de baixo custo — 2026-12-05

A base consolidada da `candidate_480_v7` está pronta para revisão dos arcos.
São 963 medidas no recorte nominal TT/SS/FF, com 115 pontos alternativos
e 92 nulos históricos preservados. Estática e capacitância efetiva estão
fechadas nesse recorte. SS tem 63 complementos com bordas públicas nominais
e história condicionada, além de 24 tEN sob sonda estendida. O c26 original
continua falha e o ownership integrado FF c8 permanece INCONCLUSIVO.

Comece pelo [fechamento nominal](docs/transferencia_sram_4x8/FECHAMENTO_NOMINAL.md)
e pelos [lotes](docs/transferencia_sram_4x8/LOTES.md). SNM estatístico da folha
isolada tem 200 pontos válidos em hold e read. A macro ainda requer cobertura
de setup/hold, Fmax, revisão para Liberty e as medições das profundidades maiores.
As seções seguintes registram a transferência física e os comandos históricos.


## Transferência formal — SRAM 4×8

A próxima pessoa responsável recebe a geometria congelada `candidate_480_v7`,
com a `macro_r05` de referência e o contorno de 500 × 290 µm de fallback.
O [guia de continuidade](docs/transferencia_sram_4x8/CONTINUIDADE.md)
é o ponto de entrada para restauração e fechamento dos itens 14–17.
O escopo é caracterização nominal simplificada em TT/SS/FF.

FF continua formalmente **INCONCLUSIVO** em ownership. No ensaio localizado,
a inversão do bit 6 desapareceu nas três malhas refinadas. Uma amostra com
polaridade incompatível apareceu no bit 0 somente na malha de 4 fs deslocada.
O readback passou nos quatro perfis. A dependência da malha não autoriza um
PASS formal nem exige repetir ownership para retomar a caracterização.
Consulte o [fechamento quantitativo](docs/transferencia_sram_4x8/plano_estendido.md).

## Compactação de nível 1 — 2026-12-03

- Candidato selecionado de **480 × 270 µm**, área de **129.600 µm²** (−36,8%), **DRC 0**, LVS único e **1.845 MOS**. O contorno de **500 × 290 µm** (−29,3%) permanece como fallback com os mesmos resultados de DRC, LVS e inventário de dispositivos. A `macro_r05` permanece como referência selada para os resultados históricos.
- O menor candidato mantém o escalonamento dos oito StrongARM, desloca a pré-carga, a matriz e três drivers WL e reconstrói a malha superior. As posições dos drivers de escrita e dos componentes digitais ativos foram preservadas. Os 14 acessos de sinal em met2 foram mantidos e os acessos de alimentação em met5 foram atualizados.
- **PEX do candidato `PASS_RC_STRUCTURE_DC_LVS`**, com 13.329 R e 12.314 C. SCLK de 179,43320 fF frente a 179,43661 fF na baseline. A assimetria BL/BLB melhorou em sete colunas e aumentou de 0,20268 para 0,84352 fF na coluna 7. Qualificação elétrica `NOT_CHARACTERIZED`. Esta rodada foi concluída sem transientes SPICE. [PEX auditado](build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/extracted_rc.spice) · [Manifesto](build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/manifest.json) · [Comparação](build/phase3/strongarm_area_l1_20261203/pex_480_v7/verified/comparison.json)
- [Relatório](docs/phase3_macro_r05_compactacao_nivel1_20261203.md) · [GDS](build/phase3/strongarm_area_l1_20261203/candidate_480_v7/sram_4x8.gds) · [LEF](build/phase3/strongarm_area_l1_20261203/candidate_480_v7/sram_4x8.lef) · [Recibo físico](build/phase3/strongarm_area_l1_20261203/candidate_480_v7/results.json) · [Reprodução](build/phase3/strongarm_area_l1_20261203/REPRODUCAO.md)

## Revalidação elétrica de candidate_480_v7

- Os seis transientes foram concluídos. C250 **PASS em SS, TT e FF**. Integrada de 370 ns **PASS em SS e TT** e **INCONCLUSIVE em FF**, com todos os testes de escrita, leitura, retenção e recuperação aprovados nos três corners.
- O complemento de ownership fechou TT c2 e FF c2/c10 nas ondas do candidato. FF c8, bit 6, segue inconclusivo por uma amostra de corrente de polaridade incompatível com o teste de carga na tomada pelo host. A cobertura integrada após complemento é SS 18/18, TT 18/18 e FF 17/18. A campanha está em `HALTED_INCONCLUSIVE`, sem corners pendentes.
- [Relatório final](docs/phase3_candidate_480_v7_revalidacao_20261203.md) · [Campanha e vereditos](build/phase3/strongarm_compact_revalidation_20261203/campaign.json) · [Análise offline e amostras de FF c8](build/phase3/strongarm_compact_revalidation_review_20261203/analysis.json)

- Os seis decks e o preflight conferem o PEX `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9` com 1.845 MOS, 13.329 R e 12.314 C. O binding renomeia nós sem alterar os cartões. As sondas vêm de `physical_probes.json`, com o ponto histórico de SCLK reconstruído por coordenada e sondas de entrada e saída para os quatro WL. Os 319 hashes de modelos SKY130A foram conferidos.
- Ordem **C250 SS → TT → FF**, seguida pela **integrada de 370 ns SS → TT → FF** após PASS nos três C250. Os decks preservam as condições e critérios históricos, incluindo o estímulo c12 da integrada e a guarda de 1,5 ns. Os observadores C250 leem arquivos históricos no checkout de Danilo. A integrada usa as cópias seladas no diretório da campanha.
- Um FAIL ou INCONCLUSIVE interrompe a progressão. O mesmo comando retoma a supervisão de um contêiner ativo ou a análise de uma onda já exportada. Um lançamento interrompido é registrado e fica preservado, sem relançamento automático. Os arquivos `launch.json`, `progress.jsonl`, `simulation.json`, `qualification.json`, `decision.json` e `receipt.json` ficam por fase e corner.
- `vs_macro_r05.json` compara margens, SCLK e skew, BL/BLB da coluna 7 no disparo, saída WL em relação ao clock, propagação WL local quando a sonda está disponível e extremos da alimentação local. A assimetria de capacitância e a resistência efetiva extraída ficam em `extracted_comparison.json`. A análise histórica cobre escrita, leitura, retenção, recuperação e ownership. Onde houver evidência própria da nova onda, `ownership_complementary.json` registra a prova adicional de liberação, isolamento, polaridade e retorno sustentado ao piso. Os vereditos brutos permanecem intactos.

### Reprodução e acompanhamento

Para analisar novamente os resultados existentes sem simular, execute `python3 -B tools/strongarm_compact_revalidation/review_completed.py` a partir da raiz do checkout. O supervisor reaproveita os seis recibos e encerra no veredito integrado FF. Os comandos usados para a execução da campanha estão abaixo.

```bash
cd /home/leofernandesc/Open-source-sram-memory-compiler-leonardo
run=build/phase3/strongarm_compact_revalidation_20261203
python3 -B tools/strongarm_compact_revalidation/campaign.py --check
nohup python3 -B tools/strongarm_compact_revalidation/campaign.py --run >> "$run/campaign.log" 2>&1 < /dev/null &
tail -F "$run/campaign.log"
```

Em outro terminal, a partir da raiz do mesmo checkout:

```bash
run=build/phase3/strongarm_compact_revalidation_20261203
watch -n 10 'find build/phase3/strongarm_compact_revalidation_20261203 -name progress.jsonl -exec tail -n 1 {} +'
cat "$run/campaign.json"
```

O supervisor usa Docker, a imagem EDA fixada e NumPy no host. A execução exige a branch `feature/phase3-infra-leonardo`. Para remontar somente os inputs offline em um checkout com o acervo histórico e o PEX, use `python3 -B tools/strongarm_compact_revalidation/compact_prepare.py` com o diretório de destino ainda ausente.

## Estado histórico da macro_r05

- Trabalhar em `feature/phase3-infra-leonardo`, HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33`. O trabalho experimental está no worktree e nos ZIPs locais. O checkout de Danilo é uma referência de leitura.
- `macro_r05` tem oito StrongARM de 11 MOS, 32 bitcells 6T e contorno de 540 × 380 µm. DRC zero, LVS e LVS DC do PEX com correspondência única.
- `PHYSICAL_UNIFORM_C250_PASS_TT_SS_FF`. Cada corner teve 6/6 escritas, 48/48 verificações Q/QB e 32/32 caminhos de leitura. Margens mínimas de TT, SS e FF de 4,531 ns, 1,722 ns e 6,067 ns. Consulte [o fechamento C250](docs/phase3_oito_strongarm_fisico_tt_ss_ff_20261202.md).
- Regressão integrada de 18 ciclos concluída em TT, SS e FF. Cada corner confirmou 9/9 leituras, 6/6 escritas com readback, 72/72 caminhos de leitura e recuperação e 48/48 verificações Q/QB. Ownership bruto em TT 17/18 (`INCONCLUSIVO`), SS 18/18 (`PASS`) e FF 16/18 (`INCONCLUSIVO`).
- **Ownership complementar fechado em TT c2 e FF c2/c10.** A prova sob sonda, o isolamento antes do host, o retorno ao piso de corrente e DATA estável satisfizeram os critérios físicos históricos. Cobertura complementar de 18/18 ciclos em TT, SS e FF. Os vereditos brutos de TT e FF permanecem `INCONCLUSIVO` pelo critério automatizado de excursão. [Auditoria e fechamento](docs/phase3_macro_r05_ownership_20261203.md#fechamento-complementar-de-ownership).
- Qualificação elétrica `NOT_CHARACTERIZED`.

## Identidade física

Os caminhos abaixo são relativos a `build/phase3/strongarm_uniform_physical_20261202/`.

| Vista | Arquivo | SHA-256 |
|---|---|---|
| GDS | `macro_r05/sram_4x8.gds` | `05196357a3e19f8f5548a06e2d7e16b5081f6e7a776c839a6e6891af512eb91f` |
| LEF | `macro_r05/sram_4x8.lef` | `c4361617edb9ae967985d4c16883d6791bd00bc5fdb98f46e19a7adff3d38814` |
| PEX | `pex_verified/extracted_rc.spice` | `431dc268ed230373408c6b5ebfb950fec9657267b42d46e1bd90f58a6c01e36a` |

O binding repete os 31.810 cartões X/R/C auditados em SS C250. O manifesto integrado sela as sondas, os decks e as cópias dos observadores históricos. A fixture roda a 1,8 V e 27 °C, com 370 ns, passo máximo de 25 ps e guarda de 1,5 ns. O pedido de idle em c12 move os controles alinhados de 247,0 para 247,5 ns, com a rampa de 50 ps preservada. Consulte `stimuli.diff`.

## Reprodução

Na raiz do worktree, com Docker, a imagem EDA fixada no manifesto e NumPy no Python local, confira o preflight sem simular.

```bash
python3 -B tools/strongarm_integrated/campaign.py --check
```

Comando histórico da campanha. Os três corners já têm recibos. O script confere os arquivos concluídos ao ser executado novamente.

```bash
cd /home/leofernandesc/Open-source-sram-memory-compiler-leonardo
nohup python3 -B tools/strongarm_integrated/campaign.py >> build/phase3/strongarm_uniform_integrated_20261202/campaign.log 2>&1 < /dev/null &
```

Acompanhe `campaign.log` e `TT/progress.jsonl`, `SS/progress.jsonl` ou `FF/progress.jsonl` em `build/phase3/strongarm_uniform_integrated_20261202/`. O contêiner ativo continua se o supervisor for encerrado. Use o mesmo comando para retomar a supervisão e a análise. Um corner efetivamente interrompido é registrado como inconclusivo e fica preservado. A retomada segue os corners pendentes. O ngspice exporta as ondas ao terminar o transiente. Uma interrupção antes da exportação pode deixar somente logs e telemetria.

## Evidência e próximos passos

1. Confira `campaign.json` e o `receipt.json` de cada corner. Revise nove leituras, seis escritas com readback, 72 caminhos D/Q/DATA, 48 verificações de armazenamento e 18 ciclos de ownership, além de recuperação, Hi-Z e handoff.
2. Consulte `historical_observer.json` para o veredito bruto e as janelas diagnósticas. `revised_ownership.json`, `analysis.json` e `cycles.csv` preservam as conclusões dos observadores aplicáveis e as suas evidências.
3. Preserve a evidência bruta e o recibo complementar de ownership. As ondas existentes fecham os três casos no escopo funcional. A caracterização elétrica e a Liberty continuam pendentes.

O pacote de preparação requer a geometria do ZIP `phase3_oito_strongarm_fisico_20261202.zip` nos caminhos originais. Os resultados de referência estão em `phase3_oito_strongarm_fisico_tt_ss_ff_20261202.zip` e no checkpoint SS. O checkout de Danilo só é necessário para remontar o conjunto com `prepare_integrated.py` ou para repetir o teste offline sobre a onda histórica com `test_preflight.py`. O script de campanha usa as cópias seladas no próprio worktree de Leonardo.
