# SRAM 4×8 a 50 MHz. Reanálise causal de SS c26 e fechamento derivado de FF c8

> Relatório histórico. A confirmação conjunta de SS c26 passou. Veja o [fechamento funcional](../../docs/transferencia_sram_4x8/FECHAMENTO_FUNCIONAL_50MHZ.md).

## SS c26. Onda DATA-only reanalisada

A campanha concluiu 566,5 ns em 2.461,44 s. A reanálise verificou 115 membros
do manifesto, 24 arquivos do recibo e o SHA-256 da onda local. A correção
mapeia todas as colunas públicas na ordem `PUBLIC` já validada pelo parser
histórico. O teste de integração usa a onda real, compara DATA0–7 com seu
cabeçalho e verifica o resultado causal. O JSON novo registra os hashes do
código corrigido, da onda e do recibo. O `INVALID_EVIDENCE` original permanece
selado e a reanálise registra **FUNCTIONAL_FAILED**, palavra lida **0xF0**.

| Evento na onda DATA-only | Tempo |
|---|---:|
| CSb/WEb cruzam 50% | 527,025 ns |
| DATA entra na banda válida | 527,028 ns |
| Seletor comum do MUX sobe a 50% | 529,549 ns |
| CLK público sobe a 50% | 530,025 ns |
| D do bit 4 cai a 50% | 530,392 ns |
| CLK local do bit 4 sobe a 50% | 530,451 ns |

DATA ficou válido **2,997 ns** antes de CLK↑50 em todos os bits e já
estava válido cerca de **2,52 ns** quando o MUX comutou. A instrumentação
mapeia `_44_.Y` e o seletor `_49_.S` do bit 4 ao mesmo nó `pnode5072`.
A sequência medida é controles → seletor do MUX → D → captura local.
Os quatro bits críticos tiveram **51,96–58,87 ps** entre D50 e CLK50,
ganho de apenas cerca de **4,1–4,6 ps** sobre a falha histórica.
Todos falharam em DIN válido antes de WE20 e em retenção do novo valor.
Isso demonstra que a antecedência externa de DATA, isoladamente, não
resolve a captura nessa condição. O atraso no caminho de seleção, que
só libera a entrada do latch depois da propagação dos controles, é a
explicação compatível com as ondas. A evidência não identifica se CSb
ou WEb domina individualmente esse caminho.

Os ensaios com antecipação conjunta de +1/+2 ns passaram em escrita,
retenção e readback. Nos bits 4–7, as menores margens D50→CLK50
foram **1,032 e 2,042 ns**. O +2 ns usou controles com 5 ns de
antecedência e host forte com 3,5 ns de antecedência programada,
no ponto de 20 ns de período. Isso sustenta a escolha operacional
conservadora. Como os ensaios de antecipação tiveram histórico
reconstituído, o fechamento da escrita original exige **uma única
confirmação conjunta de +2 ns**.

## Confirmação preparada

Transiente contínuo de **566,5 ns**, com o histórico de acessos c0–25
original e a transição FF→00 no endereço 2. A receita reproduz os
deslocamentos públicos de +2 ns: CSb e WEb começam a comutar em **525 ns**,
a fonte de payload muda em **525,1 ns**, e o host habilita em **526,5 ns**.
ADDR já seleciona a linha 2 e OEb permanece alto. CLK↑ continua em 530 ns,
a soltura do host em 544 ns e o readback em c27. A meta é DATA dentro
da banda correta por pelo menos **3 ns antes e 1 ns depois de CLK↑50**.
Esses são pontos de verificação, sem busca de setup/hold mínimo.

A primeira mudança ocorre **5 ns após CLK↓ de c25**, durante a fase baixa
do idle. O preflight confere os PWL anteriores, a fase de clock e o
binding. O analisador exige as quatro WLs e o strobe de escrita baixos
da antecipação até antes de CLK↑, além de conferir o conteúdo anterior,
captura local, DIN antes de WE20, ausência de sobreposição, retenção e
readback. Se passar, o fechamento vale para o histórico crítico e a
condição operacional ensaiada. Estimativa **40–50 min**, limite de
75 min. O supervisor mantém execução serial, retomada e ZIP automático.

## FF c8 e observador legado

`ownership_ff.json` preserva hashes, quatro perfis, quatro handoffs de
controle historicamente aprovados e a onda FF integrada original. O
resultado segue **PASS_DERIVED** para o handoff de c8, com os vereditos
brutos intactos. Os testes exercitam reversão de corrente com gate
desabilitado, contenção real mesmo com recuperação posterior, gate
indeterminado, recuperação tardia e sonda fraca ativa. O manifesto
`SHA256SUMS` sela os dois relatórios e o log de testes.

`din_q_legacy_plus_1ns` continua diagnóstico. A especificação exige
captura na subida de CLK e escrita durante a fase alta. O gate causal
exige DIN válido antes de WE20, além de verificação do caminho de
captura, retenção e readback.
