# SRAM 8×8 StrongARM — P0 implementado, P1 preparado

## Origem e escopo

| Entrada | Origem |
|---|---|
| Macro, folhas, buffers e lógica de fase | `candidate_480_v7/macro_reference.spice` autenticado pelo campo `reference_sha256` do manifesto do PEX. A referência SPICE está incluída no ZIP, no caminho original. Também pode ser restaurada pelo lote 02 da Release de transferência. Nenhum PEX é usado pelo piloto. |
| Decoder 3:8 pullup2 | Commit Danilo `83d19301d5aa05a3c44139ec7310c03dfa75968b`. `mos/inverter/nand/circuit` de `tools/phase6_decoder_electrical.py`, emissão de `candidate(depth,2)` de `tools/phase6_decoder_clock_gate_physical.py` e keeper 33 MOS de `cells/row_decoder/variants/keeper_0p84/row_decoder.spice`. A adaptação remove dependências de Magic/placement, recebe o keeper por conteúdo e devolve cartas elétricas idênticas às do original para 8/16/32. |
| Contrato digital e regressão | `rtl/sram_model.v`, TB e runner originais da 4×8 em `9405797`. O modelo emitido encapsula o modelo funcional parametrizado. |
| Modelos elétricos e estímulo | Imagem EDA por digest e manifesto de 319 arquivos SKY130A da nominal 4×8. Chave de host e opções de simulação seguem a nominal. |

A geração mantém a saída 4×8 byte a byte. Para 8/16/32 replica as linhas, liga cada saída do decoder ao qualificador e ao driver WL correspondente e acrescenta FFs de endereço ao mesmo relógio interno. A largura de dados e a periferia de coluna ficam em oito. Nenhum arquivo de folha foi alterado. A validação estrutural detectou quatro mutações de conexão. A regressão digital histórica executou 154.303 verificações, seis guardas de profundidade e seis mutações. O modelo emitido 8×8 cumpriu 19.187 verificações em 3.088 transações, cobrindo os oito endereços. 16×8 e 32×8 foram checados apenas estrutural e digitalmente.

## Reprodução

Na raiz da branch, com Docker, Python 3.11+ e NumPy local. O ZIP contém o SPICE de referência (~46 KiB), os scripts e os arquivos preparados em `build/phase3/sram8x8_pilot`. Os comandos abaixo usam um diretório novo para reprodução. Para executar a bancada já preparada, use `P=build/phase3/sram8x8_pilot` e passe direto ao preflight.

```bash
P=build/phase3/sram8x8_pilot_replay
python3 -B tools/strongarm_dimensional/generate.py 8 "$P/structure"
python3 -B tools/strongarm_dimensional/pilot.py prepare "$P/structure" "$P/pilots"
python3 -B tools/strongarm_dimensional/verify.py "$P"
```

## Pilotos TT → SS → FF

170 ns por corner, 1,8 V, 27 °C, período de 20 ns, duty 50%, rampa de 50 ps. Controles e endereço estabelecidos ~5 ns antes de CLK↑, host conectado ~4 ns antes. Dois ciclos idle inicializam o controle. As transações escrevem/lêem A5 na linha 0, FF e depois 00 na linha 7, e reconfirmam A5 após as escritas na outra linha. O runner observa READ_SELECT no clock do FF, READ_Q, WRITE_Q, PCLK, WL one-hot, WE, SCLK, BL/BLB por bit, D e clock dos FFs de escrita, DIN em WE↑, Q/QB e DATA após CLK↓. Os níveis 0,36/1,44 V, cruzamentos de 0,9 V e diferencial assinado de 5 mV são gates diagnósticos do piloto. As antecedências medidas descrevem somente este estímulo.

Cargas concentradas adicionadas ao esquemático apenas na cópia de simulação. BL/BLB 80 fF por linha com base no porte da incidência da compacta (~53/55 fF no bit 0) e folga para dobrar a profundidade. SCLK 180 fF aproxima a incidência extraída da 4×8 (179,43 fF). WL 15 fF, PCLK 20 fF e READ_SELECT 15 fF são proxies iniciais de fio/fanout; DATA mantém 10 fF/bit. Essas cargas se somam aos dispositivos das folhas. Servem ao diagnóstico e deverão ser substituídas por RC distribuído após integração física.

```bash
P=build/phase3/sram8x8_pilot
python3 -B tools/strongarm_dimensional/pilot.py check "$P/pilots"
nohup python3 -uB tools/strongarm_dimensional/pilot.py run "$P/pilots" >> "$P/campaign.log" 2>&1 &
tail -F "$P/campaign.log"
# Após o início de TT, ou substituindo TT pelo corner ativo
tail -F "$P/pilots/TT/ngspice.log"
docker ps --filter name=sram8-pilot --format '{{.Names}}'
# Use o nome listado para telemetria do contêiner
docker ps --filter name=sram8-pilot --format '{{.Names}}' | xargs -r docker stats --no-stream
```

Uma execução por vez e um núcleo. No perfil padrão, o cgroup limita a RAM do contêiner a 3.072 MiB e permite até 512 MiB de swap. O preflight exige 3.328 MiB de RAM disponível (3.072 − 512 + 768 de folga para o host) e 1.024 MiB de swap livre (512 para o contêiner mais reserva). Durante a execução registra uso do contêiner, RAM, swap, disco e tamanho de saída; encerra a tentativa sob pressão crítica do host ou limite de disco. O teto do cgroup contém consumo acima do previsto.

O disco exige 1.024 MiB de reserva mais 384 MiB por corner ainda não iniciado (2.176 MiB na fila completa). O orçamento considera 170 ns, passo máximo de 25 ps, vetores seletivos e espaço para passos adaptativos e logs. Há limite de arquivo e guarda por tentativa. Reserve inicialmente 15–40 min por corner, com timeout de 60 min. A primeira execução fornecerá o consumo medido.

Opcionalmente, passe o mesmo `--resources perfil.json` em `check` e `run`. O arquivo JSON aceita sobrescritas inteiras em MiB de `memory_mib`, `swap_mib`, `host_margin_mib`, `swap_margin_mib`, `disk_margin_mib` e `output_mib`, com limites validados. Exemplo sem uso de swap: `{"swap_mib": 0}`. O perfil escolhido fica registrado em cada lançamento.

O mesmo comando de execução reutiliza PASS verificados pelos hashes e analisa offline simulações completas com recibo de simulação. Falha comprovada ou tentativa incompleta interrompe a fila. Para uma nova tentativa deliberada, após conferir que o contêiner anterior não está ativo, prepare outro diretório com o mesmo `structure`; a bancada anterior fica disponível para análise. Cada execução grava `launch.json`, `simulation.json`, onda, log, `result.json` e `receipt.json`. O piloto não caracteriza setup/hold, mede margem com folga deliberada e aguarda execução elétrica.
