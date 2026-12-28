# SRAM 4×8 — complementação elétrica v4

## Evidência reaproveitada

A auditoria local conferiu **46/46** entradas do manifesto da v3, **17/17** arquivos do recibo TT e reproduziu exatamente seu `analysis.json`. O TT original continua `INCONCLUSIVE`. Sua onda tem 20.173 amostras, terminou em 376,5 ns em 1.296,7 s e os quatro readbacks passaram. O arquivo `tt_v3_recovery.json` guarda hashes, resultados e proveniência. O CSV `tt_v3_recovered.csv` contém as 26 bordas recuperadas, entre 6,036 e 28,985 fF.

A potência estática depende da estabilização de `−VDD·I(VDD_SRC)` com o host desligado. A carga efetiva por pino vem da corrente do próprio ramo da sonda, com baseline por estado e sinal conforme a fonte. O declínio da corrente de alimentação naquela janela não invalida a carga de um ramo com estabilização, integração e isolamento comprovados. A recuperação verificou também alimentação, outros pads, correntes dos ramos quietos, host e sondas durante as janelas de baseline e integração, além dos quatro readbacks. Os dois valores diagnósticos de CLK, 65,382 e 65,264 fF, continuam sem valor publicável. A capacitância recuperada é efetiva no estado medido.

| Medida | Evidência de TT v3 | Janela v4 |
|---|---|---|
| Potência estática | 280,609 e 241,465 nW nas metades de 124–134 ns. Diferença de 13,95% em relação à primeira metade. A onda ainda cai perto de 140 ns. | Host desligado e CLK parado até depois de 260 ns. Medida em 250–260 ns. Ajuste empírico do trecho de 116–139,8 ns projeta diferença de 1,45% entre metades e excursão de 2,89%. A projeção dimensiona a espera. A qualificação exige os dados do novo transiente, com os limites originais de 2%/1 nW e 5%/2 nW. |
| CLK | Desvios de baseline de até 2,56 µA entre as janelas reprovadas. Em 155,9–157 ns o CLK baixo tem desvio abaixo de 0,1 µA após a mudança de CSb. É uma testemunha indireta da borda de descida. | Bordas em 271/283 ns, baseline posterior a +10–11 ns, com guarda contínua do baseline anterior até +11 ns. Compara 3/4 ns e 4/11 ns, ambas com o limite original de 2% ou 0,05 fC. O novo trecho verifica carga tardia e estabilização em ambas as bordas. |

## Escopo de execução

| Corner | Horizonte | Medidas novas | Tempo estimado |
|---|---:|---|---:|
| TT | 401,5 ns | 1 estática, 2 bordas de CLK e 4 readbacks. As outras 26 bordas vêm da v3. | 20–28 min |
| SS | 518,5 ns | 1 estática, 28 bordas e 4 readbacks. | 27–40 min |
| FF | 518,5 ns | 1 estática, 28 bordas e 4 readbacks. | 27–40 min |

São três transientes contínuos em série, com o mesmo prefixo até 108,5 ns, padrão de readback e condições de PDK, carga, rampa e tolerâncias. Estimativa total de **74–108 min**, ajustada a partir dos 21,6 min de TT v3. Tempo máximo de 75 min por corner, com uma CPU e 3 GiB de limite de memória por contêiner. A complementação TT economiza 117 ns frente ao deck completo v4. O custo e a estabilização de SS/FF precisam de confirmação.

O CSV consolidado mantém a origem de cada linha. `CHARACTERIZATION_GAPS` publica valores aprovados e permite seguir ao próximo corner. A campanha termina em `PARTIAL` (código 2) se chegar ao fim com lacunas. `FUNCTIONAL_FAILED` torna nulas as medidas daquele transiente e interrompe a campanha. `SIMULATION_FAILED`, `INVALID_EVIDENCE`, `INCOMPLETE` e `INTERRUPTED` também interrompem. Os valores TT recuperados mantêm a proveniência e o readback da v3. A retomada reaproveita recibos e reanexa a execução ativa. `retry --corner TT|SS|FF` exige tentativa incompleta ou interrompida e preserva o diretório anterior. O supervisor sela o ZIP de auditoria em Downloads.

## Execução e acompanhamento

```bash
cd ~/sram4x8-liberty-leonardo
p=build/liberty4x8_diagnostics_v4
if python3 -B tools/compact_liberty/diagnostics.py check --root "$p"; then
    nohup python3 -uB tools/compact_liberty/diagnostics.py run --root "$p" >> "$p/campaign.log" 2>&1 </dev/null &
fi
watch -n 10 'python3 -B tools/compact_liberty/diagnostics.py status --root build/liberty4x8_diagnostics_v4; tail -n 8 build/liberty4x8_diagnostics_v4/campaign.log'
```

Restauração da preparação em outro diretório, ou conferência sem gravação com `--dry-run`.

```bash
python3 -B tools/compact_liberty/prepare_v4.py build/liberty4x8_inputs build/liberty4x8_diagnostics_v4 \
  --v3-case build/liberty4x8_diagnostics_v3/TT \
  --v3-zip ~/Downloads/liberty4x8_diagnostics_v3_1796495357648765779.zip --dry-run
python3 -B -m unittest discover -s tools/compact_liberty -v
```

## Aplicação à 8×8

Dimensionar a janela estática por estado e corner, com o host desligado e o clock parado. Usar ondas disponíveis para estimar a cauda e aplicar os critérios à nova onda. Medir as correntes nas fontes de estímulo existentes. Em CLK, registrar baselines por borda e confirmar a integral até um platô efetivamente estável. Vincular cada medida a janela, estímulo, recibo e readback. Publicar lacunas por métrica e separar falhas funcionais de falhas de simulação. Os tempos e as capacitâncias da 4×8 pertencem à bancada da 4×8.
