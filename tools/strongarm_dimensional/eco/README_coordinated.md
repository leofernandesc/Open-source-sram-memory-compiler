# ECO coordenado da SRAM 8×8

O SCLK24 passou TT e FF e falhou na leitura SS. A palavra armazenada era 0xA4 e o readback foi 0xFF. Em SS a folga entre SCLK e captura era de cerca de 141 ps, enquanto o pior bit exigiu 1,586 ns de SCLK até D válido. O dimensionamento parte dos arquivos e SHA-256 registrados em `dimensionamento.json`.

| Corner | atraso observado por par | WL7 estimada | SCLK estimado | menor tempo WL → SCLK | folga de D estimada |
|---|---:|---:|---:|---:|---:|
| SS | 130,8 ps | 56,852 ns | 57,841 ns | 988 ps | 649 ps |
| FF | 61,8 ps | 53,595 ns | 53,792 ns | 196 ps | 5,576 ns |
| TT | 86,2 ps | 54,777 ns | 55,218 ns | 441 ps | 3,868 ns |

O modelo usa a média medida dos pares e desloca as curvas antigas em primeira ordem. Em FF, o caso de 12 pares com o tap antigo perde cerca de 742 ps, comparados a aproximadamente 691 ps disponíveis entre WL7 e SCLK. O novo tap `n128` é 16 inversores antes de `n102`, com a mesma polaridade. Foi escolhido em vez de `n136`, que economiza somente oito inversores. O and3_4 de PCLK é mantido, com o gate de operação e a fase de captura original. Apenas sua entrada C passa para `n128`. O SCLK usa oito pares; a fase direta permanece na entrada B para desativar a saída, e READ_Q continua na entrada A. PRECH, WRITE e a captura mantêm seus taps originais. A carga acrescentada em `n128` pode influenciar as redes a jusante, por isso a extrapolação ainda requer PEX e medida de ambas as bordas nos três corners.

A margem de WE → WL durante escrita, estimada conservando as demais fases medidas, é de 2,534 ns em SS, 1,448 ns em FF e 1,874 ns em TT. O menor diferencial corretamente polarizado, estimado deslocando os recortes BL/BLB, é de 1,073 V, 0,362 V e 0,698 V respectivamente. São projeções, sujeitas aos novos parasitas do retap e do roteamento.

A campanha mantém 50 MHz. A ordem é físico/DRC/LVS, PEX e auditoria, depois SS → FF → TT. O supervisor só avança ao corner seguinte após aprovação causal do anterior. Reaproveita o observador de SCLK24 e registra as ordens locais de PRECH/WE/WL. O roteiro de 90 ns e seus checkpoints preservam a captura pública e os limiares elétricos. Os resultados cobrem uma escrita/leitura de 0xA4 no endereço 7. Cada corner tem limite de 30 min.

Os hashes vinculam as etapas concluídas. Use o mesmo comando `run` para retomar entre etapas ou completar análise offline após um transiente com recibo. Etapas parciais e transientes iniciados sem recibo ficam preservados para diagnóstico. As saídas têm limite de 120 MiB por corner e o ZIP numerado sai em Downloads, inclusive em falha.

```bash
cd ~/Open-source-sram-memory-compiler-leonardo
C=tools/strongarm_dimensional/eco/coordinated.py
P=build/phase3/sram8x8_clock_eco_coordinated
if python3 -B "$C" check; then
    nohup python3 -uB "$C" run >> "$P/campaign.log" 2>&1 &
fi
watch -n 10 "python3 -B '$C' status; tail -n 8 '$P/campaign.log'"
```
