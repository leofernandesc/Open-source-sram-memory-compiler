# SRAM 8×8 congelada para continuidade dimensional

Branch `feature/sram8x8-strongarm-leonardo`, base `9405797c9490c8505ac919cf27f8aa3178cd73aa`. Candidato único: `build/phase3/sram8x8_clock_eco_coordinated`, macro `sram_8x8_wrapper`. Contorno **579 × 519 µm** (300.501 µm²), 64 células 6T, decoder pullup2 3:8, oito WL drivers e oito StrongARM. Os recibos físicos originais registram DRC zero, LVS único, LEF legível, 2.277 MOS e 17 pinos. PEX RC distribuído com 18.874 R, 15.614 C, LVS DC único, 6.556 pares capacitivos auditados (zero divergência final) e continuidade de VDD/VSS sem curto resistivo.

| Identidade | SHA-256 |
|---|---|
| GDS | `20206f0d2d808664504b7b964b65b1639e531d3241ef5700ca8924deecb327ea` |
| LEF | `8ceddc790934f1bfd5930adfb88977331219c57db4f8a573d214682b413b4d67` |
| PEX | `382f3a04c8f9b6991d74b80571f9e51566877fc59db9d65e4bd5c04607f00b0e` |
| Binding da regressão | `d637c8acfdc796cccd6ebfa792d6064121457678e82f6db37eaaa582e11c86c6` |
| Esquemático com ECO | `39e24d8caf1afb11aa798f3843be1ae7f3891473f9eba1bdb581da2756114ae0` |

## Regressão funcional e medidas nominais

Em 690 ns/corner a 50 MHz, 1,8 V, 27 °C e 10 fF/bit, **102/102 ciclos e 384/384 combinações bitcell/polaridade/corner aprovadas**. Foram verificados escrita, retenção, sobrescrita, isolamento, seleção de WL, sequência de leitura/escrita, readback, recuperação de precharge e ownership do barramento na fixture. SS levou 2h52, FF 1h12 e TT 1h09 nas tentativas concluídas. O recibo FF interrompido anterior e o ensaio incompleto preso a 26 ns seguem históricos.

| Corner | tACCESS observado (ns) | CLK↓→DATA50 (ns) | Slew DATA (ps) | WL local→SCLK mín. (ps) | D válido antes da captura mín. (ps) | SCLK↓→precharge mín. (ps) | ΔBL correto mín. (mV) |
|---|---:|---:|---:|---:|---:|---:|---:|
| TT | 10,615–10,856 | 0,554–0,722 | 53–279 | 504 | 3.701 | 184 | 632 |
| SS | 10,910–11,233 | 0,830–1,062 | 73–369 | 1.098 | 408 | 326 | 1.053 |
| FF | 10,454–10,648 | 0,406–0,536 | 43–225 | 230 | 5.481 | 114 | 349 |

São 16 palavras válidas por corner. tACCESS usa CLK↑50 até confirmação da nova palavra, após captura local e com DATA nas bandas 20/80% até CLK↑+15 ns. Clock-to-DATA mede CLK↓50→DATA50 e slew 20–80%/80–20%. São 71 transições limpas e 57 bits estáveis por corner; os estáveis têm campos vazios para atraso e slew. Os padrões funcionais não exercitam cada combinação de endereço, bit e **transição na saída**. A campanha tem um único ponto de carga e período. As margens internas não são setup/hold dos pinos. Os tempos não cobrem tEN/tDIS, Fmax, potência ou outros PVTs. Os CSVs contêm ciclo, endereço, bit e hash da onda. Regeneração offline com `python3 -B tools/strongarm_dimensional/eco/close_regression.py`.

Capacitâncias geométricas dos pinos são somas de cards C cruzando a fronteira de cada componente R. CLK 40,552 fF, ADDR 10,791–18,472 fF, CSb/OEb/WEb 4,225/5,243/5,583 fF e DATA 18,071–43,188 fF. Incluem acoplamentos e excluem carga da bancada. Um acoplamento entre pinos conta na fronteira de ambos. VDD/VSS aparecem separadamente no CSV. Não correspondem a capacitâncias efetivas de porta.

## Próximas profundidades

1. Preserve a 8×8 congelada e derive cada profundidade como novo candidato. Generalize matriz, indexação de pinos/sondas, rede de precharge, oito StrongARM e seleção dos taps por parâmetros. Priorize validação isolada do 4:16 e 5:32 pullup2 antes de integrar. A margem reduzida de 5:32 em SS exige medir decoder e WL sob carga real.
2. O try3 ativava SCLK antes de WL. O SCLK24 recuperou diferencial, mas em SS sobrou cerca de 141 ps até a captura e D precisava até 1,586 ns. O ECO final retapa PCLK de `n102` para `n128` (16 inversores antes), mantém `and3_4`, usa oito pares no ramo da ativação de SCLK e fase direta na desativação. PRECH, escrita e captura pública seguem com os taps originais. Os nomes de taps e oito pares são o ponto validado para esta carga, não parâmetros universais.
3. Dimensione com PEX e sondas nos terminais: READ_Q estável → PCLK → decoder/WL → diferencial assinado → ativação SCLK → D estável antes da captura → desativação SCLK → precharge. SS limita a disponibilidade de D (408 ps observados); FF limita desenvolvimento de BL e recuperação (230/114 ps). Reavalie as duas bordas e a margem de captura de escrita quando o fanout aumentar. Preserve a captura pública e rode um piloto curto causal antes da regressão completa.
4. Reutilize a bancada derivada do controle de Danilo, executável `a038cdf47d266a6251942cbb8036cfb35029d87513fec5cd21ae0987d1689d86`, imagem e modelo pinados, KLU/Gear e tolerâncias do deck. Um nó exclusivamente capacitivo e avisos de stepping também estavam no controle que concluiu; esses sinais sozinhos não explicam o custo. Use `tran` único, exportação seletiva, telemetria temporal e gate de horizonte/hash. O uso encadeado de `stop/resume` deixou paradas anteriores ativas. Em falha sem onda final, preserve o parcial e reinicie só o corner autorizado. Rode EDA em série e reserve espaço para as ondas e o ZIP.
5. Reuse patch de precisão/portcache do Magic, auditoria de alias de VSS e o fluxo RC/C-only/DC LVS. Trabalhe com manifests de identidade e recibos separados por etapa. Sem extrapolar o resultado desta macro ou classificar o fechamento funcional como qualificação elétrica completa.

## Transferência

Os lotes e as instruções de restauração estão no ZIP compacto de auditoria. O lote funcional reutiliza o ZIP original da regressão, sem recomprimir suas ondas. Publique os ZIPs e sidecars junto com a branch somente quando autorizado. O CSV de limpeza é uma lista candidata. Antes de liberar espaço, verifique SHA local/remoto, restauração, ausência de processos e preservação da geometria final. A sessão fez apenas trabalho offline.
