# Continuidade da 4×8 em outra janela

> Registro histórico da transição para a v2. A situação atual está no
> [handoff principal](HANDOFF.md) e no
> [fechamento nominal](docs/transferencia_sram_4x8/FECHAMENTO_NOMINAL.md).


Abra `/home/leofernandesc/sram4x8-liberty-leonardo`, branch `feature/phase3-infra-leonardo`, base `9405797c`. O checkout `/home/leofernandesc/Open-source-sram-memory-compiler-leonardo` pertence à 8×8. Preserve o checkout de Danilo. A 4×8 continua congelada na candidate_480_v7, PEX `ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9`. Não altere layout, não faça push e não rode outras campanhas sem autorização.

- Leia `tools/compact_liberty/DIAGNOSTICS.md`, `docs/transferencia_sram_4x8/NOMINAL_RESULTADOS.md` e `CONTINUIDADE.md` na mesma pasta de documentação.
- Diagnósticos TT → SS → FF estão em `build/liberty4x8_diagnostics_v2`. São três transientes de 376,5 ns, um por corner. Platôs PWL corrigidos, 319 modelos verificados, nove testes e mock de Docker aprovados. O TT foi visto ativo na verificação desta transferência. Consulte o estado ao abrir a janela, evitando lançamento duplicado.
- Acompanhe com `python3 -B tools/compact_liberty/diagnostics.py status` e `tail -n 10 build/liberty4x8_diagnostics_v2/campaign.log`. O supervisor sela os recibos e gera ZIP em Downloads. Em caso de interrupção sem onda completa, preserve tentativa anterior. O `retry --corner CORNER` é explícito e só se aplica a tentativa interrompida/incompleta.
- Próxima ação: auditar estática e capacitância por pino e borda em `measurements.csv` e `{TT,SS,FF}/analysis.json`, conferir rails, readbacks, carga 3/4 ns, hashes e nulos. Mantenha a distinção entre capacitância geométrica e carga efetiva de estado desabilitado. Se houver falha, diagnostique offline antes de cogitar reexecução.
- A consolidação arquivada contém 928 observações válidas; SS nominal é parcial e ganhos com +1/+2 ns são pontos operacionais distintos. Preserve o ownership integrado FF INCONCLUSIVO. Setup/hold amplo e repetição de ownership estão fora desta etapa.
- Liberty preliminar e logs OpenSTA já gerados em `build/liberty4x8_release` e no ZIP `~/Downloads/phase3_candidate_480_v7_liberty_preliminar.zip`. A rodada atual suspendeu nova geração ou validação Liberty até revisão das tabelas elétricas. O ZIP de preparação corrigida é `~/Downloads/liberty4x8_diagnostics_v2_1796457249105350077.zip`.
