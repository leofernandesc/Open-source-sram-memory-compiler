# SS — escrita com maior antecedência pública

O follow-up anterior comprovou 24/24 tEN sob sonda de 1 kΩ (2,920–2,991 ns), preservados em
`followup_preserved.json`. Em c26, o readback foi 0xF0. D50→CLK50 nos taps dos bits 0–3 foi
140,50–149,83 ps e nos bits 4–7 foi 47,36–54,75 ps. Estes são intervalos observados, não limites
caracterizados. TT/FF e o veredito nominal SS original não são reescritos.

Em um transiente SS, o ponto principal adianta CSb/WEb, endereço se necessário, payload e
fechamento do host em 2 ns, preservando a guarda antes do host, a fase de clock e o slew.
O ensaio prepara o mesmo estado lógico [0x00,0xFF,0xFF,0x00], DIN anterior 0xFF, Q de saída
0x00 e dois ciclos idle antes da escrita 0xFF→0x00 no endereço 2. Compõe-se um histórico
mais curto; a preparação lógica é equivalente, a trajetória analógica inteira é diferente.
O ensaio verifica seleção, DIN antes de WE, Q/QB e readback com os observadores existentes.
Depois de c29 equivalente, mede-se o bloco correspondente a c36–39 com quatro endereços e
idle pareado, recriando a trajetória de endereços. Um segundo ponto, adiantado em 1 ns,
restaura o estado de pré-escrita e tem readback e idle próprios. Nenhum ponto é tratado
como setup formal ou extrapolado a outra condição.

Para a energia de escrita com controle adiantado, a janela e seu idle pareado também
adiantam pelo mesmo offset. Ambas permanecem com 20 ns e incluem as duas bordas e todos
os estímulos daquela operação. Para as demais operações vale a fase da janela original.
Não há ativação da sonda fraca nem novo teste de tEN. Registre em qualquer comparação
que a janela da escrita adiantada tem fase distinta da nominal. A energia incremental
só é emitida quando o estado observado, a operação e o idle pareado passam. A falha de
um readback não autoriza substituir seus dados por observações de outro offset.
`schedule.json` registra cada condição. `metrics.csv` e `metrics_extensions.csv` ligam
pontos à condição pelo número de ciclo no identificador, e `result.json` conserva as evidências.

Condições: 50 MHz, duty 50%, 1,8 V, 27 °C, 50 ps, 10 fF/bit. Duração 706,5 ns,
estimativa de parede 43–53 min pelo follow-up de 640 ns. Mesmo monitor e mesmos limites
da campanha nominal. Run ativo é retomado pelo mesmo comando. Interrupção não
dispara relançamento. A análise reaproveita onda concluída se for interrompida só no pós-processamento.

Na raiz do checkout Leonardo:
```bash
r=build/phase3/strongarm_nominal_ss_antecedencia_20261203
python3 -B tools/strongarm_ss_advance/advance.py check
nohup python3 -B tools/strongarm_ss_advance/advance.py run >> "$r/advance.log" 2>&1 < /dev/null &
tail -F "$r/advance.log" "$r/SS/progress.jsonl"
```

O ZIP de resultados é escrito em Downloads ao encerrar. O ZIP de preparação contém recortes
nativos do follow-up, recibos, plano, deck, scripts e hashes. Nenhum SPICE é invocado no preparo.
