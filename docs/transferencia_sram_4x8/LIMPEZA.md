# Limpeza e verificação da transferência

- Espaço disponível no filesystem do checkout ao iniciar: **535,707,648 bytes**.
- Espaço disponível ao fechar a limpeza: **4,643,143,680 bytes**.
- Ganho líquido medido: **4,107,436,032 bytes (3.83 GiB)**.
- Conteúdo dos 263 arquivos removidos: **4,284,331,665 bytes (3.99 GiB)**. A diferença para o ganho líquido inclui alocação e outras escritas locais.

Inventário inicial: 4,2 GiB em build/phase3. Maiores conjuntos: convergência v2 1,7 GiB, revalidação compacta 677 MiB, compactação física 483 MiB e regressão integrada r05 409 MiB.

Os lotes foram comprimidos em diretório temporário em RAM e verificados contra os arquivos originais. Para cada remoção, conferiram-se publicação da Release, estado uploaded, tamanho, digest remoto SHA-256 e sidecar obtido por download, além de ausência de ngspice, containers SRAM ativos e handles abertos nos arquivos. O CSV registra caminho, tamanho, SHA-256 e backup por arquivo. Vistas físicas finais, scripts, decks, bindings, recibos leves, PDK e checkout do Danilo foram preservados.

ZIPs históricos em Downloads sem correspondência integral demonstrada ficaram preservados. Os ZIPs temporários que corresponderam à Release foram descartados após verificação. Nenhum novo SPICE, DRC, LVS ou PEX foi executado.

## Assets verificados e conteúdo removido

| Backup | SHA-256 remoto | Arquivos removidos do SSD | Bytes dos arquivos removidos |
|---|---|---:|---:|
| [01-fisico.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/01-fisico.zip) | `df40e3886a2a9ae4578ad60c5d89a23052f428db8db5adad3f3603eb92377154` | 0 | 0 |
| [02-compacta.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/02-compacta.zip) | `a77855c60e80c98944ae292feba9c3eccf99af234695632875f0dfdff882a8d4` | 18 | 687595330 |
| [03-r05.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/03-r05.zip) | `1946595cb8e4f4f011d27dc6c61ea6f4784328761c7755353a42908b33842245` | 22 | 764460776 |
| [04a-convergencia.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/04a-convergencia.zip) | `ad336d56863d0ab81fb40519c294dcc7c9df36b0cc2bb1b0ddcd7fc4d3738f68` | 47 | 1028545620 |
| [04b-convergencia.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/04b-convergencia.zip) | `26596dbd834965e4c9f05271e2d115026743cd13a0b9c6d324f7b68440f76005` | 46 | 1057239908 |
| [05-virtual.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/05-virtual.zip) | `b317eb5179bb284f86774869257bcba5570bf8347cc21b9d6a9a35515fd7b0c8` | 10 | 279753738 |
| [06-intermediarios.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/06-intermediarios.zip) | `d996b8c50bde6087dc29e5d00b8fe605b145caa61d0ec3bc4e6f58748efb2285` | 120 | 466736293 |
| [07-referencia-legada.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/07-referencia-legada.zip) | `dc929f66a9779221696c8b00afb03deadc9838906a4005df959d5797d939d17d` | 0 | 0 |
| [07b-referencia-e-snm.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/07b-referencia-e-snm.zip) | `afd7e0174692b3309a41c95e1923352cb0fed32b61775aca8562dde1294803a2` | 0 | 0 |
| [08-caracterizacao.zip](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/download/sram4x8-phase3-transfer-20261203/08-caracterizacao.zip) | `5760f1c059e581c1d5315952d1cc2f440c7a636fa3d96c27bd43c1aeac1a343b` | 0 | 0 |

[Lista dos arquivos removidos](arquivos_removidos.csv) · [Recibo dos assets](assets_publicados.json)

Restauração verificada em checkout separado a partir dos lotes 01, 02, 03, 07 e 07b: os 319 modelos conferiram e a análise offline reproduziu os seis vereditos, incluindo o FF integrado INCONCLUSIVO. A validação usou apenas Python e os dados já arquivados.
