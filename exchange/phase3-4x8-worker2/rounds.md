# Rodadas operacionais worker2

## 2026-12-06 — revisão ADDR1 e bracket CSb

- Estado direto M2 fornecido pelo usuário às 18h02: oito threads, RAM disponível 15 GiB de 19 GiB, swap disponível 5,9 GiB; somente dois monitores watch, sem ngspice ou lock EDA identificado. 6/384 casos selados, 378 pendentes; 7 diagnósticos publicados em rodadas anteriores.
- Novos casos isolados: ADDR1 rise setup +1000/-1000 ps com precharge complementar e CSb read fall setup +1250 ps. Preparação e validação com imagem EDA original e modelos reais concluídas na M1, sem executar ngspice. Preflights respectivamente `8f7ef5ec23c228301aca9ab33e0fbb000a1c609ceb3c86af6e821be8969fcd14`, `9eaf075cd7bec83f513fe33901dbd14c8cc65ffb30988285930de69fc40ff73b`, `db9bbc19ffb4aeedf5c05bda6dedabc629828718a75d94549e8704ca9a9a4626`.
- Próxima execução na M2: `python3 -u tools/phase3_worker2_pilot_revision_queue.py run` após pull e check. DIAGNOSTIC_ONLY, NOT_CHARACTERIZED, signoff_achieved=false. Gate oficial bloqueado até revisão de campanha e critérios atendidos.

- 2026-12-06 — Supervisor persistente M2 preparado para instalação na máquina física; diagnósticos existentes preservados. Gate original segue bloqueado pelos pilotos selados. Heartbeat e retomada por timer, com pull fast-forward e publicação de recibos.

## 2026-12-06 23h45 — diagnóstico dos controles de escrita

- Dois decks TT CSb fall setup ±1000 ps preparados e validados na imagem EDA selada; alteração exclusiva de V_WPAY0–7, precharge 0xC3, restauração da fonte original em 260–260,05 ns. 319 modelos conferidos em cada caso; manifesto original preservado.
- Nova fila integrada ao supervisor M2. A aprovação diagnóstica exige fixture, ownership e testemunho complementar válidos; sobreposição resulta em FAIL. A simulação e a reauditoria pela M1 seguem pendentes.

## 2026-12-07 — bracket CSb de escrita

- Três diagnósticos TT +1250/+1500/+2000 ps com precharge complementar, preflights validados na imagem selada e 319 modelos por caso. Somente CSb e oito fontes V_WPAY foram alterados. Fila adicional integrada ao supervisor; publicação após conclusão do diagnóstico negativo, confirmada no SHA 6231315a (FAIL_DIAGNOSTIC, fixture e ownership válidos, oito testemunhos de carga). Preservados os pilotos selados, recibos e gate oficial.
