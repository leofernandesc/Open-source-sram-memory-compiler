# Diagnóstico de partida TT — try3

O TT funcional parou por timeout em 1,036 ns de 170 ns. O log registra matriz singular em xdut.pnode10232, falha no dynamic/true gmin stepping e no source stepping. A checagem offline confirma um único componente resistivo sem terminal MOS ou porta. É o próprio pnode10232, com 22 capacitores incidentes, 18 não nulos e 46,68029 fF.

São três tentativas sequenciais TT até 3 ns, até 480 s cada. Original, 1 GΩ para o pino VSS do DUT e 10 GΩ para o mesmo pino. O binding original permanece intacto; cada variante adiciona só uma carta R. As fontes e opções são copiadas do TT original. A duração e a seleção de sondas mudam. A matriz das variantes é apenas diagnóstica. As constantes RC nominais pela capacitância incidente são 46,68 µs e 466,80 µs; diferenças de condições iniciais ou de convergência ainda precisam ser medidas.

Na raiz do checkout Leonardo:

    D=tools/strongarm_dimensional/post_layout/startup_diagnostic.py
    P=build/phase3/sram8x8_try3_startup_tt
    nohup python3 -uB "$D" run >> "$P/campaign.log" 2>&1 &

Em outro terminal:

    watch -n 10 'python3 -B tools/strongarm_dimensional/post_layout/startup_diagnostic.py status; tail -n 5 build/phase3/sram8x8_try3_startup_tt/campaign.log 2>/dev/null'

O recibo registra tempo de parede, último tempo simulado, taxa de avanço e mensagens de convergência. O ZIP automático preserva os logs mesmo se uma tentativa atingir o tempo limite. A onda só é exportada pelo ngspice quando tran retorna. Para pares com ondas completas o resumo calcula diferenças máximas na janela comum após interpolar no conjunto de amostras de ambas as ondas e registra o pico da corrente da referência. Se a original não terminar, o confronto elétrico entre as variantes é possível, e o confronto com a original fica limitado ao log. Nenhum resultado autoriza substituir o PEX aprovado.

Saída automática em Downloads/sram8x8_try3_startup_tt.zip com sidecar SHA-256. As tentativas com recibo válido são reaproveitadas. Uma tentativa interrompida sem recibo exige inspeção e fica preservada. Não há retry automático.
