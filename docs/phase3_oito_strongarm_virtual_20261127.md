# Fase 3 · Oito StrongARM na SRAM 4×8

## Resumo

A variante experimental usa oito núcleos StrongARM de 11 MOS, um por coluna. As colunas 3, 6 e 7 são as do PEX integrado v6. As colunas 0, 1, 2, 4 e 5 recebem instâncias do PEX da célula isolada e dois adaptadores de saída por coluna. A bancada observa o circuito completo, incluindo a resposta ativa das bitlines e da distribuição de SCLK.

**`VIRTUAL_UNIFORM_PASS` em TT na C250.** A simulação completou 250 ns em 57 min 54 s, com 4/4 leituras corretas, 6/6 escritas e 48/48 pares Q/QB retidos nas janelas previstas. SS e FF estão `NOT_RUN`.

## Referência e preservação

| Fonte | Identidade e uso |
|---|---|
| Git | Worktree separado da branch `feature/phase3-infra-leonardo`, HEAD `8e1d961d65054b59f9032ed5f9338d9ee4353c33` |
| Macro C | Referência histórica com oito senses de 7 MOS. Seu checkout foi consultado em leitura |
| GDS v6 | `315c2ebceb2bc4cf258fa63be2279843805db3010637d0c273aea9db12813e37` |
| LEF v6 | `39f09e853f89e7693523588c5c2d28fb217c8c9710fd18cd09b2bd813be0d5c7` |
| PEX v6 | `a1e812f717b91089596a10380eb14b53991678513d6db795e28383d02912474f` |
| Binding v6 | `3b6f7205476b79d02754ba081a7d2eb2ef9d372670daf26067d3d0cb5745e76d` |
| PEX isolado | `98af564ffed93c22360ff10a78944021bc9962900d754c246c659a193a9af29d` |
| Binding virtual | `6c1aec46f46879591afe35ab18577d3d2ada61c1a8c11992c8a8a47410ae0f77` |

A auditoria conferiu a cadeia GDS–LEF–PEX com os recibos do v6 e confirmou LVS único para o PEX e para a célula isolada. O DRC zero pertence ao GDS v6. O vínculo do binding com o PEX foi conferido cartão por cartão, incluindo uma bijeção entre os nós originais e os nomes usados no simulador. A aprovação física se aplica às fontes. Esta variante tem netlist híbrido.

A alimentação de cada núcleo e dos buffers usa os terminais VDD/VSS do ramo original, preservando o retorno distribuído. O decoder, as wordlines, a pré-carga, o equalizador, os write drivers, a cadeia de clock, os muxes, os FFs e a interface pública permanecem com os mesmos cartões. As instâncias de 3/6/7 e seus buffers permanecem as do v6. Os seis eventos de escrita e o histórico analógico completo foram mantidos. A C250 de 250 ns serve como primeiro contraste integrado e inclui o condicionamento que um recorte mais curto exigiria revalidar.

## Topologia e conectividade

| Função por núcleo | Quantidade | W/L em µm |
|---|---:|---|
| Par diferencial NMOS | 2 | 0,65/0,15 |
| Tail NMOS | 1 | 0,98/0,15 |
| NMOS regenerativos | 2 | 0,98/0,15 |
| PMOS regenerativos | 2 | 1,89/0,15 |
| PMOS de reset | 4 | 0,84/0,15 |

O mapa de portas da célula é `BL BLB SCLK VDD VSS SA SAB`. Com SCLK baixo, os quatro PMOS levam as duas saídas e os dois nós intermediários ao nível alto. Na avaliação, BL controla a descarga da ramificação que termina em SAB e BLB controla a descarga que termina em SA. Assim BL > BLB produz SA alto e SAB baixo. O caminho de SA atravessa `buf_1` não inversor, mux e FF de saída. SAB tem o segundo `buf_1` do par. Os bulks NMOS pertencem à rede VSS e os PMOS à rede VDD. W/L, topologia regenerativa, polaridades e reset foram auditados no esquemático, no PEX isolado e nos três núcleos físicos já integrados.

