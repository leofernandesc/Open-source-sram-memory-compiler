# Fechamento funcional a 50 MHz da SRAM 4×8

**PASS no domínio operacional ensaiado.** `candidate_480_v7` congelada,
PEX distribuído `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`,
1,8 V, 27 °C, CLK de 20 ns com duty de 50%, rampas de 50 ps e 10 fF/bit.
O complemento fecha a escrita SS c26 com antecedência conjunta e a
ressalva funcional do handoff FF c8. A base elétrica nominal publicada e
os vereditos dos ensaios anteriores mantêm seu escopo e proveniência.

## Escrita SS e regra operacional

No ensaio conjunto, o histórico c0–25 foi preservado e o endereço 2 passou
de **FF para 00**. O observador bruto e o replay coincidiram. Foram **32/32**
testemunhas do estado anterior, **8/8** capturas, DIN antes de WE20 e
retenções, com readback **0x00**. O transiente terminou em 566,5 ns em
2.524,45 s. A menor margem interna D50→CLK50 foi **2,042 ns** e a menor
margem DIN válido→WE20 foi **2,412 ns**. O menor tempo válido de DATA no
pad antes de CLK↑50 foi **3,497 ns**.

- Apresentar `CSb=0` e `WEb=0` com **5 ns de antecedência programada** à
  subida de CLK. Manter ADDR selecionado e `OEb=1`. No caso ensaiado, os
  controles começaram em 525 ns e atravessaram 50% em 525,025 ns. CLK↑50
  ocorreu em 530,025 ns.
- Apresentar DATA na banda válida por **pelo menos 3 ns antes e 1 ns
  depois de CLK↑50**. No deck, o payload começou a mudar em 525,1 ns
  com o host isolado. A chave forte foi habilitada em 526,5 ns e desligada
  em 544 ns. O host e a sonda fraca estavam soltos na leitura c27.
- Antes de habilitar o host, garantir que o DUT já liberou o barramento.
  Na escrita SS, a janela antecipada ficou na fase baixa após c25 idle.
  As quatro WLs e o strobe de escrita permaneceram baixos e as quatro
  palavras mantiveram o estado anterior. Na passagem de leitura para
  escrita, retirar o modo de leitura com o host desacoplado, testemunhar
  liberação e isolamento e só então dirigir DATA. O handoff FF c8 foi
  verificado separadamente com sua sequência de sonda e chave forte.

Os tempos são uma **condição operacional testemunhada**, sem determinação
de mínimos de setup/hold. A antecedência do controle preserva margem
no caminho seletor do MUX de escrita → D do latch. No caso DATA-only,
o pad ficou válido por cerca de 2,997 ns, mas os bits 4–7 retiveram 1
e o readback foi 0xF0. O mesmo 0xF0 ocorreu no c26 original. O reteste
com +2 ns conjuntos antecipou o seletor interno de 529,549 para
527,554 ns e preservou a fase anterior. A validade em CLK↑+1 ns no
observador legado continua diagnóstica. O critério causal usa a
captura, DIN antes de WE20, ausência de contenção, retenção e readback.

## Ownership FF c8

O **PASS_DERIVED** vale para o handoff medido. As quatro malhas e a onda
FF integrada original passam no critério que usa liberação, isolamento,
habilitação real, duração e carga de eventual oposição, recuperação na
banda lógica e readback. Os quatro controles históricos TT/SS c8/c10
também passam, e os testes sintéticos rejeitam contenção sustentada
mesmo quando DATA recupera. As reversões instantâneas com o gate
desabilitado mantêm seu registro como resposta terminal. A onda FF
integrada original conserva o resultado histórico **INCONCLUSIVO 17/18**.
A energia VDD·Q é uma estimativa para triagem e não representa a
dissipação medida de um curto no silício.

## Verificação e transferência

`build/liberty4x8_operational_close/operating_point.json` reúne escopo,
guardas e recibos. `ff_witnesses/ownership_ff.json` mantém a avaliação
derivada completa. O ZIP de auditoria inclui as amostras nativas recortadas
com precisão preservada, dados de sonda e readback, recibos e o código
para reproduzir as nove avaliações FF e de referência sem as ondas
completas. Os ZIPs brutos continuam sendo fonte de reanálise integral.
Para SS joint, foram verificados 115 membros, 23 arquivos do recibo,
55 referências e 10 entradas do plano. A forma original DATA-only
permanece `INVALID_EVIDENCE` no recibo, com `FUNCTIONAL_FAILED` no
resultado derivado do observador corrigido.

```bash
d=build/liberty4x8_operational_close
(cd "$d" && sha256sum -c SHA256SUMS)
python3 -B tools/compact_liberty/close_functional.py --replay-ff "$d/ff_witnesses"
```

Reanálise integral a partir dos lotes brutos e diretórios locais selados:

```bash
python3 -B tools/compact_liberty/close_functional.py --out /tmp/sram4x8-functional-replay
```

`release_assets.json` lista os ZIPs, hashes e sidecars para complementar
a release existente. O inventário de limpeza cobre as duas ondas e os
dois arquivos de corrente duplicados localmente, com hashes. A remoção
depende de confirmar o digest remoto, baixar os lotes e restaurar os
membros em diretório isolado. O candidato, os decks e os recibos permanecem
como insumos. Nenhum novo arco de Liberty ou restrição STA foi emitido.

### Compatibilidade numérica do replay

A comparação dos dois campos de carga integrada usa tolerância absoluta
de 32 ULP na escala de 10 fC (aproximadamente 5,05×10⁻²⁹ C) para acomodar
ordem de acumulação em binary64. O desvio externo observado foi
1,89×10⁻²⁹ C. Guardas, tempos, tensões, critérios elétricos e vereditos
continuam comparados como antes. Os JSONs de evidência permanecem com
os valores selados originalmente.

## Próximas dimensões

Para 8×8, 16×8 e 32×8, observar os controles públicos, o seletor interno
de escrita, D e CLK local, em vez de ajustar somente DATA. Verificar a
janela antecipada na fase anterior e preservar guardas de liberação tanto
em leituras consecutivas quanto na passagem a escrita. Reusar pisos
digitais, verificação causal e evidência por estado e por corner. Confirmar
a antecedência na área de operação de cada profundidade, mantendo a
margem demonstrada antes de considerar ensaios de limite. Setup/hold,
Fmax, qualificação elétrica além deste recorte e Liberty final continuam
a cargo das frentes futuras.
