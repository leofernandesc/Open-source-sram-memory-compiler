# Fase 3 · C250 em FF com oito StrongARM virtuais

## Resultado

**`INCONCLUSIVE` em FF.** O desligamento do host interrompeu a única tentativa a **57,6744 ns de 250 ns**, antes de exportar as ondas. O preflight passou com os oito StrongARM selados em TT e SS. O fechamento virtual cobre dois corners, e FF ainda requer uma execução completa.

## Identidade e preflight

Worktree `feature/phase3-infra-leonardo`, HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33`. O estado inicial continha os ensaios locais TT/SS, os decks selados, ferramentas e documentação ainda fora do Git. O trabalho desta rodada escreve novos resultados FF e o recibo de preservação. [TT virtual](phase3_oito_strongarm_virtual_20261127.md) · [SS virtual](phase3_oito_strongarm_virtual_ss_20261201.md)

**`READY`**. Os decks, arquivos de interconexão, mapas, buffers, PEX dos StrongARM adicionais e modelos conferiram com o arquivo de 27/11, SHA-256 `523425be1999c595b13b3dce97a2619110ad5d94738e36a4955abce9109c14dd`. Os resultados e ondas TT/SS também foram conferidos por hash. O ZIP SS tem SHA-256 `6897dde3af0ff458e7cdca6ca2641bd5d8941d3910a2b7f8c156c5d1fc9b21c3`. O binding tem oito StrongARM ativos e zero senses nativos. Combina a v6 extraída com cinco cópias do PEX da célula isolada, com as mesmas conexões verificadas em TT e SS.

A única diferença nos decks entre os três corners é a seleção `.lib`. C250 em 1,8 V e 27 °C, Gear/KLU, `tran 10p 250n 0 25p`, com seis escritas, quatro leituras, mesma captura em D/Q e os mesmos estímulos de SCLK, WL, PRECH e barramento. Mantiveram-se os critérios do observador. Cinco testes de conectividade passaram, com geração determinística conferida em pasta temporária. O runner validou os 319 arquivos dos modelos SKY130A. Os 44 scripts de observação históricos, os cinco arquivos Python do fluxo e os recibos v6 FF conferiram com o checkpoint. A reanálise offline de TT e SS reproduziu as análises originais. Um teste com transiente incompleto devolveu `INCONCLUSIVE` sem atribuir função às leituras.

| Arquivo do deck FF | SHA-256 |
|---|---|
| `preflight.json` | `3d3127ac89aa41b3bd56b93ad387e921bfd672e9463ff55c36a254d8f5342b88` |
| `bench.spice` | `703e92610561ea2af39a5fef5f6dc3999b2a145c27dc6865fdbaf8bb6ce5fc24` |
| `binding.spice` | `6c1aec46f46879591afe35ab18577d3d2ada61c1a8c11992c8a8a47410ae0f77` |
| `strongarm_pex.spice` | `98af564ffed93c22360ff10a78944021bc9962900d754c246c659a193a9af29d` |
| `map.json` | `61a2f7d462ed6ce8c7995f9601e259d6bfd4051b00f14165d95ee9856e46d971` |
| `model_hashes.json` | `3145e3762bf282bb0428afb9f28ef1710bb40c11447442d93b206c43369249b6` |

A matriz completa de hashes e o estado Git estão em `build/phase3/strongarm_uniform_ff_20261201/`. Os arquivos FF do transiente ficam em `build/phase3/strongarm_uniform_20261127/FF/`.

## Execução e critério

O runner selado foi chamado na raiz do worktree. O log integral e a telemetria registram preparação, ponto inicial, avanço e exportação. O teto é de 6.900 s e o limite de ausência de progresso é de 1.200 s. Foi aberta uma tentativa serial.

```bash
docker run --rm --name sram-strongarm-uniform-ff --network none \
  --user "$(id -u):$(id -g)" --mount "type=bind,source=$PWD,target=/work" \
  -w /work --entrypoint python3 \
  isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8 \
  -B tools/strongarm_uniform/run_once.py build/phase3/strongarm_uniform_20261127/FF \
  --timeout 6900 --stall 1200
