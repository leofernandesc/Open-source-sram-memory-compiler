# SRAM 8×8 try3 — validação funcional RC

Bancada de 170 ns, 50 MHz, 1,8 V, 27 °C e rampa de 50 ps. Mantém o histórico P1, as cargas externas de 10 fF/bit e as chaves do host. O binding RC aprovado substitui o esquemático e os proxies de carga internos. Fontes ideais de 0 V em série com o host e o DUT medem corrente sem alterar os estímulos.

As sondas cobrem o clock e READ_SELECT no FF, READ_Q nos consumidores, PCLK no decoder e no qualificador da linha 7, WL nos gates das células dos endereços exercitados, SCLK nas oito caudas, BL/BLB nas entradas dos StrongARM, captura de escrita e saída, Q/QB e DATA. PCLK tem 366,71 fF no PEX. O relatório preserva o diagnóstico P1 de READ_Q em CLK↑ + 1 ns e usa a sequência causal para o veredito RC de leitura. O diferencial assinado mantém o limiar de 5 mV e é verificado no SCLK50 local de cada coluna. A escrita verifica DIN antes de WE20. A retenção cobre palavras inicializadas e o readback cobre os endereços 0 e 7. Ownership observa TE_B, sobreposição com o host e correntes nos ciclos; a guarda em regime é 50 µA no host. Não há estímulo oposto de alta impedância nem transferência ativa para um novo teste de ownership certificado.

## Executar e acompanhar

Na raiz do checkout na branch feature/sram8x8-strongarm-leonardo:

```bash
C=tools/strongarm_dimensional/post_layout/campaign.py
P=build/phase3/sram8x8_try3_functional
python3 -B "$C" check "$P" &&
nohup python3 -uB "$C" run "$P" > "$P/campaign.log" 2>&1 &
```

Em outro terminal, na raiz do checkout:

```bash
watch -n 10 'python3 -B tools/strongarm_dimensional/post_layout/campaign.py status; tail -n 6 build/phase3/sram8x8_try3_functional/campaign.log 2>/dev/null'
```

O preflight confere GDS, PEX, binding, scripts, estímulos, os 319 hashes SKY130A e os recursos. O perfil padrão da campanha mostra a RAM disponível sem bloquear a partida e exige 1.024 MiB de swap, e para três corners pendentes exige 2.176 MiB de disco. Há um worker por vez, guarda de pressão do host e cgroup de 3 GiB de RAM com até 512 MiB de swap.

TT → SS → FF. O supervisor ignora corners com PASS e recibo íntegro, pode completar análise de saída já registrada e bloqueia a progressão na primeira falha ou tentativa sem recibo de simulação. Nenhum retry automático. Os artefatos e os logs permanecem locais. A estimativa de espaço usa 215 vetores seletivos; o consumo e o tempo do RC só serão medidos na execução.

A fila gera automaticamente Downloads/sram8x8_try3_funcional.zip e o sidecar SHA-256 ao completar os três corners ou emitir um recibo de falha. Pode-se empacotar os corners que já têm recibo com:

```bash
python3 -B tools/strongarm_dimensional/post_layout/campaign.py zip
```

O ZIP contém decks, binding, ondas, scripts, resultados, logs ngspice e recibos por corner. Para arquivar outro estado da campanha, forneça um novo caminho com a opção --zip.
