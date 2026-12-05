# Caracterização nominal 4×8 — consolidação pós-transferência

> Este documento preserva a consolidação anterior e seus vereditos brutos.
> A atualização está no [fechamento de baixo custo](FECHAMENTO_NOMINAL.md).


Identidade congelada: candidate_480_v7, PEX `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`. Os ensaios trabalharam em 1,8 V, 27 °C, 20 ns, duty 50%, rampa de 50 ps e 10 fF/bit. `consolidado.json` ancora os pontos no recibo, SHA-256 da onda e `schedule.json` de cada execução. Os CSVs `medicoes.csv`, `cobertura.csv` e `lacunas.csv` são projeções para consumo posterior, em SI. Cada linha distingue fonte, veredito bruto, caso e condição. As lacunas permanecem sem valor.

| Origem | Escopo verificado | Limite de cobertura |
|---|---|---|
| TT e FF originais | Cada um com 8 tACCESS, 64 clock-to-DATA e 64 slews, 48 tEN e 48 tDIS, oito ciclos de energia de leitura, quatro de escrita e 12 idles. PASS na bancada nominal. | O PASS nominal de FF não muda o ownership formal INCONCLUSIVO da regressão integrada. |
| SS original | 6 tACCESS, 48 clock-to-DATA/slews, 24 tEN, 48 tDIS, quatro energias de leitura, duas de escrita e sete idles. | 87 linhas sem valor (inclui energia e potência, bruta e incremental). c26 gravou F0 em vez de 00. O estado incorreto contaminou readbacks e idles. Veredito NOT_CHARACTERIZED. |
| Follow-up de SS | 24 tEN pendentes observados na janela estendida sob sonda de 1 kΩ, 2,920–2,991 ns. A escrita c26 original reproduziu 0xF0. | Preserva as 24 ausências no CSV bruto original. As novas observações só valem para a janela estendida. |
| SS com antecedência | As escritas no endereço 2 com +2 ns (c12) e +1 ns (c31) passaram DIN, retenção e readback. Recuperou 5 acessos e 40 clock-to-DATA/slews em condição alternativa, quatro energias de leitura e seis idles. | Dois ciclos de energia de escrita válidos (c12 com +2 ns e c15, equivalente ao c29 original, com temporização nominal e histórico reconstituído). c31 sem potência ou energia publicável. |

No ensaio com antecedência, **a escrita de preparação c26 no endereço 3 continuou incorreta sob temporização original**. Pretendia-se 0x00, mas o observador leu todos os D de captura altos no readback c28 (palavra 0xFF no caminho de leitura). O estado não bateu com a pré-condição do idle c30, que foi rejeitado. A escrita seguinte c31 no endereço 2 com +1 ns passou o readback, mas sua energia bruta e incremental e suas potências associadas foram rejeitadas pelo par inválido. O CSV conserva os nulos. A aprovada c12 com +2 ns teve 10,133 pJ brutos e 7,295 pJ incrementais, para a janela de 20 ns deslocada junto com seu idle. Esta fase da janela difere da original. Não misturar pontos para preencher a tabela nominal de SS.

O follow-up histórico mediu 47,36–54,75 ps de D50→CLK50 nos bits 4–7 em c26, que retiveram DIN alto. A nova bancada mediu aproximadamente 1,032–1,040 ns (+1 ns externo) e 2,042–2,050 ns (+2 ns externo) nesses bits. São taps observados em dois pontos que passaram, sem fronteira PASS/FAIL formal ou caracterização de setup. O histórico mais curto e a janela de energia deslocada ficam explícitos na condição. **SS não está integralmente caracterizado.**

## Próximo responsável

Antes de repetir energia de escrita em SS, caracterize setup **e** hold públicos, separando dados e controles, riser/faller e estados anteriores. Use referência CLK↑50, brackets PASS/FAIL, margem segura da variável oposta e testemunhas de endereço, DIN antes de WE, retenção e readback. Depois escolha um ponto operacional com folga, reproduza inicialização e readback do endereço 3, verifique Q/QB reais no idle pareado e refaça somente as escritas/energias pendentes. Use a [continuidade](CONTINUIDADE.md) para o checklist de acesso, potência, SNM e Liberty/OpenSTA.

## Artefatos

[Release de transferência](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/tag/sram4x8-phase3-transfer-20261203). Os ZIPs novos mantêm os nomes compatíveis com seus recibos e cada um tem sidecar SHA-256.

- `phase3_candidate_480_v7_nominal_acesso_io_potencia.zip`: caminhos a partir de `build/phase3/strongarm_nominal_access_power_20261203`. Extraia em diretório de inspeção, rode `sha256sum -c SHA256SUMS` nele e restaure os membros ausentes sob essa raiz. Não sobrescreva os presentes.
- `phase3_candidate_480_v7_nominal_SS_followup.zip` e `phase3_candidate_480_v7_SS_antecedencia_resultados.zip`: caminhos relativos ao checkout. Restaure seletivamente com o verificador do [guia](CONTINUIDADE.md).
- `phase3_candidate_480_v7_nominal_consolidado.zip`: CSVs, JSON, relatório, recibos e código de consolidação, sem duplicar ondas. Reproduzir a partir dos recibos restaurados com `python3 -B tools/strongarm_ss_advance/consolidate.py` em diretório de saída ainda ausente.

Nenhum SPICE ou alteração de layout nesta consolidação.
