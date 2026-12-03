# Fase 3 · C250 em SS com oito StrongARM virtuais

## Resultado

**`VIRTUAL_UNIFORM_PASS_SS`**. A variante selada em TT passou em SS com 6/6 escritas, 48/48 pares Q/QB retidos, 32/32 caminhos de leitura e as quatro palavras corretas. A menor margem conjunta de regeneração e D foi **1,612 ns**.

## Identidade e preflight

- Worktree `feature/phase3-infra-leonardo`, HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33`. O ponto de partida continha os resultados TT, ferramentas locais, o deck SS selado e os demais arquivos em trabalho. Os estados iniciais e finais são registrados junto à telemetria.
- **`READY`**. Os arquivos congelados de TT e SS e os cinco arquivos Python do fluxo são idênticos aos do ZIP de 27/11, SHA-256 `523425be1999c595b13b3dce97a2619110ad5d94738e36a4955abce9109c14dd`.
- Oito StrongARM ativos, nenhum sense nativo. O PEX integrado v6 contém os três StrongARM físicos e a variante acrescenta cinco instâncias do PEX extraído da célula isolada. O binding, mapa de observação, PEX dos núcleos adicionais, buffers, interconexão e manifesto dos modelos são byte a byte iguais aos do TT.
- A única mudança no deck é o seletor `.lib` de `tt` para `ss`. A rampa de VDD, controles, captura e barramento, seis escritas e quatro leituras, condições iniciais e os elementos dos decks congelados conferem. Qualificação experimental a 1,8 V e 27 °C com `tran 10p 250n 0 25p`. A comparação elétrica usa a v6 física SS sob a mesma C250.
- Cinco testes de preflight passaram. O teste de geração determinística usou um diretório temporário. A análise TT foi reproduzida a partir de suas ondas seladas, sem gravar nos resultados. Um teste de transiente incompleto devolveu `INCONCLUSIVE` sem atribuir veredito funcional a leituras ausentes. Os 44 módulos de observação históricos e os 319 arquivos do modelo SKY130A conferiram com os hashes dos checkpoints.

| Arquivo do deck SS | SHA-256 |
|---|---|
| `preflight.json` | `fdb0d06b8f1054147b9608f4364e3c9e19255134e539bc36a2b6c6cd8347588c` |
| `bench.spice` | `93708b36601f85fa5b70c590097deca04fce6e5ae03c6c266587bcef8fa39caf` |
| `binding.spice` | `6c1aec46f46879591afe35ab18577d3d2ada61c1a8c11992c8a8a47410ae0f77` |
| `strongarm_pex.spice` | `98af564ffed93c22360ff10a78944021bc9962900d754c246c659a193a9af29d` |
| `map.json` | `61a2f7d462ed6ce8c7995f9601e259d6bfd4051b00f14165d95ee9856e46d971` |
| `model_hashes.json` | `3145e3762bf282bb0428afb9f28ef1710bb40c11447442d93b206c43369249b6` |

A matriz completa de hashes, o estado Git, a verificação de identidade e os testes estão em `build/phase3/strongarm_uniform_ss_20261201/`. A tentativa e a análise pertencem a `build/phase3/strongarm_uniform_20261127/SS/`. [Referência TT e modelo virtual](phase3_oito_strongarm_virtual_20261127.md)

## Critérios e monitoração

Foi preservada a avaliação C250 arquivada. O observador confere a palavra por endereço, escrita e retenção Q/QB, polaridade regenerada, D no período que antecede a captura, Q após a captura e DATA nos dois instantes da fixture. A análise também confere host aberto na leitura e ausência de correntes sustentadas em oposição nas escritas. A mesma banda 20–80% de VDD e as mesmas janelas são usadas nos nós digitais. A retenção é avaliada nos intervalos definidos pela fixture, inclusive depois de WL desabilitar. O extrator complementar de bordas apenas mede WL, SCLK e os intervalos entre seus cruzamentos a partir das ondas arquivadas. Nenhuma alteração foi feita nos critérios ou no analisador histórico.

Dado incorreto na captura, inversão estável no sense, corrupção de Q/QB ou contenção demonstrada são falhas funcionais. Se a palavra ficar correta fora do prazo da fixture, isso requer evidência de violação temporal. Um valor limítrofe sem um estado digital demonstrável é inconclusivo. Diferenças nas estimativas de borda, corrente ou simultaneidade no marcador de 1 µA são diagnósticas. As janelas do C250 são critérios deste ensaio e a margem observada é específica do modelo e do estímulo.

A execução foi lançada no mesmo contêiner SKY130A, com ngspice 44.2 e Gear/KLU. O runner registra preparação, solução inicial, transiente e exportação, com teto de 6.900 s e limite de 1.200 s sem avanço. Operação serial sob o lock do fluxo. [Procedimento original](../build/phase3/strongarm_uniform_20261127/REPRODUCAO.md)

## Execução e resultado funcional

Uma tentativa, encerrada em **57 min 40 s**. Código de saída 0, tensões e correntes até 250 ns, **13.881 amostras** na mesma malha e passo máximo observado de 25 ps. Na partida houve aviso de matriz singular em `xdut.pnode8066`, observado também no TT. O ngspice concluiu o ponto inicial por transient OP. O recibo final registra `COMPLETED` sem erro bloqueante.

| Saída | SHA-256 |
|---|---|
| `attempt.json` | `ae43306128a347cbfe323ab878157a8ddf30a9437753150c0cd5611638fdf2d8` |
| `simulation.json` | `5dbca1a49005066d18229334e55fa6476ebf9aa9833baee89537f8cd0ad4cf0c` |
| `ngspice.log` | `74d94bec5e4efa9d844fa7f34af5ea8df1cbb81de04f76a750e487edc4467563` |
| `waveform.dat` | `182c925ee50d63390fe874cd0338cc17f2e152f6bcc950d90bc2e9a08879bec5` |
| `currents.dat` | `19a5bd9e89c9152aec655f819e509204e489f9c1a3d0960459208b80e84ed0f4` |
| `qualification.json` | `657065dfb928f521066e9d13300208fb73a4e33f57c52caaf3f9f6aec783ca66` |
| `analysis.json` | `0834568e4ccb49abd6b9b9b16a9e19ce65738fe946aca9414093bf7fc593e2b0` |
| `lanes.csv` | `6fbb34fb8b0815b31652d61be542344a7fa459b33a6ed0c92ad113b3ae62c2f6` |

### Escritas e retenção

| Ciclo | Endereço | DATA escrito | Retenção Q/QB | Intervalo de retenção observado (ns) |
|---:|---:|---|---:|---:|
| 2 | 0 | `0xAA` | 8/8 | 60,55–129,90 |
| 3 | 1 | `0x55` | 8/8 | 80,55–149,90 |
| 4 | 2 | `0x0F` | 8/8 | 100,55–245,55 |
| 5 | 3 | `0xF0` | 8/8 | 120,55–245,55 |
| 8 | 0 | `0x55` | 8/8 | 140,55–245,55 |
| 10 | 1 | `0xAA` | 8/8 | 160,55–245,55 |

Os 48 pares preservaram o estado nos intervalos definidos. c14 lê o último valor escrito no endereço 1 em c10, c15 lê a escrita c4 e c16/c17 leem a escrita c5. O endereço 0 teve escritas e retenção observadas, sem leitura explícita nesses quatro ciclos. O observador confirmou host aberto nas quatro leituras e nenhuma oposição sustentada de correntes nas seis escritas. A cobertura de propriedade se limita às janelas C250.

### Leituras e captura

| Ciclo | Endereço | Esperada | D na captura | Q após captura | DATA nos dois pontos | Menor margem conjunta (ns) |
|---:|---:|---|---|---|---|---:|
| 14 | 1 | `0xAA` | `0xAA` | `0xAA` | `0xAA` | 1,745 |
| 15 | 2 | `0x0F` | `0x0F` | `0x0F` | `0x0F` | 1,612 |
| 16 | 3 | `0xF0` | `0xF0` | `0xF0` | `0xF0` | 1,636 |
| 17 | 3 | `0xF0` | `0xF0` | `0xF0` | `0xF0` | 1,680 |

Cada célula abaixo mostra **D/Q/DATA · margem conjunta em ns**. A margem é o menor tempo, entre a resolução regenerativa válida e a validade de D, até a captura daquele bit. Os 32 caminhos passaram por bitcell, polaridade de BL/BLB, regeneração, captura e entrega em DATA.

| Bit | c14 | c15 | c16 | c17 |
|---:|---|---|---|---|
| 0 | `0/0/0` · 1,916 | `1/1/1` · 2,567 | `0/0/0` · 1,888 | `0/0/0` · 1,932 |
| 1 | `1/1/1` · 2,594 | `1/1/1` · 2,593 | `0/0/0` · 1,838 | `0/0/0` · 1,883 |
| 2 | `0/0/0` · 1,916 | `1/1/1` · 2,567 | `0/0/0` · 1,888 | `0/0/0` · 1,932 |
| 3 | `1/1/1` · 2,447 | `1/1/1` · 2,467 | `0/0/0` · 1,636 | `0/0/0` · 1,680 |
| 4 | `0/0/0` · 1,924 | `0/0/0` · 1,935 | `1/1/1` · 2,538 | `1/1/1` · 2,558 |
| 5 | `1/1/1` · 2,552 | `0/0/0` · 1,756 | `1/1/1` · 2,557 | `1/1/1` · 2,554 |
| 6 | `0/0/0` · 1,745 | `0/0/0` · 1,706 | `1/1/1` · 2,286 | `1/1/1` · 2,307 |
| 7 | `1/1/1` · 2,409 | `0/0/0` · 1,612 | `1/1/1` · 2,341 | `1/1/1` · 2,337 |

O caso limitante foi **c15, bit 7**. O par regenerativo estava sustentado desde 197,699 ns, D desde 198,467 ns e a captura ocorreu em 200,079 ns. A margem conjunta é limitada por D nesse caminho. As 32 margens de D, de regeneração e combinadas, com seus instantes absolutos, estão no CSV. [32 caminhos SS](../build/phase3/strongarm_uniform_20261127/SS/lanes.csv)

## Temporização, correntes e recuperação

| Ciclo | WL50↑ (ns) | Tronco SCLK50↑ (ns) | SCLK50↑ após WL50↑ (ps) | Primeiro tail a 1 µA (ns) | Módulo de BLB−BL nesse marcador (mV) | Última recuperação observada (ns) |
|---:|---:|---:|---:|---:|---:|---:|
| 14 | 175,950 | 176,796 | 846,2 | 176,623 | 874,6–986,3 | 187,128 |
| 15 | 196,045 | 196,792 | 747,4 | 196,620 | 548,2–878,4 | 207,139 |
| 16 | 216,048 | 216,792 | 744,7 | 216,621 | 560,7–876,1 | 227,157 |
| 17 | 236,038 | 236,793 | 754,5 | 236,620 | 573,7–894,9 | 247,158 |

A polaridade de BLB−BL estava correta no primeiro cruzamento de 1 µA do tail em 32/32 caminhos. A recuperação incluiu BL, BLB, SA/SAB e os dois nós intermediários dos oito senses. O último sinal se estabilizou até 247,158 ns. A série completa de bordas de WL e SCLK, incluindo queda e limiares 20/50/80%, está em `edges_ss.json`.

### Comparação das três referências

| Métrica C250 | v6 física SS | Uniforme TT | Uniforme SS |
|---|---:|---:|---:|
| Escritas | 6/6 | 6/6 | 6/6 |
| Retenção nos intervalos | 48/48 | 48/48 | 48/48 |
| Leituras e caminhos | 4/4, 32/32 | 4/4, 32/32 | 4/4, 32/32 |
| Margem mínima SA/SAB e D (ns) | 1,827 | 4,469 | 1,612 |
| Tap 80 a tronco SCLK a 50% (ps) | 797,0–807,5 | 655,1–658,7 | 946,4–950,0 |
| Slew do tronco 20–80%, subida (ps) | 890,4–911,3 | 873,2–879,1 | 1100,9–1104,2 |
| Slew do tronco 80–20%, descida (ps) | 293,7–294,7 | 299,6–300,4 | 388,8–389,5 |
| Skew interpolado entre oito ramos em SCLK50↑ (ps) | 0,44–0,44 | 7,92–7,97 | 7,82–7,90 |
| Pico de tail nos StrongARM (µA) | 70,4–82,5 | 86,5–113,6 | 53,6–79,2 |
| Simultaneidade tail/reset na subida a 1 µA (ps) | 109,1–185,7 | 341,9–415,0 | 65,0–212,2 |
| Simultaneidade tail/PRECH em recuperação a 1 µA (ps) | 0 | 0 | 0 |
| Última recuperação observada (ns) | 247,162 | 244,791 | 247,158 |
| Resultado | PASS C250 físico | PASS C250 virtual | **PASS C250 virtual** |

Na v6, o comparativo de margem e correntes de StrongARM se refere aos três núcleos físicos. Para recuperação, o valor da tabela indica o último nó efetivamente observado em cada variante. Na v6 as cinco colunas nativas têm observações de BL/BLB, e as três StrongARM incluem os respectivos nós do latch. O skew usa interpolação entre amostras e deve ser interpretado com os brackets registrados, especialmente para diferenças subamostra.

Em SS, o cruzamento do tronco em 50% atrasou **142,5–150,4 ps** na subida e **61,0–62,4 ps** na descida frente à v6 SS. Nos oito gates do tail, o atraso na subida ficou em 142,5–158,2 ps frente aos terminais observados na v6. A margem conjunta mínima ficou 215 ps menor. As quatro palavras permaneceram válidas nos instantes previstos pela fixture. A capacitância explícita incidente no grupo SCLK é a auditada no TT, 216,24 fF na uniforme frente a 151,21 fF na v6.

Picos individuais dos transistores de reset em SS uniforme ficaram em 0,43–2,97 µA durante avaliação. O pico da soma dos módulos das correntes nos drenos do estágio de saída do AND2 ficou em 853,59–853,69 µA. Essa observação descreve as correntes dos dispositivos do estágio. A sobreposição tail/reset é uma medida diagnóstica. A janela de recuperação observada teve zero sobreposição tail/PRECH acima de 1 µA, sem perda de recuperação ou violação funcional nos ciclos ensaiados.

## Veredito e próximo experimento

**`VIRTUAL_UNIFORM_PASS_SS`**. O analisador histórico registra `VIRTUAL_UNIFORM_PASS` com corner `SS`, zero falhas e zero lacunas. As seis escritas, a retenção, os oito caminhos de captura e a recuperação passaram. As diferenças analógicas e temporais medidas foram registradas como diagnóstico de margem. Este resultado cobre somente a variante virtual na C250 em SS. Layout uniforme, regressão integrada de 18 ciclos, caracterização elétrica e Liberty dependem de evidência própria.

O próximo experimento recomendado é o mesmo C250 em **FF**, com o deck selado e os mesmos critérios. FF permanece `NOT_RUN`. A branch, o HEAD e as impressões digitais do estado local e do diff na árvore de Danilo conferiram antes e depois. Os arquivos TT e os decks selados passaram na conferência final.

## Reprodução

O ZIP desta rodada contém SS, as medidas derivadas, o relatório e o manifesto. As ondas TT e os observadores arquivados ficam no ZIP anterior de 27/11. Ao reproduzir, use uma pasta nova para o transiente e copie apenas os arquivos de entrada listados no preflight, conferindo seus hashes. As instruções e os comandos estão em `build/phase3/strongarm_uniform_ss_20261201/REPRODUCAO_SS.md`.
