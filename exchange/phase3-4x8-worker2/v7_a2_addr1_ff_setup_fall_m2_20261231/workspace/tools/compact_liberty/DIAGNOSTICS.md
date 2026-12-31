# Diagnóstico 4×8 v3

## Auditoria do TT v2

A referência é o ZIP nominal `phase3_candidate_480_v7_nominal_acesso_io_potencia.zip` em `build/liberty4x8_inputs`. O arquivo foi conferido pelo sidecar SHA-256 e os decks/bindings pelos recibos dos corners. O SHA-256 do PEX físico continua `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`, conforme o recibo nominal. O `binding.spice` consumido pelos decks é idêntico byte a byte no nominal, na v2 e na v3 nos três corners, com SHA-256 `501cae6ba92e84fa20a446ddb8abd6035045b5df958e54fcfa7c7bc6586f60be`.

| Aspecto | Nominal e v2 | v3 |
|---|---|---|
| Inicialização | VDD rampa 0 → 1,8 V em 1 ns, VSS em 0 V, CLK/ADDR0/ADDR1/hosts em 0 V, CSb/OEb/WEb em 1,8 V. Sem `.ic`, `.nodeset` ou UIC. | Mesma inicialização. |
| Numérico | ngspice 44.2 pinado, KLU, Gear, `reltol=1e-4 vabstol=1e-8 iabstol=1e-12`, 27 °C, `.tran` via controle com passo pedido de 10 ps e máximo de 25 ps. Nominal de 886,5 ns, v2 de 376,5 ns. | Mesmas opções. Piloto de 3 ns e campanha de 376,5 ns. |
| Estímulo | A v2 preserva o prefixo nominal até 108,5 ns. Depois insere as janelas de estática e de sondas, retira cinco idles e retoma a sequência nominal de 206,5 ns, deslocada em +70 ns. | Todas as coordenadas PWL da v2 foram mantidas, incluindo rampas de 50 ps e platôs. Piloto e TT completo diferem apenas no horizonte. |
| Instrumentação | A v2 trocou a seleção de vetores e deslocou as seis fontes de entrada para nós `SRC_*`, intercalando seis fontes ideais de 0 V. Os medidores nominais de DATA/host e a carga de 10 fF por bit permaneceram. | Restabelece a ligação nominal direta aos pads. Exporta `i(V_CLK)`, `i(V_CSb)`, `i(V_OEb)`, `i(V_WEb)`, `i(V_ADDR0)` e `i(V_ADDR1)`. |

`pnode6996` aparece em 27 cartões capacitivos do binding, inclusive acoplamentos a VDD e a VSS. Os logs de inicialização nominais TT/SS/FF também apresentam matriz singular nesse nó e falhas de dynamic gmin, true gmin e source stepping. Os três transientes nominais atingiram 886,5 ns. O TT v2 avançou até 1,0408216 ns em 3.293,4 s e abortou com `Timestep too small` em `v_sense_addr1#branch`, logo após a rampa de VDD e antes da primeira borda de CLK em 10 ns. O ngspice gravou exportações parciais e devolveu código 0. A cadeia de fontes em série aumentava a matriz em seis nós e seis incógnitas de corrente, embora fixasse as mesmas tensões nos pads. Sua retirada testa uma hipótese de convergência. O nó singular e o ramo reportado localizam os sintomas observados.

Em uma fonte de estímulo de pad para GND, o ngspice mede a corrente entrando no terminal positivo. A corrente entregue ao pad é `-i(V_*)`, equivalente à corrente dos medidores em série orientados de `SRC_*` para o pad na v2. DATA mantém `-i(V_DUTn)`. As cargas de subida e descida conservam os respectivos sinais e a divisão usa o swing assinado de cada borda. O resultado é uma carga efetiva no estado desabilitado, dependente do estado e da janela. Use a capacitância geométrica do PEX como uma grandeza separada.

O monitor agora registra as mensagens fatais e o estágio `SIMULATOR_ERROR` mesmo com código 0 e exportações presentes. A análise da campanha classifica essa tentativa como `SIMULATION_FAILED`. As advertências de stepping continuam no log. Ondas parciais ficam arquivadas e as medidas ficam nulas.

## Janelas e critérios preservados

