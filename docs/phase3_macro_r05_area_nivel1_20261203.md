# Compactação de nível 1 da SRAM 4×8

**Proposta em duas etapas.** Começar com **500 × 290 µm** (145.000 µm², redução de **29,3%**) e testar **480 × 270 µm** (129.600 µm², redução de **36,8%**) se o roteamento e a alimentação couberem. O contorno validado mede **540 × 380 µm** (205.200 µm²). A faixa de **29–37%** é uma estimativa de floorplan, sujeita ao fechamento físico e à revalidação elétrica.

![Floorplan medido da macro_r05 e proposta a 480 × 270 µm](../build/phase3/macro_r05_area_l1_20261203/floorplan.png)

## Ocupação atual

As medidas são a união das caixas de instância dentro de cada grupo, em µm². Caixas podem incluir espaço interno e se sobrepor entre grupos. Para os periféricos, as posições vêm do Magic e foram transladadas para as coordenadas do GDS pelo deslocamento registrado de (+135, −45) µm. Para a lógica, foram usadas as instâncias do GDS e os nomes da propriedade 61. [Medidas e coordenadas](../build/phase3/macro_r05_area_l1_20261203/medidas.json)

| Bloco | Instâncias | Área (µm²) | Envelope x × y (µm), arredondado |
|---|---:|---:|---|
| Matriz 6T | 32 | 7.728,0 | 135–273 × 135–191 |
| Decoder de linha | 1 | 3.647,7 | 0,5–99,3 × 76–113 |
| Drivers WL | 4 | 1.054,1 | 98–113 × 114–207 |
| Pré-carga/equalização | 8 | 1.154,1 | 133–358 × 94–104 |
| Drivers de escrita | 8 | 5.429,2 | 133–368 × 1–29 |
| StrongARM | 8 | 4.187,8 | 135–366 × 47–92 |
| Buffers do sense e taps locais | 16 + 16 | 133,1 | 141–364 × 65–95 |
| Registradores de entrada e saída | 20 | 505,9 | 231–415 × 35–74 |
| Muxes e tri-state de DATA | 24 | 486,3 | 233–411 × 35–76 |
| Cadeia de fase | 80 | 409,2 | 283–373 × 35–71 |
| Qualificação de linha, controle e clocks | 40 | 279,0 | 50–451 × 11–188 |
| Fill/taps da macro | 12.674 | 95.196,3 | 10–530 × 11–370 |

A faixa acima de **Y=270 µm** e a faixa à direita de **X=480 µm** não contêm blocos funcionais. Juntas, sem contar a interseção duas vezes, correspondem aos **75.600 µm²** da redução-alvo. Essas faixas contêm fill, taps e metais. Acima de Y=270 há aproximadamente **5.854 µm²** de união de met2–4 e **6.709 µm²** de met5. À direita de X=480 há **2.284 µm²** de met2–4 e **2.077 µm²** de met5, incluindo a interseção. A medição agrupa a pintura por camada e não classifica todos os seus nets. A área pode ser recuperada mediante reroteamento e reconstrução da malha, dos fill e dos taps.

## Arranjo proposto e limites

- **Matriz e WL.** Manter a matriz de **138 × 56 µm**, pitch **17,25 × 14 µm**, e reservar cerca de **22 µm** entre o bordo dos drivers WL e a matriz para acesso e subida de camada. Os drivers WL têm 17,28 µm de altura, acima do pitch de 14 µm da matriz. Preservar inicialmente o escalonamento atual. Manter a região entre a pré-carga e a matriz para convergir as 16 bitlines, pois os periféricos estão a pitch de **30 µm**.
- **StrongARM.** Primeiro testar uma fileira de oito núcleos a pitch de 30 µm, em X=135–373,77 µm. Cada núcleo ocupa **28,77 × 18,195 µm**, deixando **1,23 µm** entre caixas, sem contar acesso e vias. Reposicionar 5/6/7 conjuntamente. O bit 5 hoje está 27 µm abaixo e o retorno à fileira exige rerotear os vizinhos. Manter os 16 buffers e taps. Subir a pré-carga em 8 µm no estudo para abrir acesso acima dos buffers. Se as rotas não fecharem, manter um escalonamento controlado ou testar 4+4 em duas fileiras para aliviar congestão, com custo em altura e vias.
- **Periféricos e pinos.** Testar subir os drivers de escrita em 5 µm e concentrar captura/mux ao sul. A proposta reserva áreas separadas para a cadeia de fase e para controle, com o acionador de SCLK junto à entrada da rede compartilhada. Manter ordem elétrica, buffers e taps da cadeia de 80 inversores. Os 14 sinais públicos ocupam a borda inferior em met2 e hoje alcançam **X=394,06 µm** ou menos no LEF. Preservar nomes, direção, ordem de barramento e acesso de pinos. Gerar LEF do novo contorno.
- **Alimentação e DRC.** As barras met5 atuais vão de X=10,12 a 529,92 µm em várias alturas. Reconstruir distribuição e vias de VDD/VSS dentro do contorno menor, com retornos e alimentação local dos oito senses. Preservar poços, taps e acesso aos bulks. Confirmar espaçamento e enclosure de metais/vias, acesso para o roteador e liberdade das trilhas de BL/BLB, PRECH e SCLK. O mapa conceitual não resolve essas regras ou a congestão por net.

## Implementação proposta

1. Em uma variante independente, gerar o contorno de 500 × 290 µm, transferir o arranjo, refazer linhas digitais e replanejar a malha. Fechar primeiro os pares BL/BLB e a fileira de senses, depois WL, PRECH, SCLK e captura/DATA.
2. Conferir acesso, vias e retorno com a roteabilidade real. Reduzir a 480 × 270 µm após essa conferência. Se o pitch lateral for o gargalo, manter 500 × 290 µm ou escalonar pontualmente.
3. Para a geometria escolhida, regenerar GDS e LEF, executar DRC/LVS e extrair novo PEX. Priorizar SS na comparação elétrica pela margem C250 de **1,722 ns**. Medir carga e skew de SCLK, assimetria BL/BLB e alimentação local. Revalidar TT/SS/FF e ownership com o PEX novo antes da caracterização. [Baseline elétrico em SS](phase3_oito_strongarm_fisico_ss_20261202.md)

Esta rodada usou leitura offline de GDS, MAG e LEF. A identidade GDS/LEF/PEX da `macro_r05` foi verificada pelos três hashes do handoff. A geometria proposta ainda é um desenho de planejamento.

## Reprodução offline

A partir da raiz do worktree:

```bash
p=build/phase3/strongarm_uniform_physical_20261202
out=build/phase3/macro_r05_area_l1_20261203
docker run --rm --network none -v "$PWD:/work:ro" -w /work \
  --entrypoint python3 "$(head -1 "$p/toolchain.txt")" \
  -B tools/strongarm_area_l1/measure.py > "$out/medidas.json"
python3 -B tools/strongarm_area_l1/draw.py "$out/medidas.json" > "$out/floorplan.svg"
```
