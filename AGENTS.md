# SRAM SKY130A — continuidade da Fase 3

Para toda nova sessão relacionada à SRAM, a prioridade operacional é concluir a Fase 3 da 4×8 usando as duas máquinas físicas. Respeitar a solicitação mais recente do usuário e preservar as outras atividades do workspace.

1. Abra primeiro `docs/phase3_4x8_plano_distribuido.md`. Confirme hostname, branch/HEAD, remoto, processos, locks, recursos e recibos conforme o plano. Não reexecute trabalho já concluído nem duplique EDA.
2. Na branch principal `integration/phase3-danilo-ss`, leia integralmente os cinco documentos da seção 9 e consulte a memória persistente do projeto. Retome a fila M1 e a coleta; se estiver parada, avance o primeiro item elegível após verificar dependências. Atualize o plano canônico e os cinco históricos a cada rodada e antes de encerrar a sessão.
3. Na branch `integration/phase3-4x8-worker2`, leia o runbook `exchange/phase3-4x8-worker2/README.md`, o ledger `progress.md` e `rounds.md` nessa pasta. Consulte o plano canônico na branch principal com `git fetch origin integration/phase3-danilo-ss` e `git show origin/integration/phase3-danilo-ss:docs/phase3_4x8_plano_distribuido.md` quando publicado; o arquivo local é fallback datado. Use os cinco documentos canônicos para critérios. Preserve a propriedade M2 e retome apenas após checar jobs e recibos. Registre cada rodada no ledger/rounds conforme o plano; não altere o checkout durante a fila ativa.
4. Preserve as fases 1/2, demais tamanhos, locks e evidências históricas. Use uma simulação EDA pesada por host, o launcher e o lock existentes. Audite código de saída, identidade, hashes, recibos e critérios elétricos antes de promover resultado.
5. Mantenha P5 PROVISIONAL, P10 INCOMPLETE, NOT_CHARACTERIZED e signoff_achieved=false até atender os critérios e aceite formal descritos no plano. Registre bloqueios e limites reais. Um novo agente deve continuar o trabalho elegível sem reiniciar campanhas nem depender de mensagens anteriores.

6. Na M1, siga a seção 4.1 do plano para o benchmark OpenMP de 8 threads e a retomada M1-01. Acompanhe a tentativa existente até o recibo final, confirme equivalência elétrica e ganho de tempo antes de adotar execução multithread versionada. Se o ganho ou a equivalência não forem comprovados, retome a fila original de uma thread. Preserve hashes, preflights, locks e evidências anteriores; mantenha a campanha selada da M2 independente.

Este arquivo orienta sessões iniciadas no repositório; não inicia sessões ou processos automaticamente.