- Estática em 124–134 ns, CLK parado, CSb/OEb/WEb altos, último endereço retido e host desligado. Integração de `-VDD·I(VDD_SRC)`. As metades devem concordar em 2% ou 1 nW e a excursão total deve ficar dentro de 5% ou 2 nW.
- Sondas de 145 a 266,55 ns. CLK excita o chip desabilitado. Cada borda exige pad a até 10 mV dos platôs, três amostras nativas por janela, correntes de baseline estabilizadas e guarda de 50 µA nos ramos monitorados. São mantidas a rampa de 50 ps no baseline e a tolerância de 2% ou 0,05 fC entre as integrais de 3 e 4 ns. Cada grade integra com seu endpoint e com o fim da rampa como nó explícito.
- A bancada desabilita o host em 271 ns, restaura os níveis necessários em 272 ns e retoma a sequência em 276,5 ns. Os quatro readbacks exigem todas as amostras da janela válidas, com endereço e host conferidos. Se estática ou readback falhar, as capacitâncias ficam nulas. Valores com guarda de borda reprovada ficam nulos.
- As duas exportações são verificadas pelos hashes, pelo tempo nativo e pelos vetores compartilhados. O piloto requer ambos os arquivos completos até 3 ns e confere os níveis de alimentação, controle e host no último meio nanossegundo. O piloto publica zero medições de caracterização.

## Comandos

A preparação offline já está em `build/liberty4x8_diagnostics_v3_pilot` e `build/liberty4x8_diagnostics_v3`. Execute o bloco do piloto em um terminal. Pressione Ctrl+C para sair do `watch`; o supervisor continua em background.

```bash
cd ~/sram4x8-liberty-leonardo
p=build/liberty4x8_diagnostics_v3_pilot
if python3 -B tools/compact_liberty/diagnostics.py check --root "$p"; then
    nohup python3 -uB tools/compact_liberty/diagnostics.py run --root "$p" >> "$p/campaign.log" 2>&1 </dev/null &
fi
watch -n 10 'python3 -B tools/compact_liberty/diagnostics.py status --root build/liberty4x8_diagnostics_v3_pilot; tail -n 8 build/liberty4x8_diagnostics_v3_pilot/campaign.log'
```

Execute o bloco completo somente após revisar o `PASS` e o ZIP selado do piloto. O supervisor exige o recibo TT e compara o deck e os hashes de entrada antes de lançar a campanha. TT → SS → FF avançam serialmente enquanto o corner anterior passa.

```bash
cd ~/sram4x8-liberty-leonardo
p=build/liberty4x8_diagnostics_v3
if python3 -B tools/compact_liberty/diagnostics.py check --root "$p"; then
    nohup python3 -uB tools/compact_liberty/diagnostics.py run --root "$p" >> "$p/campaign.log" 2>&1 </dev/null &
fi
watch -n 10 'python3 -B tools/compact_liberty/diagnostics.py status --root build/liberty4x8_diagnostics_v3; tail -n 8 build/liberty4x8_diagnostics_v3/campaign.log'
```

`check` verifica os insumos offline. `run` verifica os 319 modelos no contêiner pinado, reusa recibos selados e reanexa ao contêiner ativo se o supervisor anterior saiu. Após interrupção sem erro explícito, `retry --root "$p" --corner TT` arquiva a tentativa e rearma o caso para o mesmo comando `run`. Use SS/FF apenas no diretório completo. Uma falha numérica pede revisão offline. O supervisor publica ZIP de auditoria e sidecar SHA-256 em Downloads, com evidências brutas, recibos, código e lacunas no CSV completo. O pacote histórico da v2 permanece em Downloads.

## Custo e verificação offline

O TT nominal passou de 2,66 ns aos 150 s e de 10,69 ns aos 180 s. Use **3–5 min** como estimativa inicial para o piloto, com limite de **10 min**. A campanha de 376,5 ns tem estimativa de **22–40 min por corner** em condições comparáveis, cerca de **66–120 min** para os três, e limite de **75 min por corner**. A estimativa depende de convergência. Cada transiente é contínuo, usa uma CPU, 3 GiB de RAM no contêiner e até 512 MiB adicionais de swap. A execução reserva 3 GiB de disco e evita sobreposição com outra campanha SRAM.

```bash
python3 -B -m unittest discover -s tools/compact_liberty -v
python3 -B tools/compact_liberty/prepare.py build/liberty4x8_inputs build/liberty4x8_diagnostics_v3_pilot --pilot --dry-run
python3 -B tools/compact_liberty/prepare.py build/liberty4x8_inputs build/liberty4x8_diagnostics_v3 --dry-run
```

Para executar o piloto TT durante a campanha da 8×8, acrescente `--allow-parallel-pilot` ao comando `run` do piloto. A opção mantém o bloqueio contra outro diagnóstico compacto e é recusada para a campanha completa.