| Bit | Implementação | BL / BLB no ponto de inserção | SCLK no ponto de inserção | Rotas legadas dirigidas pelos buffers |
|---:|---|---|---|---|
| 0 | PEX isolado | `pnode8188 / pnode8200` | `pnode8801` | `pnode6158 / pnode8382` |
| 1 | PEX isolado | `pnode8212 / pnode8224` | `pnode8768` | `pnode6150 / pnode8388` |
| 2 | PEX isolado | `pnode8402 / pnode8414` | `pnode8771` | `pnode6142 / pnode8418` |
| 3 | PEX v6 | Preservado | Preservado | Preservadas |
| 4 | PEX isolado | `pnode8432 / pnode8444` | `pnode8780` | `pnode6129 / pnode8448` |
| 5 | PEX isolado | `pnode8260 / pnode8272` | `pnode8783` | `pnode6121 / pnode8454` |
| 6 | PEX v6 | Preservado | Preservado | Preservadas |
| 7 | PEX v6 | Preservado | Preservado | Preservadas |

`changes.json` identifica os terminais, papéis dos MOS e os acessos às quatro linhas. A conectividade identifica os MOS pelo circuito e pelo mux A1. Os sufixos das cinco instâncias nativas remanescentes na geometria v6 são compactados e foram usados apenas como rótulos. A auditoria encontrou 16 grupos resistivos distintos de bitline e 64 nós de armazenamento Q/QB distintos, com seus transistores de acesso associados às quatro WL. Cinco instâncias hierárquicas novas e dez `buf_1` foram acrescentados. A comparação com o binding selado garante a preservação de D/Q, do acionador de SCLK e da ordem dos 16 terminais públicos que aparecem no wrapper.

### Tratamento de parasitas

- Foram removidos **35 MOS** exclusivos dos cinco senses antigos e **36 capacitores**, incidentes às cinco ilhas NTAIL que perderam todos os terminais ativos. Nenhum resistor foi removido. A expansão da macro no simulador soma 1.845 MOS, 17.007 resistores e 12.996 cartões de capacitância.
- Os R/C de interconexão de BL/BLB, SCLK, alimentação e das rotas SA/SAB foram preservados. As rotas antigas de SA/SAB passam a ser conduzidas pelos buffers. O clock tem como ponto de ligação o terminal do tail antigo em cada ramo, de onde a célula usa seu RC interno extraído para os cinco gates. Os vestígios de interconexão de gates anteriores permanecem no modelo de base. O modelo não representa o redesenho dessas rotas em uma geometria futura.
- Cinco instâncias copiadas do PEX isolado preservam **11 MOS, 113 R e 84 C por núcleo**. As somas explícitas incidentes foram **0,64804 fF em BL**, **0,64793 fF em BLB**, **13,20089 fF em SCLK**, **12,06283 fF em SA** e **12,69545 fF em SAB**. A diferença SA/SAB é 0,63262 fF por célula isolada. Os valores descrevem capacitores explícitos, sem incluir a capacitância intrínseca dos MOS.
- No grupo resistivo de SCLK, a soma explícita da infraestrutura caiu de **151,20699 para 150,23636 fF** com a remoção de cinco acoplamentos para NTAIL. Os cinco novos PEXs acrescentam **66,00445 fF** incidentes, chegando a **216,24081 fF** no inventário híbrido. O acoplamento C131 entre SCLK e PRECH foi preservado em **7,54254 fF**, entre `pnode8757` e `pnode8653`. Soma incidente contabiliza acoplamentos a redes com atividade própria e não é uma capacitância equivalente dinâmica. O resultado elétrico deve ser lido nas bordas e na resposta do driver.
- Nenhuma placa adicional ficou ligada apenas a capacitores depois da transformação. Nenhum novo aterramento, clamp, atraso, alimentação ideal interna, callback elétrico ou fonte ideal de SCLK foi introduzido.

## Bancada e critérios congelados

SKY130A a 1,8 V e 27 °C, rampa original, Gear/KLU, `tran 10p 250n 0 25p`, ngspice 44.2. Os três decks só diferem na seleção `.lib`. As janelas C250 históricas usam seleção física de WL/endereço, captura por coluna, decisões estáveis em D e SA/SAB e palavra em +1,0 e +1,5 ns após a queda nominal do CLK público. O observador usa bandas 0,36 V e 1,44 V e registra faixa intermediária sem reclassificar um cruzamento isolado como erro digital. Correntes simultâneas usam marcador diagnóstico de 1 µA. O observador de barramento C250 inspeciona host aberto na leitura e oposição sustentada de correntes na fase estável de escrita. A regressão de 18 ciclos, propriedade em todos os handoffs, caracterização de alta impedância e prazos públicos continuam em separado.

