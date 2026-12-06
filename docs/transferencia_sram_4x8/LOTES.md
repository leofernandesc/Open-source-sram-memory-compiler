# Lotes da Release SRAM 4×8

O [fechamento funcional a 50 MHz](FECHAMENTO_FUNCIONAL_50MHZ.md) registra SS c26 conjunto, FF c8 derivado e o envelope operacional. Os resultados históricos abaixo preservam seus escopos.

O [fechamento nominal](FECHAMENTO_NOMINAL.md) acrescenta um ZIP compacto de auditoria
com base, código e hashes. O índice `build/liberty4x8_transfer_inventory/archive_index.json`
separa os lotes essenciais dos históricos, aponta os ZIPs brutos já existentes e
registra o SHA-256 e a origem local ou remota conhecida. As ondas pesadas ficam
uma vez por lote de origem. Os registros de publicação anteriores foram preservados.

`cleanup_candidates.csv` preserva a proposta de limpeza. O
[recibo de publicação e limpeza](../../characterization/phase3/sram4x8_nominal/transfer/sram4x8_verificacao_transferencia.json)
registra os digests remotos dos 22 ZIPs e sidecars, 12 lotes conferidos
internamente, a restauração isolada com reanálise e a remoção autorizada de
12 arquivos. A diferença medida no filesystem foi de 226.156.544 bytes.


## Publicação do fechamento nominal

O ZIP compacto aprovado e os novos lotes foram destinados à mesma release da
4×8, sem substituir os assets anteriores. O índice e os recibos leves desta
entrega ficam em [transfer](../../characterization/phase3/sram4x8_nominal/transfer/). O manifesto de
equivalência `pilot_v3_identity.json` registra por que as exportações
`1796481643765732128` e `1796494017490269491` têm hashes de ZIP distintos e
o mesmo conteúdo interno. A exportação bloqueada de 10h32 tem outro escopo.
O recibo do piloto coincide com o gate selado da campanha v3 completa.

### Lotes do fechamento funcional a 50 MHz

O [índice versionado](../../characterization/phase3/sram4x8_nominal/functional_50mhz/release_assets.json)
aponta o ZIP compacto r2, os dois ensaios c26 e os quatro perfis de
convergência de FF c8. O [mapeamento histórico](../../characterization/phase3/sram4x8_nominal/functional_50mhz/historical_mapping.json)
confere os 18 membros de referência já publicados em `02-compacta.zip`.
Os recortes nativos do ZIP r2 reproduzem os nove casos de ownership sem
os lotes brutos. Para conferir o observador FF a partir das fontes
brutas, use `review_ownership.py` com o ZIP dos quatro perfis e
`02-compacta.zip`, ambos acompanhados dos sidecars.

O [recibo de verificação funcional](../../characterization/phase3/sram4x8_nominal/functional_50mhz/sram4x8_verificacao_funcional_50mhz.json)
registra os hashes remotos dos quatro novos ZIPs e sidecars. Os dois
lotes SS e a auditoria r2 foram baixados e restaurados em isolamento.
O replay reproduziu o PASS conjunto, a falha DATA-only e os nove casos
de ownership. A remoção autorizada das duas ondas e dos dois arquivos
de corrente liberou 297.070.592 bytes no filesystem. Os decks e recibos
locais e os lotes brutos da release permanecem disponíveis.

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