```

O observador C250 confere escrita, retenção Q/QB, resolução do sense, D estável até a captura, Q após a captura e DATA nos dois pontos de amostragem. Também confere host aberto em leitura e ausência de correntes sustentadas em oposição nas escritas. Mantêm-se os limiares e janelas arquivados. O extrator complementar de bordas usa as amostras nativas e os limiares 20/50/80% para WL e SCLK. As medições de sobreposição com marcador de 1 µA têm finalidade diagnóstica. Palavra incorreta na captura, corrupção de Q/QB ou contenção demonstrada determinam falha. Uma palavra correta fora do prazo da fixture é um problema temporal quando a violação é demonstrada. Lacuna de observação recebe `INCONCLUSIVE`.

## Interrupção da execução

O ngspice iniciou às **03h35min12s** de Manaus. O log registrou a solução inicial do transiente concluída e progresso até **57,6744 ns**. A última amostragem do runner foi **53,102 ns** aos 870,09 s. O log continuou avançando por cerca de 18 s depois dessa amostragem.

O journal do boot anterior registrou o desligamento às **03h49min49s** e a parada do Docker às **03h49min50s**. Às 03h50min00s, o Docker registrou encerramento forçado de um contêiner após 10 s. O log do FF parou nesse mesmo segundo, após **14 min 48 s** desde o início. O primeiro ponto da divergência observável nesta tentativa é o encerramento do processo durante o transiente. O log não registra erro fatal de circuito ou aborto da análise antes da interrupção.

O runner perdeu a oportunidade de gravar o recibo final. Código de saída, contagem de amostras e curvas elétricas de FF são `NOT_OBSERVED`. O diretório preserva o log do ngspice, o preflight, a tentativa e o progresso. A investigação acrescentou `interruption.json` e o trecho de journal em pasta separada. O registro de interrupção é uma reconstrução a partir dos arquivos persistidos. [Evidência de interrupção](../build/phase3/strongarm_uniform_ff_20261201/interruption.json) · [Journal](../build/phase3/strongarm_uniform_ff_20261201/journal_shutdown.log)

| Evidência FF preservada | SHA-256 |
|---|---|
| `ngspice.log` | `616c4ebd7227a2f1c25b4a85ef80a062953273d124598efcf2d32989426392a8` |
| `attempt.json` | `52d17d39a6a480fb73b5f67df2ae281bb685b8fe447e9db204276336068797b9` |
| `progress.jsonl` | `7ea660d76f22dfa5a86aaa4eaafff6db09b64c9d88e7635876ed8e67dc51f976` |

## Cobertura funcional FF

As escritas programadas são c2, c3, c4, c5, c8 e c10. A execução parou durante c2, cuja janela começa em 50 ns. O deck exporta as ondas no final. As **seis escritas e os 48 pares Q/QB** da variante FF ficaram `NOT_OBSERVED`. O mesmo vale para regeneração, captura, DATA, contenção e recuperação dos **32 caminhos** de c14–c17. Os resultados TT e SS foram reanalisados e preservados.

| Ciclo | Esperada | C original FF | v6 física FF | Oito StrongARM virtual FF |
|---:|---|---|---|---|
| 14 | `0xAA` | `0xAA` | `0xAA` | `NOT_OBSERVED` |
| 15 | `0x0F` | `0xCF` | `0x0F` | `NOT_OBSERVED` |
| 16 | `0xF0` | `0xF8` | `0xF0` | `NOT_OBSERVED` |
| 17 | `0xF0` | `0xF8` | `0xF0` | `NOT_OBSERVED` |

O contraste histórico confirma a prioridade de c15/bits 6 e 7 e c16–c17/bit 3. Nesses caminhos a C original entregou `1/1/1` em D/Q/DATA com esperado `0/0/0`. A v6 física corrigiu os quatro caminhos. O CSV identifica os quatro casos, os 32 bits esperados e o status de observação da uniforme FF. A interrupção antecedeu as quatro leituras. Não há um primeiro bit divergente nem uma margem FF medida para atribuir ao circuito. [Matriz de caminhos FF](../build/phase3/strongarm_uniform_ff_20261201/caminhos_status.csv)

## Comparação elétrica e funcional

| Métrica C250 | Uniforme TT | Uniforme SS | v6 física FF | Uniforme FF |
|---|---:|---:|---:|---|
| Escritas | 6/6 | 6/6 | 6/6 | `NOT_OBSERVED` |
| Retenção Q/QB | 48/48 | 48/48 | 48/48 | `NOT_OBSERVED` |
| Palavras e caminhos | 4/4 · 32/32 | 4/4 · 32/32 | 4/4 · 32/32 | `NOT_OBSERVED` |
| Margem conjunta mínima observada (ns) | 4,469 | 1,612 | 6,116 | `NOT_OBSERVED` |
| Tap 80 a tronco SCLK a 50% (ps) | 655,1–658,7 | 946,4–950,0 | 408,9–416,0 | `NOT_OBSERVED` |
| Slew tronco SCLK 20–80% na subida (ps) | 873,2–879,1 | 1100,9–1104,2 | 551,3–558,8 | `NOT_OBSERVED` |
| Slew tronco SCLK 80–20% na descida (ps) | 299,6–300,4 | 388,8–389,5 | 185,2–186,3 | `NOT_OBSERVED` |
| Pico de tail nos StrongARM (µA) | 86,5–113,6 | 53,6–79,2 | 148,8–158,7 | `NOT_OBSERVED` |
| Sobreposição tail/reset a 1 µA na subida (ps) | 341,9–415,0 | 65,0–212,2 | 452,7–468,1 | `NOT_OBSERVED` |
| Sobreposição tail/PRECH a 1 µA na recuperação (ps) | 0 | 0 | 0 | `NOT_OBSERVED` |
| Resultado | PASS virtual | PASS virtual | PASS físico | **`INCONCLUSIVE`** |

Na v6, a margem conjunta e as correntes de StrongARM se referem aos três núcleos físicos. A tabela usa somente observações disponíveis. A v6 FF tem bordas WL/SCLK medidas offline em `edges_v6_ff.json`. Skew, BLB−BL, margens por bit, correntes e recuperação da **uniforme FF** dependem das ondas completas.

## Veredito e decisão

**`INCONCLUSIVE` por interrupção de infraestrutura.** O último avanço do ngspice é anterior às janelas lidas. A decisão elétrica de FF fica em aberto. Os hashes de TT/SS, do deck FF, do observador e as impressões digitais da árvore de Danilo conferiram após o desligamento. A rodada consumiu uma única tentativa e preservou seus arquivos.

O menor próximo experimento é uma nova tentativa autorizada de **250 ns em FF**, com os mesmos arquivos selados, o mesmo observador e uma pasta nova. Planejar a janela com o host ligado durante o orçamento de execução. O fechamento C250 virtual nos três corners aguarda evidência FF. A decisão de avançar à integração física dos oito senses depende desse fechamento.

## Reprodução e artefatos

O ZIP de FF contém os arquivos novos, os decks FF selados, o relatório e o manifesto. O checkpoint de 27/11 fornece o código histórico e a árvore de referências usada pelo observador. Os ZIPs TT e SS preservam as ondas históricas. O procedimento de reanálise, a preparação de um futuro diretório novo e as verificações de integridade constam em `build/phase3/strongarm_uniform_ff_20261201/REPRODUCAO_FF.md`.
