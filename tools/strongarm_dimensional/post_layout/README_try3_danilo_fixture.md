# Try3 TT na bancada do Danilo

Uma tentativa diagnóstica de 90 ns e limite de 1.200 s. O controle executado neste notebook levou 839,71 s e sua waveform tem o mesmo SHA-256 do recibo histórico. A entrada de controle é verificada pelo recibo local e pelo Git. A cópia de `binding.spice` usada como `core.spice` é byte a byte idêntica ao binding oficial. O nó exclusivamente capacitivo permanece como extraído.

O arquivo `bench_control.spice` registra a bancada bem-sucedida. O diff de `bench.spice` se limita à instância XDUT com os 17 pinos reordenados, à lista de vetores salvos e às listas de exportação. Permanecem as opções KLU/Gear e tolerâncias, estímulos e rampas, switches, cargas, checkpoints de 26/46/66/86 ns, limite de 90 ns e marcadores do controle. As sondas try3 são passivas e vêm do mapa físico aprovado. A saída separa sinais públicos, seleção de WL e gates de saída dos controles internos, BL/BLB, captura, alimentação e armazenamento na linha 7.

A bancada escreve 0xA4 no endereço 7 e solicita a leitura no ciclo seguinte. Os diagnósticos reportam máximos e mínimos nas janelas históricas, com limites de 0,36/1,44 V. As palavras de armazenamento Q e QB na janela 42–45 ns e de readback na janela 62–65 ns saem no resumo. O resultado de conclusão do transiente é independente dos dados observados. O ensaio cobre a sequência curta dessa bancada e não qualifica funcionalmente toda a macro.

## Terminal

```bash
cd ~/Open-source-sram-memory-compiler-leonardo
C=tools/strongarm_dimensional/post_layout/try3_danilo_fixture.py
P=build/phase3/sram8x8_try3_danilo_fixture
if python3 -B "$C" check; then
    nohup python3 -uB "$C" run >> "$P/campaign.log" 2>&1 &
fi
watch -n 10 "python3 -B '$C' status; tail -n 8 '$P/campaign.log'"
```

A execução usa a mesma política de recursos e o mesmo ambiente do controle. `status` acompanha os marcadores amostrados, CPU, memória, swap e progresso. O runner guarda ondas parciais já exportadas e empacota evidências inclusive em timeout. O ZIP com manifesto interno é `~/Downloads/sram8x8_try3_bancada_danilo.zip`, com arquivo SHA-256 adjacente.
