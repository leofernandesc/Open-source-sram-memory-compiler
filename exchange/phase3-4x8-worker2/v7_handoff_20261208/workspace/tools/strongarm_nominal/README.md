# Nominal conjunto da candidate_480_v7

Scope: acesso, clock-to-DATA, slew da saída, tEN/tDIS e potência dinâmica/idle com clock.
Três transientes sequenciais, TT → SS → FF. A bancada mantém o binding auditado, 1,8 V,
27 °C, 20 ns, duty 50%, rampas 50 ps e 10 fF/bit. O resultado histórico FF de
ownership permanece INCONCLUSIVO e fica fora do novo gate. Não se usa esta campanha
para setup/hold, Fmax, fuga estática, Monte Carlo ou geração da Liberty.

A sequência escreve, lê palavras alternadas e grava o complemento, cobrindo 4
endereços × 8 bits × 2 direções. O observador histórico exige seleção correta,
captura Sense/D/Q e DATA válido sustentado. Atraso de propagação é medido a 50%,
slew a 20–80%/80–20%, com cruzamentos únicos em ordem. Os pontos antigos que tinham
palavra verificada e transição medida são registrados em `historical_access.json`
como âncoras. Não substituem o grid de cobertura nem duplicam os ensaios.

CSb, OEb e WEb são perturbados um por vez com READ_Q e Q mantidos, em ciclos
separados de energia, nos dois estados de DATA. A sonda de 1 kΩ existente é
aplicada contra DATA, com 50 µA, três amostras nativas e testemunho de pelo menos
50 ps. tDIS mede do controle a 50% à primeira amostra da liberação confirmada.
tEN mede do controle a 50% à primeira amostra da condução confirmada após a
liberação. O resultado vale para a bancada de sonda e condição lógica registradas.

Cada janela de energia abrange 20 ns, da fase baixa à mesma fase no ciclo
seguinte, com clock/precharge e sem sonda fraca ativa. Cada leitura ou escrita
medida usa referência idle com mesmo endereço, clock, carga e estado inicial
da matriz, e a sequência de escritas tem readback. O host é passivo fora de
escritas. Só a potência da fonte VDD da macro é integrada. O valor incremental
subtrai explicitamente o idle pareado do valor bruto. Os JSON guardam a janela,
polaridade, pino, estado e métrica; o CSV principal segue as 14 colunas do
contrato. Slew sai em `metrics_extensions.csv`, pois ainda não existe no
vocabulário comum. Valores sem testemunho válido não recebem número.

## Execução

Use a raiz do checkout Leonardo. Os inputs preparados já estão em
`build/phase3/strongarm_nominal_access_power_20261203`.

```bash
run=build/phase3/strongarm_nominal_access_power_20261203
python3 -B tools/strongarm_nominal/campaign.py --check
nohup python3 -B tools/strongarm_nominal/campaign.py --run >> "$run/campaign.log" 2>&1 < /dev/null &
tail -F "$run/campaign.log"
```

Em outro terminal:

```bash
watch -n 10 'find build/phase3/strongarm_nominal_access_power_20261203 -name progress.jsonl -exec tail -n 1 {} +'
```

`--run` retoma a supervisão de um contêiner ativo, refaz somente a análise que
falhou após onda completa e verifica os recibos concluídos. Em uma interrupção
sem recibo de simulação, registra a ocorrência e encerra sem relançar. Para
autorizar uma tentativa separada, execute `--retry TT` (ou SS/FF conforme o
recibo) e depois `--run`. O diretório anterior fica preservado. `--zip` remonta
o pacote com a campanha em estado CLOSED ou HALTED.

O monitor usa uma CPU, 3 GiB de espaço de endereçamento, limite de 512 MiB por
arquivo, 7.200 s de parede e 1.200 s sem progresso. A campanha exige 3 GiB livres
ao lançar cada corner. O ZIP final exige espaço livre para até a soma dos
membros, mais 128 MiB. Se faltar espaço, as ondas permanecem no diretório e o
ZIP pode ser criado depois. Estimativa por corner 45–80 min, com base em 25–27
min para 370 ns e 16–18 min para 205,6 ns no mesmo PEX. A janela planejada é
886,5 ns. A estimativa serial é de 2h15 a 4h, sem contar fila ou retries.
Com 50–90 mil amostras e a exportação seletiva, estime 150–310 MiB por corner.
Não há arquivo bruto de corrente por transistor. O ZIP final fica em
`~/Downloads/phase3_candidate_480_v7_nominal_acesso_io_potencia.zip`.

Para remontar os inputs em diretório vazio, baixe `02-compacta.zip` e seu
sidecar da Release oficial, confira o SHA-256 e passe ambos ao preparo:
```bash
python3 -B tools/strongarm_nominal/nominal_prepare.py /caminho/02-compacta.zip SHA256_VERIFICADO
```
O preparo lê seletivamente os membros verificados, além da identidade do PEX no
checkout. Não precisa do checkout de Danilo.
