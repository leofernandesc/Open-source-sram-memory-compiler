# Perfil da elaboração TT — try3

O piloto 1 GΩ registrou Circuit: e nenhuma entrada no bloco control durante 493,88 s. Cerca de 20 s após o início, rchar estabilizou em 135.297.325 bytes. CPU continuou próxima de um núcleo e RSS cresceu de ~163 MiB para ~1,84 GiB. Isso situa o custo após a leitura predominante dos arquivos e antes da execução do tran. Ainda não distingue a expansão das instâncias de modelos SKY130A, o processamento de parâmetros do modelo e a montagem/transformação da lista de elementos.

| Binding | R | C | Instâncias MOS | Atribuições numéricas MOS |
|---|---:|---:|---:|---:|
| 4×8 TT concluído | 13.329 | 12.314 | 1.845 | 11.070 |
| 8×8 try3 oficial | 18.615 | 15.354 | 2.239 | 13.434 |

Ambos têm um wrapper plano e as mesmas quatro famílias MOS. A variante de diagnóstico tem só mais uma resistência, de 1 GΩ. Os parâmetros nas cartas MOS são numéricos; as definições internas dos modelos ainda podem exigir expansão ou avaliação por instância. O comparativo está em offline.json com hashes. Não se atribui a causa a uma função sem amostras.

## Execução

O deck encerra após o marcador de carregamento. Não contém tran, op ou outra análise. Usa o binário ngspice da mesma imagem e mantém opções, modelos e binding de 1 GΩ. Limite de 480 s mais encerramento. O perf do host está bloqueado (perf_event_paranoid=4). O GDB do host foi validado anexando a um sleep descartável no mesmo contêiner. Apenas o processo diagnóstico autoriza anexação de depurador de mesmo UID. Não foram instaladas ferramentas nem alteradas configurações globais.

As pilhas, instruções no PC, mapas de memória, offsets do ELF e identificação do binário ficam no ZIP. O executável está sem símbolos internos. Se as pilhas só mostrarem endereços, a atribuição às rotinas precisará dos símbolos da mesma build. A pausa periódica do depurador acrescenta overhead; use o perfil para localizar a rotina, sem comparar diretamente o tempo de parede com uma execução sem amostragem.

    cd ~/Open-source-sram-memory-compiler-leonardo
    P=build/phase3/sram8x8_try3_elaboration_profile_tt
    D=tools/strongarm_dimensional/post_layout/elaboration_profile.py
    nohup python3 -uB "$D" run >> "$P/campaign.log" 2>&1 &

    cd ~/Open-source-sram-memory-compiler-leonardo
    watch -n 10 'python3 -B tools/strongarm_dimensional/post_layout/elaboration_profile.py status'

O ZIP automático é Downloads/sram8x8_try3_elaboration_profile_tt.zip, com manifestos, logs, perfil, telemetria, recibo e SHA-256, inclusive em timeout. O resultado nunca modifica o PEX oficial nem substitui os resultados anteriores.
