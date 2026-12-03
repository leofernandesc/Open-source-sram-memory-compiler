# Revalidação elétrica da SRAM compactada candidate_480_v7

Os seis transientes terminaram com código zero e exportaram as ondas até 250 ns ou 370 ns. **C250 passou em SS, TT e FF.** A integrada passou em SS e TT. Em FF, escrita, leitura, retenção e recuperação passaram, mas **ownership permaneceu inconclusivo no ciclo 8, bit 6**. O estado registrado pelo supervisor é `HALTED_INCONCLUSIVE`, com todos os corners executados e nenhum FAIL funcional registrado.

| Corner | C250 | Margem conjunta mínima C250, r05 → 480 (ns) | Margem D mínima integrada, r05 → 480 (ns) | Ownership integrado bruto → com complemento | Veredito integrado |
|---|---|---:|---:|---:|---|
| SS | PASS | 1,7225 → 1,7263 | 1,6962 → 1,6925 | 18/18 → 18/18 | PASS |
| TT | PASS | 4,5310 → 4,5298 | 4,5031 → 4,5101 | 17/18 → 18/18 | PASS |
| FF | PASS | 6,0671 → 6,0551 | 6,0352 → 6,0494 | 15/18 → 17/18 | INCONCLUSIVE |

Cada C250 confirmou seis escritas, 48 pares Q/QB e 32 caminhos. Cada integrada confirmou **9/9 leituras, 6/6 escritas com readback, 72/72 caminhos de leitura e recuperação e 48/48 pares Q/QB**. A diferença de margem mínima frente à r05 ficou entre −12,0 e +3,8 ps na C250 e entre −3,7 e +14,2 ps na integrada. A referência r05 fechou ownership integrado em 18/18 nos três corners após complemento.

## Ownership integrado

As evidências da nova geometria fecharam **TT c2 e FF c2/c10** pela metodologia complementar existente. O intervalo isolado foi de 1,996 ns em c2, com 104 amostras em TT e 105 em FF. Em FF c10, foram 97,642 ps com 16 amostras. Os sufixos quietos com DATA válido duraram pelo menos 17,993 ns. Os vereditos automáticos originais ficam nos recibos.

Em **FF c8**, a transição de leitura para escrita de `0x55` teve condução anterior e liberação verificadas, seguidas de **99,499 ps de isolamento** com 21 amostras. Após a tomada, `TE_B` do bit 6 ficou acima de 1,7897 V e a sonda fraca permaneceu desligada. O observador rejeitou a resposta de carga por **uma amostra nativa de polaridade**, 0,083 ps após o fechamento detectado. DATA mediu **1,800244 V**, a corrente do host foi **−243,69 µA** e a corrente terminal do DUT **−3,754 mA**. Na amostra seguinte, DATA caiu a 1,798425 V e a corrente do host voltou a ser positiva. A excursão total foi 1,7903 V e o sufixo quieto com DATA válido durou 17,914 ns. A r05 teve excursão e recuperação equivalentes no mesmo bit, com o sinal de corrente esperado em todas as 32 amostras ativas.

O caso de FF c8 envolve uma transição completa de DATA e 32 amostras de corrente do DUT acima de 50 µA. A prova complementar usada nos outros casos exige excursão residual e retorno ao piso na amostra seguinte para um bit sem resposta de carga reconhecida. A onda de c8 sustenta a liberação sob sonda e o retorno ao piso, mas o critério existente não fecha esse caso. A corrente terminal agrega contribuições e não identifica sozinha a origem do pico. **FF c8 permanece inconclusivo.**

## Comparação física e temporal

- **Área e extração.** A área caiu de 205.200 para 129.600 µm² (−36,8%), com 1.845 MOS nas duas geometrias. O PEX compactado tem 13.329 resistores e 12.314 capacitores. A capacitância incidente de SCLK passou de 179,43661 para 179,43320 fF.
- **SCLK.** O maior skew entre os oito ramos na integrada em SS/TT/FF passou de 0,520/0,549/0,608 para 0,520/0,551/0,593 ps. O maior atraso de um ramo em relação ao tronco ficou em 0,821 ps na integrada e 0,823 ps na C250 do candidato. Medições a 50% de 1,8 V, interpoladas entre amostras nativas.
- **BL/BLB, coluna 7.** O módulo do desequilíbrio extraído aumentou de 0,20268 para 0,84352 fF. O menor módulo de BL−BLB no disparo do sense 7, em todas as leituras de cada corner integrado, passou de 673,7/482,3/381,1 para 680,7/488,1/387,4 mV em SS/TT/FF. A maior mudança absoluta entre leituras correspondentes foi de 31,8 mV na integrada. Todas as leituras e polaridades observadas em C250 passaram.
- **Drivers WL reposicionados.** Na integrada, a variação de clock até o ponto de saída sondado, agrupando SS, TT e FF, foi de −1,5 a +8,9 ps em WL1, de −7,8 a −1,8 ps em WL2 e de −19,8 a −7,2 ps em WL3. No candidato, a propagação medida da entrada do driver até o ponto de saída ficou entre 0,201 e 0,390 ns nessas três linhas. As sondas históricas permitem a comparação clock→WL, e a medição entrada→WL usa as sondas novas.
- **Alimentação local.** Na integrada, os piores extremos observados nos StrongARM, em SS/TT/FF, foram VDD mínimo de 1,7800/1,7752/1,7700 → 1,7871/1,7839/1,7802 V e VSS máximo de 41,3/52,0/61,4 → 32,4/40,8/48,4 mV. A resistência efetiva DC caiu de 388,28–392,74 para 382,28–386,74 Ω em VDD e de 20,19–24,33 para 16,94–21,24 Ω em VSS. Os extremos da onda são locais aos pontos e janelas observados.

## Evidências e reprodução

- [Campanha](../build/phase3/strongarm_compact_revalidation_20261203/campaign.json) e [recibo integrado FF](../build/phase3/strongarm_compact_revalidation_20261203/integrated/FF/receipt.json). Foram conferidos todos os hashes registrados nos seis recibos, os hashes de onda e corrente dos seis transientes, o PEX e as referências usadas na comparação.
- [Análise agregada, com amostras nativas de FF c8 para as duas geometrias](../build/phase3/strongarm_compact_revalidation_review_20261203/analysis.json). Os diretórios originais guardam as ondas completas, vereditos brutos, complementos por bit, preflights e logs. O ZIP contém as seis execuções do candidato e a referência bruta necessária para rastrear o caso FF c8.
- Para reproduzir a análise no checkout com o acervo histórico e o PEX, execute `python3 -B tools/strongarm_compact_revalidation/review_completed.py`. A análise lê os artefatos existentes e escreve JSON na saída padrão. Nenhum transiente foi reexecutado.

O resultado é funcional para as fixtures e corners exercitados, com a pendência de ownership em FF c8. A caracterização elétrica e a Liberty continuam pendentes.
