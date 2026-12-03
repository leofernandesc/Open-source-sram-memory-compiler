# Fase 3 · Nova tentativa C250 em FF com oito StrongARM virtuais

## Veredito

**`VIRTUAL_UNIFORM_PASS_FF`**. O transiente completo aprovou 6/6 escritas, 48/48 pares Q/QB, 32/32 trajetórias de leitura e quatro palavras corretas. A menor margem conjunta foi de **6,001 ns**. A C250 virtual fecha em TT, SS e FF.

## Preflight e identidade

A execução está no worktree `feature/phase3-infra-leonardo`, HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33`. Os estados Git são registrados antes e depois. O relatório e os arquivos da primeira tentativa, interrompida pelo desligamento aos 57,6744 ns, servem como referência de proveniência. [Primeira tentativa FF](phase3_oito_strongarm_virtual_ff_20261201.md)

**`READY`**. Os arquivos FF foram copiados para `build/phase3/strongarm_uniform_ff_20261201_tentativa2/FF/` e seus hashes foram comparados com o preflight e o checkpoint. A comparação dos decks TT, SS e FF encontrou apenas a seleção `.lib` de corner. Binding, mapa, PEX dos StrongARM adicionais, buffers e manifesto dos modelos conferiram entre os três. O circuito combina a PEX da v6, com três StrongARM no layout, e cinco instâncias extraídas da célula isolada. O teste de conectividade confirmou oito núcleos ativos e remoção dos senses nativos. Os cinco testes passaram, inclusive a geração determinística em pasta temporária. O runner validou os 319 arquivos SKY130A. Os arquivos TT/SS, os observadores arquivados e a referência v6 FF foram conferidos por hash. Os registros TT e SS mantêm `PASS` no teste funcional virtual C250. [TT](phase3_oito_strongarm_virtual_20261127.md) · [SS](phase3_oito_strongarm_virtual_ss_20261201.md)

| Arquivo FF | SHA-256 |
|---|---|
| `preflight.json` | `3d3127ac89aa41b3bd56b93ad387e921bfd672e9463ff55c36a254d8f5342b88` |
| `bench.spice` | `703e92610561ea2af39a5fef5f6dc3999b2a145c27dc6865fdbaf8bb6ce5fc24` |
| `binding.spice` | `6c1aec46f46879591afe35ab18577d3d2ada61c1a8c11992c8a8a47410ae0f77` |
| `strongarm_pex.spice` | `98af564ffed93c22360ff10a78944021bc9962900d754c246c659a193a9af29d` |
| `map.json` | `61a2f7d462ed6ce8c7995f9601e259d6bfd4051b00f14165d95ee9856e46d971` |
| `model_hashes.json` | `3145e3762bf282bb0428afb9f28ef1710bb40c11447442d93b206c43369249b6` |

## Execução, critérios e reprodução

C250 a 1,8 V e 27 °C, ngspice 44.2, Gear/KLU, `tran 10p 250n 0 25p`. A única execução autorizada nesta retomada foi iniciada em contêiner desacoplado da sessão do terminal, com os mesmos limites de 6.900 s no total e 1.200 s sem avanço. O comando abaixo documenta a execução em diretório já preparado. Os scripts e as janelas de julgamento são os mesmos de TT e SS.

```bash
docker run -d --name sram-strongarm-uniform-ff-tentativa2 --network none \
  --user "$(id -u):$(id -g)" --mount "type=bind,source=$PWD,target=/work" \
  -w /work --entrypoint python3 \
  isaiassh/unic-cass-tools@sha256:921d95e8cd03b8fbe5cec683ea14add4c1b6e0db1d5d05187fac7deb16b5e0f8 \
  -B tools/strongarm_uniform/run_once.py build/phase3/strongarm_uniform_ff_20261201_tentativa2/FF \
  --timeout 6900 --stall 1200
