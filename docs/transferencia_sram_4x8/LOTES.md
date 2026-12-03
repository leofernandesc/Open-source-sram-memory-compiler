# Lotes da Release SRAM 4×8

[Release de transferência](https://github.com/leofernandesc/Open-source-sram-memory-compiler/releases/tag/sram4x8-phase3-transfer-20261203). Cada ZIP tem manifesto interno de membros e SHA-256 externo. Baixe os ZIPs e seus `.sha256`. Use [o guia](CONTINUIDADE.md) para restaurar. Prefira restaurar apenas os lotes necessários a cada etapa.

| Lote | Escopo | Raiz ao restaurar |
|---|---|---|
| `01-fisico.zip` | Vistas, PEX e recibos finais de macro_r05, 480 × 270 e 500 × 290. | Checkout Leonardo |
| `02-compacta.zip` | Campanha C250/integrada compacta, decks, vetores, ondas, recibos e referências integradas. | Checkout Leonardo |
| `03-r05.zip` | C250, integrada e ownership complementar de macro_r05. | Checkout Leonardo |
| `04a-convergencia.zip` / `04b-convergencia.zip` | Quatro perfis da v2 com ondas e dados de correntes; tentativa original interrompida no exportador. Restaurar ambas as partes. | Checkout Leonardo |
| `05-virtual.zip` | Campanhas e artefatos históricos dos oito StrongARM, incluindo diagnósticos de controle. | Checkout Leonardo |
| `06-intermediarios.zip` | Layouts e extrações intermediárias, registros físicos e tentativas da compactação. | Checkout Leonardo |
| `07-referencia-legada.zip` | Superfície de leitura dos observadores históricos e seus dados, destinada a um diretório irmão isolado. | `../Open-source-sram-memory-compiler` |
| `07b-referencia-e-snm.zip` | Complemento obrigatório do 07 para importar os observadores C250, mais resultados provisórios e scripts nominais de SNM. | `../Open-source-sram-memory-compiler` |
| `08-caracterizacao.zip` | Plano, evidência quantitativa de convergência, diagnóstico anterior e matrizes. | Checkout Leonardo |

A verificação do manifesto e as versões da imagem/modelos nos recibos são obrigatórias. O lote de referência copia somente artefatos usados pelo trabalho desta branch. O checkout de origem permanece separado. Os resultados pesados em lotes históricos podem ser mantidos fora do SSD de execução e restaurados sob demanda.
