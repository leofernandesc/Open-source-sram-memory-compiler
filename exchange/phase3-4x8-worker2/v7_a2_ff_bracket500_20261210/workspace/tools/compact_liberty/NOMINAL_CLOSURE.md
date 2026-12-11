# Fechamento elétrico da 4×8 e complemento nominal SS

## Potência estática e capacitância efetiva

A auditoria reproduziu a v4 e o reaproveitamento TT v3. Foram verificados 75 membros do manifesto v4, 51 arquivos dos recibos, 12 readbacks e 84 bordas de capacitância. A v4 original permanece `PARTIAL`. A evidência derivada tem 87 medidas válidas em `build/liberty4x8_v4_electrical_close`, com origem por linha, SHA-256 da onda e manifesto próprio.

A janela comum de **255–265 ns** mantém duas metades de 5 ns, os limites de 2% ou 1 nW entre metades e 5% ou 2 nW de excursão, as guardas de rails e isolamento. A rampa do host começa em 266 ns, deixando **1 ns de margem**. As janelas 252–262, 254–264 e 256–266 ns passam nos três corners com margens de 4, 2 e 0 ns. A janela de 255–265 ns dá acomodação adicional sem encostar no breakpoint do host. A janela original 250–260 ns falha em SS, com diferença de 2,0313%.

| Corner | Estática derivada | Diferença entre metades |
|---|---:|---:|
| TT | 80,3265 nW | 1,5619% |
| SS | 74,6075 nW | 1,9462% |
| FF | 348,2374 nW | 0,3427% |

As 84 capacitâncias e os 12 readbacks permanecem idênticos aos aprovados sob as condições originais de cada bancada. Nenhum transiente adicional para esta frente.

## Lacunas nominais e evidência disponível

- Entre as oito combinações endereço/polaridade SS, faltam **endereço 2, FF→00** e **endereço 3, 00→FF**. Há 34 linhas de acesso, clock-to-DATA e slew pendentes. Os acessos nos endereços 0 e 1 no segundo padrão foram aprovados. A energia desses dois endereços ainda depende do estado integral correto, incluindo as palavras 2 e 3.
- SS já tem **48/48 tDIS**. Os **24 tEN** do primeiro padrão na linha 3, com DATA baixo, foram observados no follow-up de janela estendida com 1 kΩ, entre 2,920 e 2,991 ns. Os outros 24 tEN são do ensaio nominal. Preserve a condição de observação nas 24 linhas complementares e os nulos do CSV nominal original. A campanha mantém a matriz existente de dois estados × três controles × oito bits por corner.
- FF nominal tem tEN/tDIS aprovados na fixture de sonda. O ownership da regressão integrada segue **INCONCLUSIVO em c8**. O recorte FF b6 confirma liberação, isolamento anterior e sufixo estável, com carga residual acima do piso na tomada. A corrente terminal mede condução e deslocamento em conjunto. Um novo tEN/tDIS ou a repetição idêntica do transiente não resolve essa ressalva. A interpretação para publicação continua limitada à sonda.
- Nas escritas SS, c26 histórico reproduziu 0xF0. Os D internos dos bits 4–7 cruzaram 47,36–54,75 ps antes dos clocks locais e falharam no requisito DIN antes de WE20. Os c4, c20 e c23 nominais passaram nos oito bits, com menores antecipações observadas de DIN válido em relação a WE20 de 2,414, 3,790 e 1,996 ns. As testemunhas de DIN→WE20 e D50→CLK50 medem pontos distintos. Os ensaios com antecipação de +1/+2 ns ficam restritos a seus próprios pontos. A fronteira de setup/hold pública permanece aberta.

## Um complemento SS, com bordas públicas nominais

O deck de **546,5 ns** mantém 1,8 V, 27 °C, clock de 20 ns, duty de 50%, slew de 50 ps, 10 fF/bit e os deslocamentos originais de CSb/OEb/WEb, ADDR e host. Após o prefixo de inicialização e suas quatro testemunhas de readback, o histórico garante que a última escrita preparatória solicitou o mesmo DIN das escritas críticas. A escrita de 00 ocorre primeiro no endereço 0 e depois no 2. A de FF ocorre primeiro no 1 e depois no 3. A janela pública de cada escrita continua nominal. O histórico anterior dos dois casos é diferente do c26/c29 original e tem rótulo próprio no CSV.

O observador exige prazo DIN/WE20, endereço, WL, modo, ausência de sobreposição, retenção Q/QB e readback. O último padrão alterna FF→00 e 00→FF nos reads, com priming e energia pareada sob o mesmo endereço, clock e estado real da matriz. O alvo é **63 linhas**, sendo 34 de timing/slew, 24 de energia e potência média de leitura/escrita e 5 de idle. As 24 linhas de tEN estendido já têm evidência, e nenhum caso FF exige nova execução para o escopo nominal. Se a bancada compacta passar, ela fecha cobertura sob a condição registrada. A ausência de uma escrita nominal c26 de FF→00 com transição de DIN tardia permanece explícita.

**Um transiente**, 340 ns a menos que a bancada nominal inteira. Estimativa de **32–45 min** a partir do SS nominal de 58,5 min, com limite de 75 min, uma CPU e 3 GiB de limite de memória. Mantém a trava global contra outra campanha ativa, verifica os 319 modelos, anexa ao contêiner identificado no lançamento e reaproveita recibos selados. O ZIP automático carrega o deck, os observadores arquivados, os logs e as medidas. Para uma interrupção sem falha terminal, `nominal_ss.py retry` conserva a tentativa anterior e rearma o complemento. Falhas com onda completa podem ser inspecionadas offline.

## Terminal

```bash
cd ~/sram4x8-liberty-leonardo
p=build/liberty4x8_nominal_ss_complement
if python3 -B tools/compact_liberty/nominal_ss.py check --root "$p"; then
    nohup python3 -uB tools/compact_liberty/nominal_ss.py run --root "$p" >> "$p/campaign.log" 2>&1 </dev/null &
fi
watch -n 10 'python3 -B tools/compact_liberty/nominal_ss.py status; tail -n 8 build/liberty4x8_nominal_ss_complement/campaign.log'
```

```bash
python3 -B tools/compact_liberty/nominal_ss.py prepare --dry-run
python3 -B -m unittest discover -s tools/compact_liberty -v
```
