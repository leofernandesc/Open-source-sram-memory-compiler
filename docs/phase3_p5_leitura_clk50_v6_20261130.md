# P5 4×8 v6 — timing de leitura referido ao CLK50 público

Em 30/11/2026, a reanálise das ondas físicas de 370 ns recuperou atraso e slew para todos os 16 pares bit/polaridade em TT, SS e FF. Os pilotos de 25/11 contaram o tempo desde o início da rampa de CLK na fixture. Nas 54 bordas públicas medidas, o cruzamento de 50% ocorreu 25,000 ps depois (variação inferior a 0,001 ps). O slew de CLK entre 20% e 80% mediu 30,000 ps, com a mesma precisão, para a rampa de 50 ps entre os trilhos. O período foi 20 ns, a alimentação 1,8 V, a temperatura 27 °C e a carga externa 10 fF por bit.

| Corner | CLK↓50 → DATA50 mín.–máx. (ps) | Slew DATA↑ 20–80% mín.–máx. (ps) | Slew DATA↓ 80–20% mín.–máx. (ps) | CLK↑50 → palavra válida máx. (ns) |
|---|---:|---:|---:|---:|
| TT | 509,917–564,701 | 101,059–116,428 | 44,655–50,515 | 10,627 |
| SS | 764,890–841,222 | 134,709–155,344 | 61,980–68,433 | 10,926 |
| FF | 371,108–412,783 | 81,163–93,460 | 35,507–41,365 | 10,465 |

Cada corner contém nove leituras funcionais, 26 subidas e 22 descidas de DATA. Para medir cada transição, o extrator confirma o estado de leitura e os dois drivers de host desligados na janela da descida de CLK, interpola os três limiares entre amostras nativas, exige cruzamentos únicos e confere DATA50 com o piloto selado. O último limiar precisa anteceder ou coincidir com a validade registrada pelo observador. O acesso à palavra usa o último instante de validade dos oito bits. Em cada corner, 24 observações permaneceram no trilho esperado durante a janela. Seus campos de atraso e slew ficam vazios no CSV. O JSON guarda os pares de tempos nativos que delimitam os cruzamentos. [Medições por ciclo e bit](../build/phase3/p5_read_arcs_v6_20261130.json)

O relatório vincula cada onda, fixture, recibo de simulação, preflight e observador por SHA-256 ao piloto selado. A identidade física inclui a PEX v6 `a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f` e o binding `3b6f7205476b79d02754ba081a7d2eb2ef9d372670daf26067d3d0cb5745e76d`. A exportação com `--public-clk50` recalcula o relatório antes de publicar o CSV. Substitui as observações antigas de tACCESS e tCLK_TO_DATA por aquelas com referência CLK50 e acrescenta 216 linhas de slew. Total local de 1.123 observações, 819 com valor e 304 ausentes. SHA-256 do relatório de leitura `2f430306545f4c6af304b1e4a23e4fe87d7f051d9d287cae7c202007b46d2f51`. SHA-256 do CSV `f1a68e2f82efc83ce75f1c6ccf2abe317a3ccfa8c9a73479983b2216f5b9728a`. [Manifesto de exportação](../build/phase3/p5_metrics_export_20261130_clk50/manifest.json)

Para reproduzir a partir da raiz de `projeto-sram`, com os replays selados presentes, gere o relatório padrão uma vez com `python3 tools/phase3_p5_read_arcs.py`. Com o relatório já disponível, estes comandos verificam a reprodução e escrevem a exportação em um diretório novo.

```bash
p5_replay_dir=$(mktemp -d)
python3 tools/phase3_p5_read_arcs.py --output "$p5_replay_dir/read_arcs.json"
cmp "$p5_replay_dir/read_arcs.json" build/phase3/p5_read_arcs_v6_20261130.json
python3 tools/phase3_p5_collect_metrics.py --public-clk50 "$p5_replay_dir/export"
```

A cobertura se limita a um ponto de slew e carga por corner. A Liberty pública continua em `PENDING_CHARACTERIZATION`. Faltam o domínio aprovado e sua varredura, fronteiras públicas de setup/hold, cobertura de habilitação e liberação do barramento, validação dos modelos de potência e comparação STA × SPICE com tolerância acordada. P5 também depende do aceite do método de SNM. O diagnóstico OEb/SS com janela estendida continua preparado. [Manifesto do pacote 4×8](../build/phase6_candidate_package_20261129/4x8/manifest.json) · [Preflight OEb/SS](../build/phase3/p5_control_long_probe_20261129/OEb/SS/preflight.json)