```

O observador avalia armazenamento, retenção Q/QB, regeneração, D estável antes da captura, Q após a captura e DATA nos dois pontos C250. Também verifica recuperação de bitlines e nós internos, host aberto nas leituras e ausência de correntes sustentadas em oposição nas escritas. Um valor errado no instante exigido ou uma violação temporal demonstrada determina falha. As bordas e a simultaneidade medida no marcador diagnóstico de 1 µA são registradas com os intervalos de amostragem. Evidência incompleta recebe `INCONCLUSIVE`.

## Integridade da simulação

O ngspice encerrou com código 0 após **22 min 34 s**. As ondas de tensão e corrente chegaram a 250 ns com 15.556 amostras na mesma malha e passo máximo de 25 ps.
O aviso de matriz singular em `xdut.pnode8066` durante a partida foi seguido de solução inicial concluída por transient OP. O recibo registra zero erros bloqueantes e status `COMPLETED`. O contêiner saiu com código 0. Os hashes do deck, das referências e dos resultados TT/SS conferiram na auditoria final, assim como os registros da tentativa interrompida e os do worktree de Danilo.

| Arquivo FF | SHA-256 |
|---|---|
| `attempt.json` | `26ae05c2c04391a5d36111d64c4fe851563602fa4b976901c16ca34aa82ecf7e` |
| `simulation.json` | `531632eb32a86428772d7be9cd0a1f1e0da5a135dec174db985b5d7987e4e56a` |
| `progress.jsonl` | `275b3559d311ef908cd163433bcc72be699cf7b0acee7e8ae53adc5cfe6979a9` |
| `ngspice.log` | `de1e64e59c285fb97f10854b2a2d97ba74c27b6241faa44397c8cbc56c12e37b` |
| `waveform.dat` | `1ed308b9f127f097ebb2fdb8b16b4c6eb53d1bc59c34b63c0a4460b0ae63776c` |
| `currents.dat` | `1f1e663bef624d61b122df644f55d413bdc7740d3aa5b8ed95e3cceafc9f7e98` |
| `analysis.json` | `6b8a973f4efbcad15882891b870bd13c811a8e03f085669ed3dd932cb44c4427` |
| `qualification.json` | `172c6d75c31d2c9398842fb4581b1d2eb89a77f373139341b3a47d680943dd09` |
| `lanes.csv` | `b1c5bc7c012f627ecf76bf9233c28f05b38b98f4c88523a6fda6b7c2a7ff7c53` |

## Resultado funcional

### Escritas e retenção

| Ciclo | Endereço | Escrita | Pares Q/QB retidos | Janela de retenção (ns) |
|---:|---:|---|---:|---:|
| 2 | 0 | `0xAA` | 8/8 | 60,55–129,90 |
| 3 | 1 | `0x55` | 8/8 | 80,55–149,90 |
| 4 | 2 | `0x0F` | 8/8 | 100,55–245,55 |
| 5 | 3 | `0xF0` | 8/8 | 120,55–245,55 |
| 8 | 0 | `0x55` | 8/8 | 140,55–245,55 |
| 10 | 1 | `0xAA` | 8/8 | 160,55–245,55 |

O observador passou nas quatro leituras com host aberto e nas seis escritas sem correntes sustentadas em oposição no barramento, no escopo da C250. c14 lê a última escrita no endereço 1, c15 lê o endereço 2 e c16–c17 leem o endereço 3. A retenção do endereço 0 foi observada nas janelas programadas.

### Palavras e 32 trajetórias por bit

| Ciclo | Endereço | Esperada | D na captura | Q após captura | DATA nos dois pontos | Menor margem conjunta (ns) |
|---:|---:|---|---|---|---|---:|
| 14 | 1 | `0xAA` | `0xAA` | `0xAA` | `0xAA` | 6,040 |
| 15 | 2 | `0x0F` | `0x0F` | `0x0F` | `0x0F` | 6,021 |
| 16 | 3 | `0xF0` | `0xF0` | `0xF0` | `0xF0` | 6,001 |
| 17 | 3 | `0xF0` | `0xF0` | `0xF0` | `0xF0` | 6,020 |

Cada entrada abaixo mostra **D/Q/DATA · margem conjunta em ns**. A margem conjunta é o menor tempo entre a validade sustentada de SA/SAB e a validade sustentada de D até a captura.

| Bit | c14 | c15 | c16 | c17 |
|---:|---|---|---|---|
| 0 | `0/0/0` · 6,109 | `1/1/1` · 6,377 | `0/0/0` · 6,105 | `0/0/0` · 6,128 |
| 1 | `1/1/1` · 6,383 | `1/1/1` · 6,377 | `0/0/0` · 6,088 | `0/0/0` · 6,109 |
| 2 | `0/0/0` · 6,108 | `1/1/1` · 6,377 | `0/0/0` · 6,105 | `0/0/0` · 6,128 |
| 3 | `1/1/1` · 6,334 | `1/1/1` · 6,326 | `0/0/0` · 6,001 | `0/0/0` · 6,020 |
| 4 | `0/0/0` · 6,135 | `0/0/0` · 6,133 | `1/1/1` · 6,377 | `1/1/1` · 6,378 |
| 5 | `1/1/1` · 6,367 | `0/0/0` · 6,089 | `1/1/1` · 6,374 | `1/1/1` · 6,375 |
| 6 | `0/0/0` · 6,040 | `0/0/0` · 6,042 | `1/1/1` · 6,314 | `1/1/1` · 6,311 |
| 7 | `1/1/1` · 6,327 | `0/0/0` · 6,021 | `1/1/1` · 6,317 | `1/1/1` · 6,314 |

O caso limitante foi **c16, bit 3**. SA/SAB estavam válidos desde 213,698 ns, D desde 214,052 ns e a captura ocorreu em 220,053 ns. Margem conjunta de **6,001 ns**. O CSV guarda a margem de D e a margem regenerativa separadamente. [32 caminhos FF](../build/phase3/strongarm_uniform_ff_20261201_tentativa2/FF/lanes.csv)

### Caminhos com falha histórica na macro C

| Caminho | C original FF, D/Q/DATA | v6 física FF, margem conjunta (ns) | Uniforme FF, D/Q/DATA | Uniforme FF, margem conjunta (ns) |
|---|---|---:|---|---:|
| c15, bit 6 | `1/1/1` | 6,154 | `0/0/0` | 6,042 |
| c15, bit 7 | `1/1/1` | 6,132 | `0/0/0` | 6,021 |
| c16, bit 3 | `1/1/1` | 6,116 | `0/0/0` | 6,001 |
| c17, bit 3 | `1/1/1` | 6,144 | `0/0/0` | 6,020 |

## SCLK, correntes e recuperação

| Ciclo | WL50↑ (ns) | SCLK50↑ no tronco (ns) | Atraso SCLK após WL (ps) | Módulo de BLB−BL a 1 µA do tail (mV) | Última recuperação (ns) |
|---:|---:|---:|---:|---:|---:|
| 14 | 172,986 | 173,317 | 331,1 | 316,5–386,8 | 183,477 |
| 15 | 193,038 | 193,313 | 275,7 | 143,3–223,9 | 203,475 |
| 16 | 213,038 | 213,314 | 276,5 | 152,0–222,8 | 223,483 |
| 17 | 233,032 | 233,314 | 281,7 | 161,8–238,6 | 243,483 |

Nos 32 caminhos, BLB−BL teve o sinal esperado no início de condução pelo marcador de 1 µA. A recuperação incluiu bitlines, SA/SAB e os dois nós intermediários de cada StrongARM. O último nó recuperado chegou ao estado estável até 243,483 ns. `edges_ff.json` reúne os cruzamentos de WL e SCLK em 20/50/80% e as janelas de amostragem.

**Tail/PRECH em FF.** Houve simultaneidade acima de 1 µA em 32 janelas, de 39,3–57,0 ps, começando 3,038–3,046 ns após as respectivas capturas. Dentro das janelas, os picos de tail ficaram em 5,38–11,68 µA, o maior módulo de corrente de dispositivo PRECH ficou em 23,55–51,10 µA por janela e `|WL|` ficou abaixo de 0,45 mV. A carga integrada de tail nessas janelas foi de 0,135–0,332 fC por caminho. Os oito núcleos concluíram a recuperação em todos os ciclos. A simultaneidade é um diagnóstico em FF a acompanhar no PEX físico. A evidência funcional passou nos critérios C250. [Intervalos tail/PRECH](../build/phase3/strongarm_uniform_ff_20261201_tentativa2/prech_overlap_ff.csv)

Na avaliação, os picos individuais dos MOS de reset ficaram em 1,12–14,17 µA. O pico da soma dos módulos das correntes dos drenos do estágio de saída do AND2 ficou em 1.329,31–1.330,59 µA. A métrica é do conjunto de dispositivos do estágio.

### Comparação C250

| Métrica | Uniforme TT | Uniforme SS | v6 física FF | Uniforme FF |
|---|---:|---:|---:|---:|
| Escritas | 6/6 | 6/6 | 6/6 | 6/6 |
| Retenção Q/QB | 48/48 | 48/48 | 48/48 | 48/48 |
| Palavras e caminhos | 4/4 · 32/32 | 4/4 · 32/32 | 4/4 · 32/32 | 4/4 · 32/32 |
| Margem mínima SA/SAB e D (ns) | 4,469 | 1,612 | 6,116 | 6,001 |
| Tap 80 → tronco SCLK50↑ (ps) | 655,1–658,7 | 946,4–950,0 | 408,9–416,0 | 500,5–503,6 |
| Slew tronco 20–80% na subida (ps) | 873,2–879,1 | 1100,9–1104,2 | 551,3–558,8 | 723,7–737,0 |
| Slew tronco 80–20% na descida (ps) | 299,6–300,4 | 388,8–389,5 | 185,2–186,3 | 254,2–255,1 |
| Skew interpolado dos oito ramos SCLK50↑ (ps) | 7,92–7,97 | 7,82–7,90 | 0,59–0,61 | 7,40–7,54 |
| Pico de tail nos StrongARM (µA) | 86,5–113,6 | 53,6–79,2 | 148,8–158,7 | 121,4–149,8 |
| Simultaneidade tail/reset a 1 µA (ps) | 341,9–415,0 | 65,0–212,2 | 452,7–468,1 | 629,3–673,4 |
| Simultaneidade tail/PRECH em recuperação a 1 µA (ps) | 0,0–0,0 | 0,0–0,0 | 0,0–0,0 | 39,3–57,0 |
| Resultado | PASS virtual | PASS virtual | PASS físico | **PASS virtual** |

Em FF, a chegada do tronco a 50% atrasou 87,3–91,6 ps na subida e 38,7–40,8 ps na descida frente à v6 física FF. A margem mínima diminuiu 115 ps frente à v6 FF e ficou em 6,001 ns. A menor margem entre os três corners virtuais é a de SS, de 1,612 ns. Na v6 os números de margem e corrente de StrongARM se referem aos três núcleos físicos. Skew e bordas usam interpolação sobre as amostras nativas.

## Fechamento e próximo passo

**`VIRTUAL_UNIFORM_PASS_FF`**. Fecha a validação funcional **virtual C250 em TT, SS e FF** para o mesmo binding e os mesmos oito StrongARM. Nos quatro caminhos com falha histórica, o FF uniforme entregou os zeros corretos em D/Q/DATA. A nova geometria ainda precisa de evidência elétrica própria.

A próxima etapa recomendada é **planejar o layout uniforme**. Depois, gerar GDS, LEF e PEX da nova geometria, verificar DRC/LVS, repetir a avaliação elétrica pós-layout em TT/SS/FF e a regressão integrada de 18 ciclos. Caracterização elétrica, Fmax e Liberty exigem os respectivos dados qualificados.

## Arquivos

O ZIP desta rodada contém FF, seus arquivos selados, logs, medidas e manifesto. Os checkpoints anteriores guardam as ondas TT/SS, o log da primeira tentativa e as referências dos analisadores. Os comandos para reanalisar e, mediante autorização, reproduzir o teste em diretório novo estão em `build/phase3/strongarm_uniform_ff_20261201_tentativa2/REPRODUCAO_FF.md`.
