# Revisão da caracterização compacta 4×8

O piloto `compact_sweep_004/TT-25ps-5ff` completou 884,5 ns em 3.351,98 s, com 53.516 amostras e pico de RSS de 1,80 GiB. Passaram as 49 verificações funcionais. A revisão independente confere os recibos e escreve em `build/phase3/compact_sweep_004_review1`.

## Classificação e referências temporais

O relatório derivado tem 516 valores medidos e 32 casos **ALREADY_VALID**, com **NO_TRANSITION** na janela CLK↑50→captura local. Nos quatro endereços, os oito bits das leituras 0xFF já estavam altos no extremo `mux_sa` e permaneceram acima de 1,7749 V nessa janela. Isso demonstra disponibilidade lógica no extremo observado. A latência de resolução do sense continua nula no JSON, com `status=NOT_CHARACTERIZED` no campo previsto pelo contrato e uma classificação explícita de cobertura. Conservar as 64 linhas de tOUT_SETUP e as 64 de tOUT_HOLD com os valores e limites inferiores originais.

O eixo da grade atual é a **rampa de CLK** de 25/50/100 ps por carga DATA de 5/10/20 fF. Ele cobre arcos relacionados ao clock na sequência de leitura ensaiada e observações de margens internas. Os controles, ADDR e fontes do host têm rampa programada de 50 ps. No piloto os cruzamentos 20→80% ou 80→20% mediram **15 ps em CLK** e **30 ps em CSb, OEb e WEb** nas bordas auditadas. Os relatórios guardam os tempos programados, efetivos, direção e cruzamentos em campos distintos. Os índices futuros da Liberty usam slew efetivo compatível com os limiares declarados. A causa do arco continua referenciada a 50%.

## Equivalência dos três pontos de 50 ps/10 fF

TT/SS/FF arquivados e piloto têm a mesma sequência **planejada** de operações, endereços, palavras e referências de idle/readback. A programação das escritas muda. A antecedência do controle passa de 3 para 5 ns, a da habilitação do host passa de 1,5 para 3,5 ns e o payload passa de 2,9 para 4,9 ns. A janela energética inteira de 20 ns passa de CLK↑−3,5 ns para CLK↑−5,5 ns. Os três conjuntos nominais estão, portanto, ligados à metodologia original.

| Família | Disposição |
|---|---|
| CLK→DATA, tACCESS e slew de DATA | Reuse os pontos válidos por corner, endereço, bit e polaridade com captura, origem da palavra e estabilidade verificadas. A referência CLK50 e os limiares são comuns. TT e FF têm oito leituras nominais verificadas. Para SS, use as linhas elegíveis da base e mantenha o histórico condicionado registrado por linha. A leitura SS c38 da onda original permanece indisponível. Confirme a comparabilidade da condição por arco antes de combinar tabelas. |
| Métricas internas | Reutilize as ondas nominais, SS condicionado e a integrada com seus identificadores de condição. A falta de vetor e os casos ALREADY_VALID mantêm resultados distintos. Complete somente combinações sem testemunha aplicável. |
| Energia e potência pareada | Preserve os valores publicados com a fase da janela, a história de escrita e o idle pareado originais. A igualdade de duração e estado inicial planejado não demonstra equivalência energética. Para uma série homogênea, primeiro reintegre as ondas existentes com janela comum e valide o estado, o isolamento e a metodologia do par. Para escritas com antecedência diferente, mantenha séries separadas e feche só os pontos necessários na condição da tabela. |
| Tri-state sob sonda | As observações existentes estão no slew efetivo de controle de 30 ps, com sonda e estado declarados. Os diferentes slews de CLK não criam novos índices de controle. Use os pontos nominais e os novos casos na mesma carga somente quando a janela de READ_Q e os critérios de condução/liberação forem equivalentes. |

## Continuidade

Termine o lote com **dois workers em núcleos físicos distintos**, 1 thread e 3 GiB por worker. Os 23 decks restantes representam cerca de **21,4 worker-horas** à taxa do piloto, ou **10,7 h ideais e ~14 h de reserva** em dois workers. Mantenha a reserva de 32 GiB e recalcule pelo primeiro par concorrente em SS/FF. Continue usando o launcher já preparado, que não precisou mudar.

Para tri-state, fixe CLK programado em 50 ps e cruze **TT/SS/FF × CSb/OEb/WEb × duas bordas sensibilizadas × dois níveis no pad × oito bits × três cargas (5/10/20 fF)**. Para cada controle relacionado, varie a rampa programada em 25/50/100 ps com os demais controles fixos e meça o slew do pad do próprio controle. As rampas lineares correspondem aproximadamente a 15/30/60 ps efetivos. Agrupe os três controles, ambas as bordas e níveis em cada deck com READ_Q e palavra estabilizados. Para 25 e 100 ps, são **18 pontos de deck agrupados** antes de ajustes por estado. Para 50 ps, complete só as lacunas da comparação, incluindo janelas de sonda, condições de condução, cobertura por estado e carga. Use as testemunhas existentes de corrente, TE_B, liberação e operação seguinte. Faça a campanha de turnaround e os casos em que CLK/READ_Q é o último enable em grupos próprios. A futura Liberty depende da qualificação de impedância e de cobertura em carga nominal.

As demais famílias e os eixos de setup/hold, Fmax/pulsos, potência, capacitância e SNM seguem a [matriz restante](phase3_candidate_480_v7_caracterizacao.md). O piloto e seu ZIP permanecem selados. A revisão derivada pode ser reproduzida por Python com a opção `--compare-nominal` de `tools/phase3/review_compact_sweep.py`. Os comandos de simulação permanecem os do runbook.
