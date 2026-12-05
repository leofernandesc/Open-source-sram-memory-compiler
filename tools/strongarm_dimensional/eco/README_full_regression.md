# Regressão da SRAM 8×8 com ECO coordenado

O candidato congelado tem 2.277 MOS, 18.874 resistores, 15.614 capacitores e 17 pinos. O GDS, binding RC, mapa de sondas e recibos físicos e dos pilotos SS/FF/TT são vinculados em freeze.json. A bancada usa o ngspice, opções, frequência de 50 MHz, slew de 50 ps, carga de 10 fF/bit, 1,8 V e 27 °C dos pilotos aprovados.

Há 34 ciclos em 690 ns. Após o idle inicial, são escritas oito palavras distintas e lidas em ordem inversa. A sequência se repete com seus complementos, seguida de idle com polaridade oposta à última leitura. São 16 escritas, 16 leituras, dois ciclos idle e 128 combinações endereço/bit/polaridade. Todas as linhas previamente escritas são observadas em Q/QB durante acessos às outras linhas. Para leituras há sondas nos acessos físicos da WL, nos gates do StrongARM, na entrada e no clock da captura e nos gates de PRECH. As margens observadas são causais para esta bancada.

Ownership é verificado pelos controles HOST_EN, WEAK_EN e TE_B, pelas correntes nas fontes HOST já existentes e pelo teste de idle com drive fraco oposto. O limite de 50 µA é aplicado nas janelas estáveis. Sobreposições de habilitação são verificadas ao longo da onda pelos cruzamentos declarados. O diagnóstico cobre os estímulos desta bancada. A bancada contínua tem um único tran de 690 ns e uma única exportação final com as 362 sondas. O log e a telemetria registram progresso durante o transiente. A tentativa anterior parou repetidamente em 26 ns, mesmo com código zero e marcador de exportação. A conclusão exige uma onda válida até 690 ns.

A ordem é SS → FF → TT, com aprovação obrigatória em cada corner. O mesmo comando reaproveita recibos válidos e completa análise offline faltante. Uma tentativa interrompida sem recibo permanece registrada e bloqueia a progressão. O teto é de 4 h e 700 MiB de saída por corner. Pelos tempos dos pilotos e pela taxa de amostras do SS interrompido, a ordem de grandeza é 2,5–3,2 h e cerca de 220 MiB de onda por corner. São extrapolações. O contêiner conserva 3.072 MiB de RAM e 512 MiB de swap. O diretório da tentativa anterior, seus recibos e ZIPs foram preservados. O ZIP numerado é produzido automaticamente, inclusive em parada, com recibos, cobertura, ondas, decks, binding e hashes.

```bash
cd ~/Open-source-sram-memory-compiler-leonardo
C=tools/strongarm_dimensional/eco/full_regression.py
P=build/phase3/sram8x8_clock_eco_coordinated_regression_continuous
if python3 -B "$C" check; then
    nohup python3 -uB "$C" run >> "$P/campaign.log" 2>&1 &
fi
watch -n 10 "python3 -B '$C' status; tail -n 10 '$P/campaign.log'"
```
