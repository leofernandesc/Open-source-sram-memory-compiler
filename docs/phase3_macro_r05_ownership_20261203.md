# macro_r05 — Inconclusões de ownership em TT e FF

**Conclusão complementar:** os 14 caminhos são compatíveis com carga ou descarga capacitiva residual na tomada do barramento pelo host. As ondas não mostram condução indevida sustentada. O veredito bruto continua **TT INCONCLUSIVO, SS PASS e FF INCONCLUSIVO**.

## Causa de `charge_response = None`

Nos três eventos, o host assume com `0xAA` e os pinos já estão na banda lógica desse dado. A condição `sign * (V_final − V_pré) < HIGH − LOW` é verdadeira nos 14 caminhos. O observador exige **1,08 V** de excursão na direção do bit quando encontra amostra de corrente do DUT acima de **50 µA**. A excursão absoluta observada foi de **8,24 a 17,04 mV**. Em três pinos altos, o host drena o excesso de **9,38 a 11,97 mV** acima de 1,8 V. O sentido é coerente com a queda real do pino, mas aciona também `im > 0 or ih <= 0` porque o observador espera carga no sentido do bit 1. Início tardio, recorrência e ausência de uma janela final quieta foram descartados.

| Corner / ciclo | Bit | Δ assinado pela lógica (mV) | Pico DUT (µA) | Condições que bloqueiam | Veredito complementar |
|---|---:|---:|---:|---|---|
| TT c2 | 4 | +8,24 | +52,69 | Excursão | Descarga residual compatível |
| TT c2 | 7 | −9,40 | +51,77 | Excursão e sinal | Descarga acima do rail compatível |
| FF c2 | 1 | −10,15 | +54,71 | Excursão e sinal | Descarga acima do rail compatível |
| FF c2 | 2 | +10,56 | +51,97 | Excursão | Descarga residual compatível |
| FF c2 | 4 | +10,78 | +69,02 | Excursão | Descarga residual compatível |
| FF c2 | 7 | −11,99 | +65,62 | Excursão e sinal | Descarga acima do rail compatível |
| FF c10 | 0 | +8,99 | +77,75 | Excursão | Descarga residual compatível |
| FF c10 | 1 | +13,80 | −116,65 | Excursão | Carga residual compatível |
| FF c10 | 2 | +13,43 | +96,97 | Excursão | Descarga residual compatível |
| FF c10 | 3 | +16,38 | −92,03 | Excursão | Carga residual compatível |
| FF c10 | 4 | +15,02 | +126,41 | Excursão | Descarga residual compatível |
| FF c10 | 5 | +17,04 | −113,36 | Excursão | Carga residual compatível |
| FF c10 | 6 | +9,33 | +56,83 | Excursão | Descarga residual compatível |
| FF c10 | 7 | +13,41 | −105,33 | Excursão | Carga residual compatível |

O Δ usa a última amostra anterior ao fechamento e a primeira amostra da janela final quieta. Os picos são amostras nativas no fechamento. A corrente do DUT é positiva da macro para DATA.

## Evidência complementar e limite

Foi reutilizada da auditoria histórica de barramento a combinação de prova com sonda de 1 kΩ, intervalo com as duas chaves abertas, `TE_B`, polaridade de corrente, evolução de DATA e retorno sustentado ao piso. As medições abaixo pertencem à macro_r05. [Critérios históricos arquivados](../build/phase3/strongarm_uniform_integrated_20261202/reference/CRITERIOS_HISTORICOS.md)

- O intervalo isolado antes da tomada tem **1,996 ns** de testemunho em c2, com 104 amostras em TT e 105 em FF. Em FF c10, a liberação sob sonda foi verificada e o intervalo isolado tem **97,632 ps** e 16 amostras. A sonda fica aberta após a tomada. O menor `TE_B` no trecho analisado foi **1,7876 V**, acima do limiar de desligamento de **1,44 V**.
- Em cada bit, apenas a amostra nativa no fechamento excede 50 µA no DUT, a **48,0281608 ns** em c2 ou **208,528680 ns** em FF c10. O host carrega ou descarrega no sentido da variação real de DATA e a corrente do DUT tem sinal oposto. Na amostra seguinte, **2,217–4,375 ps** depois, o DUT já está abaixo do marcador. Do início do sufixo quieto ao fim da observação, o pico do DUT ficou abaixo de **23,54 µA** e DATA permaneceu na banda esperada por **17,99–18,97 ns**.
- A integral trapezoidal da corrente do terminal DUT no bracket do fechamento dá **0,147–0,301 fC** em módulo, com sinal oposto à variação real de DATA em todos os bits. O balanço aproximado entre host, DUT, sonda e a carga externa de 10 fF tem resíduo de até **0,031 fC**. A integração atravessa a descontinuidade da chave e tem valor diagnóstico. A onda não resolve a largura física do pulso nem decompõe a corrente terminal entre parasitas, deslocamento dos dispositivos e condução instantânea.
- O registro é suficiente para classificar os eventos como **compatíveis com deslocamento capacitivo e sem evidência de oposição sustentada**. Uma atribuição exclusiva do pico exigiria amostras mais densas em torno do fechamento e correntes separadas de condução dos MOS de saída e dos ramos capacitivos do PEX. Nenhum limiar foi alterado e nenhum simulador foi executado.

## Reprodução offline

```bash
python3 -B tools/strongarm_ownership_audit/diagnose.py
```

O script confere os hashes contra os recibos e lê a janela a partir das ondas nativas. A evidência por bit, incluindo brackets, condições e correntes, está em [evidence.json](../build/phase3/strongarm_ownership_audit_20261203/evidence.json). Os arquivos de campanha e seus vereditos foram preservados.

## Fechamento complementar de ownership

**PASS complementar em TT c2, FF c2 e FF c10.** Os três casos satisfazem os critérios físicos da auditoria de barramento adotada na v6: liberação demonstrada com sonda de 1 kΩ, isolamento entre as chaves com pelo menos três amostras nativas e 50 ps, `TE_B ≥ 1,44 V`, concordância de corrente com a variação observada no pino e retorno sustentado a correntes abaixo de 50 µA com DATA válido. Em c10, a condução antes da liberação também foi comprovada nos oito bits. Em c2, o host assume a partir de idle.

| Caso | Menor janela de liberação sob sonda | Isolamento entre chaves | Menor sufixo quieto sob host |
|---|---:|---:|---:|
| TT c2 | 6,028 ns | 1,996 ns · 104 amostras | 18,967 ns |
| FF c2 | 6,028 ns | 1,996 ns · 105 amostras | 18,968 ns |
| FF c10 | 0,951 ns | 97,632 ps · 16 amostras | 17,993 ns |

O critério complementar usa corrente total no terminal e exige consistência com a movimentação de DATA e ausência de oposição sustentada. A decomposição do pico entre condução instantânea e deslocamento fica fora desse critério. O teste de excursão de 1,08 V do observador automatizado continua intacto. Como consequência, o veredito bruto permanece `INCONCLUSIVO` nesses três casos e o fechamento complementar fica registrado separadamente.

Com o fechamento complementar, a cobertura funcional de ownership é **18/18 em TT, SS e FF** no escopo observado. O resultado não qualifica fuga ou limites públicos de turnaround. As ondas existentes foram suficientes. Nenhum ensaio adicional é necessário para este fechamento.

[Recibo complementar com os hashes dos vereditos de origem](../build/phase3/strongarm_ownership_audit_20261203/fechamento_complementar.json)