O runner congela os SHA-256 do deck, binding, PEX, buffers, mapa e dos 319 arquivos do fechamento de modelos. Limites por execução de 115 min totais e 20 min sem progresso de fase ou de tempo simulado; a exportação tem o limite total. As durações históricas C250 v6 foram aproximadamente 65 min em TT, 70 min em SS e 47 min em FF. O runner anota preparação, solução inicial, avanço transiente e exportação. Tentativas anteriores são preservadas e rejeitadas como destinos de uma nova execução. Nesta árvore, SS/FF estão preparados para execução serial, condicionada ao resultado TT e aos recursos disponíveis.

## Comparação

### Resultado funcional TT

| Ciclo | Linha | Esperado | D na captura | Q após captura | DATA nos dois pontos | Menor margem conjunta | Recuperação completa |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 14 | 1 | `0xAA` | `0xAA` | `0xAA` | `0xAA` | 4,541 ns | 184,799 ns |
| 15 | 2 | `0x0F` | `0x0F` | `0x0F` | `0x0F` | 4,486 ns | 204,773 ns |
| 16 | 3 | `0xF0` | `0xF0` | `0xF0` | `0xF0` | 4,469 ns | 224,792 ns |
| 17 | 3 | `0xF0` | `0xF0` | `0xF0` | `0xF0` | 4,494 ns | 244,791 ns |

A menor margem conjunta é o menor tempo de estabilidade de D e do par regenerado SA/SAB antes da captura por bit. Os 32 caminhos de leitura passaram, com quatro seleções de linha conferidas e armazenamento correto antes e depois das leituras. As seis escritas tiveram endereço, WL, WE e palavra válidos. Os 48 pares de retenção são oito bits por janela de escrita observada. A primeira subida acima de 1 µA no tail encontrou o sinal esperado de BLB−BL em 32/32 caminhos. A magnitude nesse marcador ficou entre aproximadamente 304 e 672 mV. O modelo não isola contribuição de kickback em relação ao desenvolvimento normal das bitlines.

O waveform completo tem 15.325 amostras, passo máximo de 25 ps e vetores de tensão e corrente na mesma malha temporal. A partida registrou o mesmo aviso de matriz singular em `pnode8066` do TT v6 e convergiu com `Transient op finished successfully`. A execução saiu com código zero e exportou ambos os arquivos até 250 ns. Nenhum novo transiente foi necessário para análise. Os testes verificaram geração determinística, preservação do estímulo, delta de cartões, polaridade, bulks, pinos e ausência de novas placas ligadas apenas por capacitância. Foi possível reconstruir o deck selado a partir do subconjunto de fontes incluído no ZIP.

### Efeito elétrico em TT

| Indicador, ciclos 14–17 | v6 pós-layout | Oito StrongARM virtual |
|---|---:|---:|
| Capacitância explícita incidente em SCLK | 151,21 fF | 216,24 fF |
| Tap 80 a tronco, cruzamento 50% na subida | 541–550 ps | 655–659 ps |
| Subida 20–80% no tronco | 680–691 ps | 873–879 ps |
| Descida 80–20% no tronco | 222–223 ps | 300 ps |
| Menor margem conjunta SA/SAB e D | 4,609 ns | 4,469 ns |
| Picos do tail por StrongARM | 109–120 µA | 87–114 µA |
| Simultaneidade tail/reset por StrongARM na subida, marcador de 1 µA | 186–234 ps | 342–415 ps |
| Carga do tail integrada na simultaneidade na variante | Referência por coluna no arquivo histórico | 14,56–20,04 fC |
| Simultaneidade tail e PRECH na recuperação, mesmo marcador | 0 ps | 0 ps |
| Pico da soma dos módulos de I$_D$ no estágio de saída do AND2 | 1.067 µA | 1.110–1.111 µA |

No tronco, os cruzamentos ascendentes de 20%, 50% e 80% ocorreram **42–45 ps**, **109–114 ps** e **232–238 ps** mais tarde. Na descida, as transições correspondentes atrasaram 96–98 ps em 20%, 48–50 ps em 50% e 19–20 ps em 80%. Nos oito gates do tail, o atraso em 50% na subida ficou entre 109 e 122 ps diante do terminal observado em cada coluna v6. O skew interpolado de 50% da subida entre os oito ramos foi de aproximadamente 8 ps. Esta estimativa deve ser interpretada com os intervalos de amostragem preservados no JSON, sobretudo para diferenças subamostra. A captura se manteve nos instantes da v6 no alcance da resolução temporal.

