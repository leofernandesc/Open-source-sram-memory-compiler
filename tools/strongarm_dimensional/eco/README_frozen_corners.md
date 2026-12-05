# SRAM 8×8 sclk24 congelada — SS e FF

O GDS, binding distribuído, mapa físico, recibos e identidade do binário constam de `freeze.json`. O GDS tem SHA-256 iniciado em `b535070d`, o binding em `0c815073` e o simulador em `a038cdf4`. O candidato tem 2.341 MOS, 19.254 resistores, 15.872 capacitores e 17 pinos públicos. DRC, LVS e PEX reutilizam os recibos já aprovados. TT já concluiu 90 ns, com SCLK local ≈56,598 ns, WL7 ≈55,467 ns, diferencial mínimo correto de 1,373 V, e margens mínimas de 2,488 ns para captura e 178 ps para retorno de PRECH.

Cada deck deriva diretamente do TT aprovado. Só mudam a seção do PDK e a lista de colunas impressas em cinco arquivos internos. O conjunto de nós salvos pelo ngspice, a topologia, os estímulos, as condições elétricas e os checkpoints de 26/46/66/86 ns são os mesmos. Os exports internos retêm os terminais físicos usados na análise e os sinais de escrita, captura e controles de apoio.

O observador usa o ciclo de leitura medido no CLK público. Para cada bit verifica escrita, retenção contínua de Q/QB até o fim do readback, DATA estável na janela da bancada, WL → SCLK → captura, polaridade e magnitude mínima de 5 mV em BL/BLB ao ativar o StrongARM, e D em nível válido e estável antes da captura. Para recuperação verifica a queda de SCLK antes da reativação local de PRECH e BL/BLB recuperados antes do próximo CLK. Usa os limiares históricos de 0,36/0,9/1,44 V. A janela de 56–57 ns foi meta de TT. O ensaio continua restrito à sequência de escrita/leitura de 0xA4 no endereço 7.

O supervisor executa SS e depois FF, um por vez, com teto de 30 min por corner. Um FAIL funcional com transiente completo fica no recibo e permite observar o outro corner. Resultado técnico incompleto ou tentativa interrompida bloqueia a progressão. Execute o mesmo comando para retomar. O supervisor verifica recibos, faz análise offline que estiver faltando e pula transientes concluídos. Os checkpoints são evidência parcial do transiente. O disco reserva 1.024 MiB para o sistema, 120 MiB por corner pendente e 80 MiB para ZIP. O teto de saída por corner aproveita a exportação seletiva. RAM e swap usam a política do piloto TT.

```bash
cd ~/Open-source-sram-memory-compiler-leonardo
C=tools/strongarm_dimensional/eco/frozen_corners.py
P=build/phase3/sram8x8_clock_eco_sclk24_ss_ff
if python3 -B "$C" check; then
    nohup python3 -uB "$C" run >> "$P/campaign.log" 2>&1 &
fi
watch -n 10 "python3 -B '$C' status; tail -n 8 '$P/campaign.log'"
```

O ZIP numerado em Downloads contém os decks, ondas, logs nativos, vereditos, recibos, scripts e hashes. Inclui referência aos artefatos físicos e ao executável pelo manifesto de congelamento.
