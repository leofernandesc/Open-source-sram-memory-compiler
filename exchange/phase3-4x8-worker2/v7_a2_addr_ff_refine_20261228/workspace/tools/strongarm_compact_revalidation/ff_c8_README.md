# Convergência da tomada do barramento em FF c8

Ensaio localizado para candidate_480_v7, PEX `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`. Cada perfil parte de 0 ns, mantém os estímulos e o binding FF selados e termina em 205,6 ns, depois do readback de 0x55 no ciclo 9 e antes da preparação de c10. Gear, KLU, tolerâncias, passo máximo global de 25 ps, fontes, chaves, carga e temperatura são os da regressão integrada. As operações dos ciclos 0 a 7 inicializam o estado real.

O primeiro perfil repete a malha histórica com a duração abreviada e os vetores de instrumentação. Os outros solicitam amostras locais por uma fonte PWL em um nó sem conexão com o DUT ou a bancada. A janela de 168,520 a 168,620 ns tem pontos de 250 ou 125 fs. Entre 168,527400 e 168,528200 ns, onde o controle cruza 1,0 V, os espaçamentos são 8 fs, 4 fs e 4 fs com fase deslocada em 2 fs. Os nós PWL pedem pontos ao integrador. O analisador verifica o passo nativo obtido em ambas as janelas, sem reamostrar. Um perfil com malha insuficiente não sustenta fechamento. O modelo da chave permanece descontínuo e a conclusão vale para essa bancada.

A instrumentação preserva as correntes terminais DUT, host e sonda. Registra os 16 MOS ligados a cada DATA dos bits 3, 5 e 6, incluindo `id`, correntes de junção e fuga e carga BSIM4 no terminal ligado à saída (`qd` ou `qs`). O script estima o deslocamento médio por intervalo separadamente para a capacitância explícita do PEX e para as cargas expostas pelo modelo. As correntes do modelo ficam em suas convenções nativas. O CSV usa módulos somados para os termos de canal, junção e fuga, sem tratá-los como balanço assinado ou decomposição exata da corrente no pino. Uma diferença de carga no bracket de fechamento representa somente a média daquele intervalo. [Parâmetros BSIM4 do ngspice 44](https://ngspice.sourceforge.io/docs/ngspice-44-manual.pdf#page=703)

O observador original de ownership é chamado sem mudanças e o resultado bruto de c8 é emitido por perfil. O observador integrado confere escrita, retenção de Q/QB até a janela de c9 e readback. As condições necessárias do critério complementar residual ficam visíveis por bit e não substituem um veredito do observador. As tolerâncias de comparação numérica entre as três malhas refinadas são 5% para a carga terminal integrada, 0,1 mV para o overshoot e 2 ps para a duração acima do piso, com concordância na classificação de polaridade. Essas são condições adicionais de convergência, sem alteração dos limiares históricos. Um resultado que persistir só em parte das malhas sugere sensibilidade numérica. A ausência do evento nas três malhas não prova por si só uma origem numérica. O PASS do ensaio exige resolução demonstrada, concordância e PASS histórico de ownership e readback nos três perfis refinados. O veredito arquivado de FF c8 fica intacto.

## Rodar

Na raiz do checkout Leonardo, na branch `feature/phase3-infra-leonardo`:

```bash
run=build/phase3/strongarm_compact_ff_c8_20261203_v2
python3 -B tools/strongarm_compact_revalidation/ff_c8_run.py --check
nohup python3 -B tools/strongarm_compact_revalidation/ff_c8_run.py --run >> "$run/campaign.log" 2>&1 < /dev/null &
tail -F "$run/campaign.log"
```

Em outro terminal na mesma raiz:

```bash
watch -n 10 'find build/phase3/strongarm_compact_ff_c8_20261203_v2 -name progress.jsonl -exec tail -n 1 {} +'
```

O comando `--run` reaproveita recibos e pode voltar a supervisionar o contêiner ativo. Um lançamento interrompido é preservado e a sequência encerra sem repetição automática. Um erro de infraestrutura ou FAIL histórico também encerra. As ondas completas ficam no diretório de execução. No fechamento, o supervisor gera em Downloads o ZIP de resultados com recortes nativos, diagnósticos, scripts, recibos e SHA-256. Para remontar o ZIP de uma campanha encerrada, execute `python3 -B tools/strongarm_compact_revalidation/ff_c8_run.py --zip`.
