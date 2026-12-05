# ECO de temporização PCLK/SCLK da SRAM 8×8 try3

O ensaio TT arquivado concluiu 90 ns em 618,35 s. Armazenamento e retenção de 0xA4 passaram no endereço 7. Na leitura, DATA retornou 0x00. A sequência observada foi READ_Q ≈51,48 ns, PCLK na saída do driver 54,446 ns, PCLK no ponto mapeado do decoder 54,482 ns, DEC7 56,121 ns e WL7 no acesso 56,602 ns. O ponto de entrada mapeado do decoder é uma aproximação de rede. O novo PEX exporta também os gates físicos do decoder para separar distribuição e resposta interna. SCLK chega ao gate local do StrongARM por volta de 54,493 ns, 2,11 ns antes de WL7. A captura local de saída é próxima de 60,064 ns. O diferencial assinável à ativação está em `baseline_electrical.json`, extraído offline com as ondas autenticadas.

PCLK (n94) sai de Xmapped12749 (and3_2) e aciona a macro decoder e oito qualificadores WL. O PEX original mede 366,71 fF incidentes e 161/172/713 Ω de caminhos resistivos ao ponto mapeado do decoder, qualificador 0 e qualificador 7. O tap de fase n102 (Xmapped12791.Y) habilita a and3 de PCLK com a seleção de operação e o clock de captura. SCLK (n100, 161,93 fF) sai de Xmapped12837 (and2_4), combinando READ_Q com o tap n179 (Xmapped12826.Y). O tap n179 também alimenta PRECH por Xmapped12831. Deslocá-lo globalmente mudaria PRECH. A chegada quase simultânea dos dois controles, seguida pelo atraso do decoder e da WL, explica por que a amplificação se inicia antes de haver diferencial representativo. O tempo medido entre o ponto mapeado de PCLK e DEC7 inclui o decoder e a propagação até a sonda.

## Delta e gates

A primeira variante troca somente Xmapped12749 de and3_2 para and3_4, com a mesma função e pinagem. O fluxo refaz o roteamento do wrapper e usa os mesmos GDS do decoder e da matriz/periféricos. A contagem MOS do candidato vem do novo LVS. O original permanece como referência. O gerador aceita profundidade e instâncias de controle, sem coordenadas para o ECO. O supervisor físico/PEX/piloto desta rodada é 8×8. Expansões exigem mapas e validações próprios.

Se a primeira variante ainda mostrar SCLK prematuro e houver folga suficiente antes da captura, `prepare --sclk-pairs N` em outro diretório insere pares inversores exclusivamente no ramo entre o tap existente e a entrada B de Xmapped12837. A janela observada deve fundamentar N e o novo PEX deve medir as duas bordas. A cadeia pode encurtar a janela útil de captura e exige uma nova verificação. A campanha padrão não cria uma segunda variante automaticamente.

A sequência é roteamento e stream → DRC → LVS de dispositivos → PEX distribuído e C-only → auditoria de capacitância, alimentação e LVS DC → TT de 90 ns na bancada adaptada do Danilo. O piloto conserva os quatro checkpoints. O gate mostra, por bit, a ordem WL/SCLK, o diferencial correto de pelo menos 5 mV na ativação local e a antecedência em que D fica válido até a captura, usando 0,36/1,44 V. Também verifica escrita, retenção na leitura e readback de 0xA4. É uma demonstração de margem em TT para a operação exercitada.

## Terminal

```bash
cd ~/Open-source-sram-memory-compiler-leonardo
C=tools/strongarm_dimensional/eco/campaign.py
P=build/phase3/sram8x8_clock_eco_pclk
if python3 -B "$C" check "$P"; then
    nohup python3 -uB "$C" run "$P" >> "$P/campaign.log" 2>&1 &
fi
watch -n 10 "python3 -B '$C' status '$P'; tail -n 10 '$P/campaign.log'"
```

O TT tem limite de 20 minutos. Os limites de geração física e PEX seguem os runners de origem. A campanha é serial, preserva as saídas parciais e requer diretório novo para outra tentativa. O ZIP automático em Downloads inclui GDS/LEF, PEX, ondas disponíveis, scripts, recibos e manifesto SHA-256. O executável continua referenciado pelo hash da bancada validada.

## Variante TT com atraso seletivo de SCLK

O segundo ECO usa 24 pares de inv_1 no ramo exclusivo de SCLK e mantém o and3_4 de PCLK. A saída de SCLK usa and3_4 com READ_Q, fase direta e fase atrasada. A subida depende da cadeia e a fase direta encerra a avaliação. PRECH conserva sua ligação original com o tap direto. A carga adicional nesse tap é uma incerteza da estimativa e será reavaliada pelo PEX e pelas ondas.

A estimativa usa os arcos Liberty TT 1,80 V/25 °C, 160,12 fF incidentes na rede SCLK e distribuição de 1,00/1,31/1,77 fF incidentes em interconexões análogas do ECO de referência, acrescida da carga de entrada da célula. Propaga slew e interpola as duas bordas. O intervalo estimado de subida é 56,39–56,65 ns, com 3,41–3,68 ns até a captura de referência. O atraso simétrico estima a queda em 66,08–66,34 ns, depois de PRECH reativar perto de 64,44 ns. A fase direta estima a queda em 64,26 ns. O intervalo de carga é uma sensibilidade de primeira ordem, pois as cargas efetivas, a malha distribuída, a colocação e o TT da bancada a 27 °C ainda serão verificados. O JSON de dimensionamento contém os valores e hashes usados.

O relatório TT exporta subidas e descidas por bit, antecedência de D válido, condição de readback e folga entre desligar SCLK e a primeira reativação de PRECH nos gates extraídos da coluna. A janela 56–57 ns é registrada como meta. Os gates funcionais usam a sequência WL/SCLK, o diferencial local, a validade antes da captura, a ordem SCLK/PRECH a 50% e os dados corretos.

Use `P=build/phase3/sram8x8_clock_eco_sclk24` com os comandos acima. Em uma interrupção entre etapas, `continue` confere o recibo de cada etapa concluída. Saída parcial sem recibo e TT iniciado exigem diagnóstico, com os arquivos preservados. O preflight reserva 1.024 MiB de disco para o sistema, 384 MiB para TT, mais 96 MiB para físico/PEX e 96 MiB para o ZIP. A estimativa foi confrontada com os cerca de 67 MiB físicos/PEX e 28 MiB de ZIP do candidato anterior.
