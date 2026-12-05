# Controle TT com a bancada original do Danilo

O commit `83d19301d5aa05a3c44139ec7310c03dfa75968b` arquiva a bancada `TT_control_probe_r7`. O recibo registra 652,535 s para o transiente de 90 ns. O controle usa o `core.spice` original, valida os hashes históricos e remove virtualmente os marcadores inseridos para conferir a igualdade byte a byte do restante da bancada. Preserva estímulos, condições iniciais, opções, sondas, checkpoints e exportações. O executável tem SHA-256 `a038cdf47d266a6251942cbb8036cfb35029d87513fec5cd21ae0987d1689d86` conforme o manifesto e o executável arquivados.

## Comparação offline

| Medida | Danilo | Try3 oficial |
|---|---:|---:|
| MOS | 2.213 | 2.239 |
| Resistores | 23.941 | 18.615 |
| Capacitores | 15.180 | 15.354 |
| Nós internos rotulados sequencialmente | 11.538 (`rc*`) | 10.233 (`pnode*`) |
| R mínimo–máximo | 0,0804 Ω–2,809 GΩ | 0,0979182 Ω–8,800 GΩ |
| Resistores ≤ 1 Ω | 1.793 | 1.028 |
| Ilha sem referência DC | `rc11537` | `pnode10232` |
| Capacitores incidentes na ilha, total e não nulos | 21 e 18 | 22 e 18 |
| Capacitância incidente na ilha | 48,04388 fF | 46,68029 fF |

Ambos os cores seguem os blocos MOS, C, R, C e usam os mesmos quatro modelos de MOS, com ordens de instâncias e pinos diferentes. Todos os MOS trazem AD/AS/PD/PS/W/L numéricos. L vai de 0,15 a 0,50 no original e é 0,15 na try3, nos valores escritos nas cartas. A comparação por componentes resistivos encontra VDD e VSS separados em ambos. Na cópia da try3 do último piloto, o resistor adicional de 1 GΩ referencia a ilha e aparece em um quinto bloco. O recibo original registra a conclusão da bancada do Danilo com a ilha capacitiva presente. Contagens e extremos descrevem a rede, sem medir o condicionamento da matriz ou identificar a causa do timeout.

## Execução no checkout Leonardo

```bash
cd ~/Open-source-sram-memory-compiler-leonardo
C=tools/strongarm_dimensional/post_layout/danilo_control.py
P=build/phase3/sram8x8_danilo_tt_control
if python3 -B "$C" check; then
    nohup python3 -uB "$C" run >> "$P/campaign.log" 2>&1 &
fi
watch -n 10 "python3 -B '$C' status; tail -n 8 '$P/campaign.log'"
```

A política reutiliza a imagem Docker e o perfil do último piloto try3. O controle usa um CPU, 3.072 MiB de memória no contêiner, até 512 MiB de swap e o mesmo orçamento de disco. Há uma tentativa, com timeout do simulador em 1.200 s e tempo adicional para encerramento e ZIP. O runner registra os marcadores de carregamento, solicitação do transiente, retorno do transiente e exportação. A conclusão do ponto de operação vem do diagnóstico nativo do ngspice. Tempos de primeira observação são amostrados a cada 5 s. Eventos na mesma amostra não têm duração resolvida e a ausência de mensagem nativa de início não estabelece quando o ponto de operação começou. O tempo entre fim do ponto de operação e fim do transiente inclui as exportações intermediárias da bancada. `status` mostra estágio e telemetria ou o resultado final.

A execução gera `~/Downloads/sram8x8_danilo_tt_controle.zip` e o SHA-256 adjacente, inclusive em timeout. O ZIP inclui os arquivos originais, a bancada instrumentada, os resultados, as ondas que tiverem sido exportadas, os scripts e os recibos. Se concluir, o teste demonstra que o ambiente atual executa a referência histórica. Se também parar antes de carregar, a diferença entre os dois cores segue insuficiente para explicar o comportamento. Em ambos os casos, a comparação é entre duas bancadas distintas.
