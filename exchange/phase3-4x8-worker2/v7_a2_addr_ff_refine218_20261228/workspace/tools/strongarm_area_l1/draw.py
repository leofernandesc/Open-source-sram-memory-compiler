"""Draw the baseline and conceptual compacted floorplan at the same scale."""
import html
import json
from pathlib import Path
import sys

data = json.loads(Path(sys.argv[1]).read_text())
svg = ['<svg xmlns="http://www.w3.org/2000/svg" width="1240" height="540" viewBox="0 0 1240 540" role="img">',
       '<title>Floorplan medido e proposta de compactação da macro SRAM macro_r05</title>',
       '<rect width="1240" height="540" fill="#f8fafc"/>']
palette = {'bitcell_6t':'#16856d','strongarm_tt_v0':'#dc6137','precharge':'#73a522',
           'write_driver':'#9560c0','wl_driver':'#00a0b3','row_decoder':'#2a71be',
           'sky130_fd_sc_hd__buf_1':'#f1a223','sky130_fd_sc_hd__tapvpwrvgnd_1':'#926b2e',
           'Registradores':'#b32c69','Mux/tri-state':'#e04c9e','Cadeia de fase':'#4338a6',
           'Controle / clocks':'#5a6b85'}
O = 0


def txt(x,y,value,size=14,color='#142941'):
    svg.append(f'<text x="{x}" y="{y}" font-family="sans-serif" font-size="{size}" fill="{color}">{html.escape(value)}</text>')


def box(coords, fill, stroke='none', dash='', opacity=1):
    x,y,x2,y2=coords
    svg.append(f'<rect x="{O+x:.3f}" y="{430-y2:.3f}" width="{x2-x:.3f}" height="{y2-y:.3f}" '
               f'fill="{fill}" stroke="{stroke}" stroke-dasharray="{dash}" opacity="{opacity}"/>')


def label(x,y,value,size=12,color='#142941'):
    txt(O+x,430-y,value,size,color)


for O in (42,650):
    box([0,0,540,380],'white','#61758a','4 4' if O==650 else '')
    for x in range(0,541,60):
        label(x-3,-17,str(x),10)
    for y in range(0,381,60):
        label(-29,y-4,str(y),10)
    label(507,-17,'µm',10)

O = 42
txt(O,32,'macro_r05 · 540 × 380 µm',21)
for x,y,signal,power in data['tiles']:
    box([x,y,x+20,y+20],'#354a71',opacity=min(.70,signal*1.8))
    if power:
        box([x,y,x+20,y+20],'#54a4df',opacity=min(.36,power*1.3))
for key,r in (data['analog'] | data['digital']).items():
    if key in palette:
        for coords in r['instances_um']:
            box(coords,palette[key], '#fff' if key=='bitcell_6t' else 'none')
box([0,270,540,380],'none','#c26924','6 4')
box([480,0,540,270],'none','#c26924','6 4')
label(18,345,'Faixa superior sem blocos ativos')
label(18,325,'Fill, taps e redes de metal permanecem')
label(493,229,'Leste',11)
label(120,217,'Área de roteamento sobre a matriz')
label(143,164,'Matriz 4×8',12,'white')
label(211,119,'Fanout de bitlines · 17,25 → 30 µm')
label(275,41,'5',14)

O = 650
txt(O,32,'Meta de estudo · 480 × 270 µm',21)
box([0,0,480,270],'#eff5fc','#183650')
box([12,211,468,254],'#dcebfa','#6992c0','4 4')
label(18,237,'Reserva superior · fechamento da malha e corredores de sinal')
for key in ['bitcell_6t','wl_driver','row_decoder']:
    for coords in data['analog'][key]['instances_um']:
        box(coords,palette[key], '#fff' if key=='bitcell_6t' else 'none')
label(144,163,'Matriz 4×8',12,'white')
box([113.2,115,132,205],'#dcebfa','#6992c0','4 4')
label(115,207,'WL')
for bit in range(8):
    x = 135+30*bit
    box([x,73.75,x+28.77,91.945],palette['strongarm_tt_v0'])
    for dx in (5.96,24.46):
        box([x+dx,92.12,x+dx+2.6,95.32],palette['sky130_fd_sc_hd__buf_1'])
    box([x-2.25,102.25,x+13,111.71],palette['precharge'])
    box([x-2.25,6.29,x+22.5,33.71],palette['write_driver'])
    label(x+10,79,str(bit),11,'white')
for region,name in [
    ([225,38,448,69],'Captura, mux e DATA'),
    ([384,78,462,113],'Cadeia de fase'),
    ([373,7,458,34],'Controle/clock'),
]:
    box(region,'#d9d8f4','#6152a3','4 3')
    label(region[0]+5,region[1]+9,name,11)
label(140,124,'Fanout BL/BLB')
label(380,123,'SCLK nativo e PDN')
label(150,1,'Acesso público pela borda inferior',10)
label(14,285,'Contorno original tracejado',12)

txt(42,479,'Base: caixas do Magic + instâncias GDS. Mapa azul: ocupação em met2–4 e met5; não inclui fill/taps na vista de blocos.',13)
for idx,(k,label_text) in enumerate([('bitcell_6t','Matriz'),('row_decoder','Decoder'),('wl_driver','WL'),
    ('precharge','Pré-carga'),('strongarm_tt_v0','StrongARM'),('sky130_fd_sc_hd__buf_1','Buffers/taps'),
    ('write_driver','Escrita'),('Cadeia de fase','Fase'),('Registradores','FFs'),('Mux/tri-state','Mux/DATA')]):
    x=42+116*idx
    svg.append(f'<rect x="{x}" y="507" width="11" height="11" fill="{palette[k]}"/>')
    txt(x+15,517,label_text,11)
svg.append('</svg>')
print('\n'.join(svg))