A sobreposição na subida também aumentou nas colunas físicas preservadas 3/6/7, de 186–234 ps para 342–410 ps. Como essas três colunas mantiveram os mesmos dispositivos e conexões locais, a evolução é consistente com o efeito elétrico da carga compartilhada sobre a borda. A grandeza de 406–415 ps nas cinco colunas novas também incorpora as diferenças do modelo local de inserção. A corrente em simultaneidade inclui carga/descarga dos nós. Os oito núcleos recuperaram SA/SAB, os nós intermediários e as bitlines depois de cada leitura. Nenhuma falha funcional, perda de retenção ou interferência impeditiva com PRECH foi observada em TT.

### Comparação por revisão e cobertura

| Verificação | C original | v6 híbrida física | Oito StrongARM virtual |
|---|---|---|---|
| TT | C250 `FAIL`, c16/c17 = `0xF8` | C250 `PASS` | C250 `PASS`, 32/32 caminhos de leitura |
| SS | `PASS` na fixture integrada de 18 ciclos | C250 `PASS` | `NOT_RUN`, deck selado |
| FF | C250 `FAIL`, c15 = `0xCF`, c16/c17 = `0xF8` | C250 `PASS` | `NOT_RUN`, deck selado |
| Captura D/Q | Em TT/FF, propagou as decisões erradas do sense | Oito bits corretos na C250 TT/SS/FF | Oito bits corretos nas quatro leituras TT |
| Recuperação | Sem comparativo completo dos oito ramos pelo observador atual | C250 TT/SS/FF, StrongARM 3/6/7 | C250 TT, oito núcleos, bitlines e reset recuperados |
| Integridade de escrita | SS 6/6 por readback. Bitcells nos casos de falha da C250 preservadas | 6/6 na C250 por corner | 6/6 e 48/48 pares retidos em TT |
| Propriedade do barramento | SS 18/18 pelo observador revisado | Evidência de host aberto na leitura e sem oposição sustentada nas escritas normais da C250 | Mesma evidência restrita na C250 TT |
| Efeito sobre SCLK | 134,40 fF explícitos incidentes, referência física | 151,21 fF explícitos incidentes. TT, tap 80 → tronco em 541–550 ps | 216,24 fF explícitos incidentes. TT, tap 80 → tronco em 655–659 ps |

A campanha serial adicional teria referência de cerca de 117 min apenas para SS e FF pela duração histórica da v6. A rodada foi concentrada no transiente prioritário TT e na entrega auditável. Os decks SS e FF estão prontos e seus observadores usam a mesma referência por corner. A regressão de 18 ciclos permanece fora da evidência da variante uniforme.

Referências históricas incluídas no pacote. [Relatório v6](../referencias/docs/phase3_triple_strongarm_20261122.md) · [C250 v6](../referencias/docs/phase3_fechamento_funcional_strongarm_20261122.md) · [Controle FF original](../referencias/docs/phase3_controle_ff_e_layout_strongarm_20261122.md)

## Limitações e decisão física

A C250 cobre quatro leituras em três linhas, seis escritas nas quatro linhas e as respectivas janelas de retenção. O ensaio observa o efeito elétrico dos oito senses no PEX compartilhado. Os deslocamentos de fase, indicadores de kickback e correntes anotados serão medidas do modelo híbrido. Eventuais diferenças menores que os intervalos de amostragem são estimativas interpoladas. Correntes dos drenos de saída do AND2 indicam esforço do acionador; esse agregado não mede energia nem potência da alimentação. A simultaneidade tail/reset pode incluir corrente de carga e regeneração.

**Decisão:** o resultado sustenta manter os oito StrongARM como candidata. O layout uniforme aguarda SS e FF virtuais. O menor próximo experimento é rodar uma C250 **SS** com o deck selado. A v6 teve sua menor margem nesse corner e o TT uniforme mostrou borda de SCLK mais lenta. Depois, a C250 **FF** deve conferir os defeitos historicamente específicos desse corner. A progressão física depende desses resultados. Se a candidata avançar, a verificação inclui DRC/LVS, extração nova, validação pós-layout e regressão de 18 ciclos. Offset estatístico, otimização de área e Liberty continuam fora do escopo desta execução. A qualificação elétrica da macro permanece `NOT_CHARACTERIZED`.

## Reprodução

O código está em `tools/strongarm_uniform/`. O manifesto `TT/changes.json` identifica a lista de fontes, seus tamanhos e hashes. Bancadas, logs e resultados pertencem a `build/phase3/strongarm_uniform_20261127/`. Os caminhos históricos referem-se à árvore de evidências `build/phase3/` e podem ser recuperados dos checkpoints sem alterar a branch de origem. O observador lê componentes das campanhas históricas e ferramentas auxiliares do mesmo checkout. Veja `REPRODUCAO.md` do pacote para comandos, dependências e procedimento de verificação.
