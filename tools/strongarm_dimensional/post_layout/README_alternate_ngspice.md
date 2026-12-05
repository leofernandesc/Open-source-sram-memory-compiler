# TT try3 com o ngspice do recibo do Danilo

O executável a038cdf47d266a6251942cbb8036cfb35029d87513fec5cd21ae0987d1689d86 foi recuperado da camada 7c2802ba da imagem isaiassh/unic-cass-tools:1.1.0. Seu SHA-256 coincide com o recibo TT_control_probe_r7 de 83d19301. O recibo comprova transiente de 90 ns em 652,535 s na outra macro. Isso não transfere desempenho ou qualificação para try3.

| Dado | Execução Leonardo | Executável recuperado |
|---|---|---|
| Série ngspice | 44.2 | 44.2 |
| SHA-256 abreviado | af05592b | a038cdf4 |
| Build ID ELF | ef83b98bad199aaf7edafa06966297c6c3acd994 | 772255463bcb6ada1ce34bb3291c971e2a993ade |
| GCC | Ubuntu GCC 11.4.0, pacote 22.04.2 | Ubuntu GCC 11.4.0, pacote 22.04.3 |
| ABI e bibliotecas | x86-64, glibc Ubuntu 22.04 | Mesma lista NEEDED; carregador resolveu todas na imagem local |

Os 319 caminhos/hashes de modelos são idênticos. Os decks têm KLU, Gear, um thread, reltol 1e-4, vabstol 1e-8 e iabstol 1e-12. O build ID e a seção de compilador comprovam builds distintas, mas a lista completa de flags e a imagem efetivamente usada na execução do Danilo não constam no recibo.

O ensaio usa o deck e o binding do piloto TT 1 GΩ, idênticos byte a byte, incluindo fonte, temperatura, cargas, 3 ns e tolerâncias. O contêiner e o PDK continuam os da execução Leonardo. As duas diferenças de lançamento em relação ao último piloto são o executável e a opção -n usada pelo Danilo, que desativa o arquivo pessoal .spiceinit. Ganhos não podem ser atribuídos apenas ao binário por causa dessa diferença. O PEX oficial continua intacto. A tentativa é única, com limite de 480 s, marcadores observados de carregamento, OP e retorno do transiente, e telemetria de CPU, RAM e avanço. Em timeout, o ZIP guarda logs e recibo, com onda quando a exportação tiver concluído.

    cd ~/Open-source-sram-memory-compiler-leonardo
    P=build/phase3/sram8x8_try3_startup_danilo
    D=tools/strongarm_dimensional/post_layout/alternate_ngspice.py
    nohup python3 -uB "$D" run >> "$P/campaign.log" 2>&1 &

Em outro terminal, após entrar no mesmo checkout:

    watch -n 10 'python3 -B tools/strongarm_dimensional/post_layout/alternate_ngspice.py status'

O ZIP automático fica em Downloads/sram8x8_try3_startup_danilo.zip, com o sidecar SHA-256. Em restauração por ZIP, preserve o bit executável de ngspice, ou aplique chmod +x no binário extraído. Nenhum SPICE foi executado na preparação.
