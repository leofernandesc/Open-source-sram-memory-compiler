# SRAM 8×8 StrongARM — integração física P2

Candidato try3. Referência P1 Leonardo, com 64 células 6T, oito WL drivers, oito StrongARM uniformes, 16 buffers, oito write drivers e oito precharges da candidate_480_v7. A análise causal esquemática TT/SS/FF e o FAIL_PILOT bruto de SS permanecem registrados. P2 cobre geometria e conectividade.

| Evidência | Resultado |
|---|---|
| Matriz e periferia | 292 × 279,75 µm com bloco DRC 0 |
| Decoder 3:8 pullup2 | 166,50 × 434,28 µm |
| Macro | **579 × 519 µm, 300.501 µm²** |
| OpenROAD | VDD/VSS conectados, zero violações detalhadas, fill e taps |
| GDS reimportado | Magic DRC 0, Netgen LVS único, 2.239 MOS e 17 pinos |
| LEF | Metais conferidos contra o GDS e leitura no OpenROAD aprovada |

Área 2,32× a da compacta 4×8 e 29,75% menor que o piloto do Danilo de 725 × 590 µm, com arquitetura distinta. O decoder domina a altura. A matriz retém pitch de 17,25 × 14 µm e a periferia retém pitch de 30 µm. Linhas adicionais usam cruzamentos M5 e risers M4 individuais. O PDN usa troncos M4 e barras M5. O gerador deriva a expansão da profundidade e preserva as folhas e a 4×8. Somente 8×8 passou neste fluxo. 16×8 e 32×8 exigem decoder físico correspondente, revisão dos canais WL e nova verificação de alimentação e margens do decoder 5:32 em SS.

O desbalanceamento geométrico do fanout M3 entre periferia e matriz é de até 0,40 µm por par BL/BLB. A métrica exclui a ramificação até o sense, vias e parasitas. Comprimentos somados no DEF da macro em µm: READ_SELECT 215,26; READ_Q 294,26; PCLK 524,37; SCLK externo ao bloco 91,28; ramos do clock interno n75/n76 186,94/128,56. São comprimentos totais de segmentos, sem inferência de skew. SCLK conserva o tronco interno da compacta.

## Particularidade do LVS

Magic omitiu VSS da lista formal do SPICE, apesar de seus dispositivos usarem VSS. GDS e DEF têm a porta pública em M5. A extração de conectividade registra 22 ocorrências físicas com o mesmo índice, um nó de substrato equivalente e 1.915 terminais MOS em VSS. Só o cabeçalho foi normalizado antes do LVS final. Relatórios bruto e final, GDS e prova da equivalência estão no ZIP.

## Reprodução

O ZIP contém as folhas e a receita Tcl da compacta, o esquema P1 e o GDS isolado do decoder, recuperado de build/phase6_public_capture_eco_20261203/8x8/physical/stream/decoder_8.gds no commit Danilo 83d19301d5aa05a3c44139ec7310c03dfa75968b. O SHA-256 fbe455ec64f284e33b22fc1c425edbd4c4ddbaf5f71df21c7d56b6578c404a6e bate com o recibo daquele stream. O binding, os blocos LEF, o roteamento, a PDN e o stream reutilizam técnicas de phase6_public_{place,route,stream}.py daquele commit, adaptadas à referência Leonardo.

Na raiz do checkout, após restaurar o ZIP e verificar SHA256SUMS:

    P=build/phase3/sram8x8_p2
    tools/strongarm_dimensional/physical/run.sh 8 "$P/replay" \
      "$P/input/decoder_8.gds" \
      build/phase3/sram8x8_pilot/structure_dec_alias/macro.spice

No início havia ~2,7 GiB de RAM disponível, ~2,5 GiB de swap livre e ~3,1 GiB de disco. Execução serial, um núcleo, 2.200 MiB de RAM e limite combinado de 2.500 MiB no contêiner. O replay exige 2 GiB de RAM disponível e 1 GiB de disco livre ao iniciar. A extração realizada foi a de dispositivos e conectividade para LVS. Nenhum PEX ou SPICE.
