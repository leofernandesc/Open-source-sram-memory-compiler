# SRAM 8×8 StrongARM — PEX distribuído do try3

**PASS_DISTRIBUTED_RC_DC_LVS_AND_PROBES**. Contorno 579 × 519 µm; GDS aprovado f1451a4d99297340da3d04da4449d47a499796819fe807626a97f982bcbe1004. Netlist canônico extracted_rc.spice SHA-256 96652f92f6ef8a5d697712f7fc9bd89c792df7ca6bf1e03df266d96fb8096992. Há 2.239 MOS, 17 pinos, 18.615 R e 15.354 C. O LVS DC obteve correspondência única com o esquemático P2.

VSS apareceu explicitamente no RC bruto e no C-only. A omissão observada no cabeçalho LVS em P2 não se repetiu nesta exportação Magic 8.3.703. Só a ordem do cabeçalho foi normalizada, sem acrescentar ligações. VDD e VSS têm 3.597 e 2.772 nós resistivos e alcançam 1.948 e 1.915 terminais MOS, respectivamente, sem curto entre si. Mediu-se resistência efetiva positiva em todas as oito sondas locais de ambas as redes. Os recebidos brutos e o ajuste de cabeçalho de P2 permanecem no pacote.

RC/C-only comparou 6.411 pares após contração dos componentes resistivos. Das nove divergências brutas, todas convergiram sem alterar a tolerância (0,0001 fF absoluta, 10⁻⁵ relativa). A restauração auditada repôs 123 literais de substrato subatto no RC e recuperou um literal arredondado no C-only de suas tabelas Magic nativas. Os CSVs bruto e final, o registro das correções e os arquivos nativos permitem reproduzir a análise.

## Medições

Capacitância incidente explícita, somada uma vez por capacitor entre a rede e o resto do circuito. As cargas P1 eram capacitores concentrados adicionais ligados a VSS. A comparação é de escala, sem equivalência de distribuição ou atraso. Resistência de sinais é o caminho de menor soma entre as sondas indicadas; alimentação utiliza a diagonal da matriz de transferência calculada por injeção unitária.

| Rede | 8×8, C incidente (fF) | 4×8 candidate_480_v7 (fF) | C adicionada em P1 (fF) | 8×8, R aos pontos mapeados (Ω) |
|---|---:|---:|---:|---:|
| BL/BLB por ramo | 64,01–79,01 | 52,71–65,33 | 80 | 691–1.148, entrada de sense até acessos |
| WL por linha | 62,95–69,12 | 63,96–66,39 | 15 | 585–616, saída até gates |
| READ_SELECT | 34,82 | 36,69 | 15 | 1.692,46 até D |
| READ_Q | 59,27 | 60,44 | — | 252–715 |
| Clock de captura de entrada, n75 | 33,73 | 29,10 | — | 106–629 |
| Clock de captura de entrada, n76 | 24,44 | 18,91 | — | 87–629 |
| PCLK | 366,71 | 74,65 | 20 | 161 até decoder; 713 até qualificador da linha 7 |
| SCLK | 161,93 | 179,43 | 180 | 716–718 até gates tail; 4×8 862–865 |
| VDD | 14.700 | 6.300 | — | 8,56–13,10 efetiva; 4×8 382,28–386,74 |
| VSS | 16.009 | 6.981 | — | 5,96–14,02 efetiva; 4×8 16,94–21,24 |

Na coluna 7, BL/BLB medem 77,10/77,22 fF (−0,13 fF), versus 64,50/63,65 fF (+0,84 fF) na 4×8. Os pontos de VDD/VSS são sondeados nos landings correspondentes; o maior desvio de localização é 2,32 µm em VDD. Os maiores acréscimos de carga de controle estão em PCLK. Nenhuma conclusão de temporização foi inferida das somas de R/C.

physical_probes.json cobre pinos, endereço registrado, DEC, WL, seleção/captura, fases, FFs de dados/saída, buffers/enable, nós do StrongARM e Q/QB das 64 células. As sondas de BL/BLB e SCLK incluem gates MOS identificados pela topologia. binding.spice apenas renomeia os nós bijetivamente e contém os nomes seguros para uso posterior pelo simulador. A inversão do mapeamento reproduziu todas as cartas e valores do RC canônico.

## Ferramentas e reprodução

O patch de precisão Magic do commit Danilo 83d19301d5aa05a3c44139ec7310c03dfa75968b foi recuperado, aplicado à cópia local de Magic 8.3.703 e verificado no binário e nas cartas rnode de 17 dígitos. O portcache consta no recibo histórico do Danilo, incluído como evidência. O patch e o binário de portcache não estavam no commit, no histórico examinado ou nos artefatos locais. A conversão foi executada com precisão, sem portcache; a regressão histórica de desempenho não foi repetida. A extração física levou 915 s; RC/C-only, 69 s. Um worker EDA por vez, 1.800 MiB de memória e 2.200 MiB combinados no contêiner. Preflight registrou 2.750 MiB disponíveis de RAM, 2.006 MiB de swap livre e 2.992 MiB livres em disco.

O pacote contém as saídas nativas para auditoria e a instalação Magic compilada. Use o checkout Leonardo com a imagem Docker pinada e os caminhos preservados. Para regenerar a extração, use extract.sh e convert.sh em um diretório novo sob build. Para repetir só a auditoria, use audit.py e probes.py via physical/eda.sh com os diretórios da extração, do try3 e da baseline conforme as opções dos scripts. O arquivo .mag é uma cópia de trabalho do GDS reimportado; nenhum GDS ou layout fonte foi editado. Não houve SPICE transiente nem caracterização elétrica.
