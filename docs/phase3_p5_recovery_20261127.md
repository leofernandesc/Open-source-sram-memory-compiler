# P5 — retomada da potência quieta em 27/11/2026

O runner `tools/phase3_p5_power_quiet.py` agora aceita `--output-root` para criar uma nova campanha sem alterar os recibos anteriores. O preflight ainda confere PEX v6, binding, oito arquivos de entrada e 319 modelos antes de simular. A sintaxe foi verificada com preparação SS static em diretório novo; `py_compile` e `git diff --check` passaram.

| Ensaio | Estado observado | Evidência |
|---|---|---|
| FF P_IDLE, 8 threads | `INCONCLUSIVE`, retorno −2 após interrupção controlada. Sem waveform. | `build/phase3/p5_power_quiet_v6_fullcycle_20261125/threads8/idle/FF/receipt.json` e `ngspice.log`; entradas preservadas. O log terminou com referência aproximada de 50,0559 ns de 300 ns após 2566 s, sem erro do simulador. SHA-256 do log `b61cb4bf53adc5987e273aa2e1f41c50821bbdde2356f90d37e0f2c97865e50e`. |
| SS P_STATIC, 1 thread | `PROVISIONAL`, retorno 0; 0,233701 µW em 280–295 ns, 600 amostras; CLK=0 V, controles idle, VDD=1,8 V. | `build/phase3/p5_power_quiet_recovery_single_20261127/static/SS/receipt.json`; waveform SHA-256 `5ce738f1652b34ebd1af24461d339144d272d038ebb82bd546444103a4f17281`; 319 hashes de modelos, entradas preservadas, sem erros do simulador. |
| FF P_IDLE, 1 thread | `PROVISIONAL`, retorno 0; **138,792085 µW** em 270–290 ns, 1.171 amostras; CLK ativo, controles idle, VDD=1,8 V. | `build/phase3/p5_power_quiet_recovery_single_20261127/idle/FF/receipt.json`; waveform SHA-256 `122dfc26f95d48aed22e2255ed8b0b449d5b28c9ef9a46db7228b152ad20ef0f`; 319 hashes de modelos, entradas preservadas, sem erros do simulador. |
| FF P_STATIC, 1 thread | `PROVISIONAL`, retorno 0; **0,450985 µW** em 280–295 ns, 600 amostras; CLK=0 V, controles idle, VDD=1,8 V. | `build/phase3/p5_power_quiet_recovery_single_20261127/static/FF/receipt.json`; waveform SHA-256 `3af9ce5c55f9eb73d4ddeda07592cea54b76a7f7865a7c28f2b043bed851938f`; 319 hashes de modelos, entradas preservadas, sem erros do simulador. |

A tentativa FF estava ativa por cerca de 42 minutos e avançava lentamente; no momento da inspeção o host tinha swap quase cheia. Isso é uma correlação operacional, não um diagnóstico conclusivo de convergência. A execução foi interrompida porque o restante do transiente provavelmente excederia o timeout de 7200 s. Nenhuma potência FF foi inferida.

O SS static levou 1297,81 s e pico de RSS de 1.645.428 KiB. A potência é 9,0% superior ao piloto TT static de 0,214460 µW, em corners diferentes e com a mesma janela declarada; isso é apenas uma comparação entre pilotos.
O FF idle com uma thread levou 3515,69 s, pico de RSS de 1.644.664 KiB e completou 300 ns. O FF static levou 1202,10 s e pico de RSS de 1.649.140 KiB. As análises independentes reproduziram as médias dos recibos até 10⁻¹⁸ W. A diferença de desempenho entre os ensaios de uma e oito threads não está isolada de outros fatores do host. A matriz piloto de P_IDLE e P_STATIC cobre agora TT/SS/FF, mas continua `PROVISIONAL`: não fecha sweeps de domínio, timing, SNM ou Liberty.

Uma segunda leitura da onda SS pelo integrador reproduziu a média do recibo até a tolerância de 10⁻¹⁸ W. O runner também passou a aceitar recibos preparados antigos sem campo `threads`, usando uma thread nesse caso; a campanha nova registra explicitamente esse campo.
