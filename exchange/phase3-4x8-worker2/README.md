# SRAM 4×8 — segunda máquina (Fase 3)

A branch `integration/phase3-4x8-worker2` contém 384 casos preparados a partir do PEX v6 selado: escrita ADDR (48), escrita DATA (192) e captura de controle (144). A máquina principal permanece em `integration/phase3-danilo-ss`, com a leitura ADDR, PVT, carga, slew e integração. A segunda máquina precisa do mesmo ambiente Docker e imagem; os modelos PDK não são enviados pelo Git.

## Inicialização na segunda máquina

No checkout original, execute:

```bash
git fetch origin integration/phase3-4x8-worker2
git worktree add -b integration/phase3-4x8-worker2 ../projeto-sram-worker2 origin/integration/phase3-4x8-worker2
cd ../projeto-sram-worker2
python3 tools/phase3_worker2.py check
python3 tools/phase3_worker2.py pilot
```

`check` materializa as entradas em `build/phase3` somente se ausentes, verifica os hashes, cria um container dedicado `sram-xschem-worker2` usando a imagem local selada e verifica o simulador e os 319 modelos por corner. A criação do worktree preserva o checkout original. Caso o worktree já exista, entre nele e execute `git pull --ff-only` antes de retomar (não execute pull durante uma campanha). Use somente uma máquina para executar esta branch. O host deve estar sem outro job Magic/ngspice. O script usa um lock de execução e os runners mantêm seus locks de simulador.

`pilot` executa os seis casos TT de referência (+1000 e -1000 ps, um par por campanha). Cada caso auditado é automaticamente publicado em um commit e push dedicado. Se houver falha operacional ou execução parcial, a fila para e preserva os artefatos; examine a causa antes de retomar. Uma falha elétrica é publicada como tal. Após os pilotos, execute:

```bash
python3 tools/phase3_worker2.py run
```

A fila exige PASS nos três pilotos positivos e ausência de INCONCLUSIVE nos seis pilotos; os resultados negativos continuam sujeitos à avaliação de brackets. O comando retoma sem repetir casos já publicados. Se o push falhar depois do commit, corrija a conectividade e repita o comando. Não apague os dados de execução nem force push.

## Recepção na máquina principal

No worktree local da branch worker2, execute:

```bash
git pull --ff-only origin integration/phase3-4x8-worker2
python3 tools/phase3_worker2.py collect --target /home/danilo_cunha/projetos/ueletronica/projeto-sram
```

O coletor confere entradas, recibos, partes de arquivo, hashes e conteúdo, restaura apenas os artefatos esperados de cada caso e reexecuta a auditoria elétrica no container principal `sram-xschem`. Ele recusa divergências locais. A coleta não executa ngspice. Execute quando houver memória suficiente para as auditorias. A aceitação das medidas permanece provisória e a qualificação elétrica continua `NOT_CHARACTERIZED` até o fechamento formal.

## Armazenamento

Os inputs são deduplicados por SHA-256. Cada resultado inclui recibo e auditoria legíveis e arquivo comprimido com waveform, log, código de saída e tentativa, dividido em partes de até 32 MiB. Assim o fluxo não requer Git LFS. O volume histórico pode crescer substancialmente; acompanhar espaço local e limites do remoto. Se o remoto rejeitar um push, os dados permanecem locais para recuperação. Nenhum merge automático na branch principal é necessário.
