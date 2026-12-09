# Critérios da regressão pós-layout

Todos os corners usam o mesmo PEX distribuído selado da macro v6. A
etapa C250 mantém o observador histórico do FF de 250 ns e as mesmas
janelas de dados, captura e retenção em todos os corners. O FF é
reproduzido offline. As correntes do barramento em C250 são uma
checagem complementar de oposição. A comprovação de alta impedância e
handoff do protocolo de 18 ciclos usa o ensaio integrado.

A fixture integrada é a revisão SS histórica de 370 ns, guarda de
1,5 ns, carga de 10 fF por bit, 1,8 V, 27 °C, 20 ns de período, slew
programado de 50 ps e passo máximo de 25 ps. O diff do deck exclui
instrumentação e seleção do corner e deve ser vazio. As três sondas
SA/SAB substituídas apontam a terminais dos StrongARM no novo PEX.
Os dados de propriedade passam pelo mesmo `review_cycles` arquivado
para SS, incluindo as provas em carga de 1 kΩ, a corrente de 50 µA, três
amostras nativas e testemunho de 50 ps. Esses marcadores delimitam a
resolução da bancada.

A leitura usa releitura da palavra completa no limite antes da sonda
fraca e exige um intervalo contínuo correto até essa observação. Os
oito D são conferidos nas respectivas capturas locais e os oito Q após
captura. O par regenerativo deve ter a polaridade correspondente. A
janela de ±100 ps e o observador histórico ficam registrados à parte.
O contrato ainda não fixa prazo público de `tREAD_VALID`. Um bit
medido na banda oposta na observação aplicável é FAIL. Banda indefinida,
ausência de cruzamento inequívoco ou cobertura insuficiente recebem
INCONCLUSIVO. Oito pares Q/QB por escrita são conferidos até a próxima
escrita da mesma linha ou até o fim do ensaio. Uma oposição persistente
ou inversão do estado retido é falha. Excursões fora das bandas são
registradas como diagnóstico se a polaridade e os endpoints permanecerem
corretos. Cada escrita exige readback da mesma palavra. Q deve preservar
o dado capturado entre leituras, inclusive durante escrita e idle.

A sobreposição tail/reset e o tail com a pré-carga são medidos pelo
mesmo marcador de 1 µA do FF físico anterior. O marcador e as correntes
são diagnósticos. A classificação de funcionalidade depende das palavras,
captura, retenção, propriedade e recuperação observadas.
