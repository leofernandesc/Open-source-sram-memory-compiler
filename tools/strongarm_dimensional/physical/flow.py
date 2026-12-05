"""Serial OpenROAD / Magic integration of the dimensional StrongARM schematic."""
import argparse
from collections import Counter
from pathlib import Path
import math
import re
import shutil
import sys

import gdstk
import klayout.db as db

tool_root = Path(__file__).resolve().parents
sys.path[:0] = [str(tool_root[1]), str(tool_root[2])]
from generate import FABRIC, blocks, cards, ports, save, sha
from finish_phase2_layout import selected_hd_lef
from run_phase2_place import HD, macro_interface
from run_direct_abutment import RC, SETUP, run
from run_phase2_physical_pilot import normal_mos

TECH = HD / 'techlef/sky130_fd_sc_hd__nom.tlef'
LIB = HD / 'lib/sky130_fd_sc_hd__tt_025C_1v80.lib'
ORFS = Path('/opt/OpenROAD-flow-scripts/flow/platforms/sky130hd')
DECODER_SHA = 'fbe455ec64f284e33b22fc1c425edbd4c4ddbaf5f71df21c7d56b6578c404a6e'
LAYERS = dict(li1=(67, 20), met1=(68, 20), met2=(69, 20), met3=(70, 20),
              met4=(71, 20), met5=(72, 20), mcon=(67, 44), via=(68, 44),
              via2=(69, 44), via3=(70, 44), via4=(71, 44))


def magic(out, stem, tcl, timeout=300):
    (out / f'{stem}.tcl').write_text(tcl)
    log = run(['magic', '-dnull', '-noconsole', '-rcfile', RC],
              out, out / f'{stem}.log', tcl, timeout)
    if re.search(r'(?i)I/O error|\(Error\):|abstract view;', log):
        raise ValueError(f'Erro de importação Magic: {out}/{stem}.log')
    return log


def regions(layout, top):
    return {key: db.Region(top.begin_shapes_rec(layout.layer(*ids))).merged()
            for key, ids in LAYERS.items()}


def draw_lef(top, bbox, unit, metal, pins, out):
    used = {key: db.Region() for key in metal}
    result = ['VERSION 5.8 ;','BUSBITCHARS "[]" ;','DIVIDERCHAR "/" ;',
              f'MACRO {top}', '  CLASS BLOCK ;', '  ORIGIN 0 0 ;',
              f'  SIZE {bbox.width()*unit:.6f} BY {bbox.height()*unit:.6f} ;',
              '  SYMMETRY X Y ;']

    def section(layer, geom):
        if not geom.is_empty():
            result.append(f'      LAYER {layer} ;')
            for poly in geom.decompose_trapezoids_to_region().each():
                b = poly.bbox()
                if poly.is_box():
                    kind, coords = 'RECT', (b.left, b.bottom, b.right, b.top)
                else:
                    kind, coords = 'POLYGON', [v for point in poly.each_point_hull() for v in (point.x, point.y)]
                result.append(f'        {kind} ' + ' '.join(f'{v*unit:.6f}' for v in coords) + ' ;')

    for pin, geoms in pins.items():
        direction = ('INOUT' if pin in ('VDD','VSS') or pin.startswith('DATA[')
                     else 'OUTPUT' if pin.startswith(('DEC','DOUT')) else 'INPUT')
        use = {'CLK':'CLOCK','VDD':'POWER','VSS':'GROUND'}.get(pin, 'SIGNAL')
        result += [f'  PIN {pin}', f'    DIRECTION {direction} ;', f'    USE {use} ;', '    PORT']
        for layer, geo in geoms.items():
            if (geo - metal[layer]).area() or (geo & used[layer]).area():
                raise ValueError(f'Acesso inconsistente {pin}/{layer}')
            section(layer, geo)
            used[layer] += geo
        result += ['    END', f'  END {pin}']
    result.append('  OBS')
    for layer, geom in metal.items():
        section(layer, geom - used[layer])
    out.write_text('\n'.join(result + ['  END', f'END {top}', 'END LIBRARY'])+'\n')


def block(source, pin_names, out):
    lib = gdstk.read_gds(source)
    cell, = lib.top_level()
    name = cell.name
    target = out / f'{name}.gds'
    if name.startswith('decoder_') and name == 'decoder_8' and sha(source) != DECODER_SHA:
        raise ValueError('Identidade GDS do decoder 3:8 pullup2 divergente.')
    origin, _ = cell.bounding_box()
    if tuple(origin) != (0, 0):
        lib.replace(cell.copy(name, translation=tuple(-x for x in origin)))
        lib.write_gds(target)
    else:
        shutil.copyfile(source, target)
    layout = db.Layout()
    layout.read(str(target))
    top = layout.top_cell()
    metal = regions(layout, top)
    labels = {s.text.string: s.text.trans.disp
              for layer in (layout.layer(71, 5), layout.layer(72, 5))
              for s in top.shapes(layer).each() if s.is_text()}
    pins = {}
    for pin in pin_names:
        label = labels[pin]
        window = db.Region(db.Box(label.x-1, label.y-1, label.x+1, label.y+1))
        access = metal['met4'].interacting(window)
        if pin not in ('VDD','VSS'):
            radius = round(2 / layout.dbu)
            access &= db.Region(db.Box(label.x-radius, label.y-radius, label.x+radius, label.y+radius))
        if access.is_empty():
            raise ValueError(f'Nenhum acesso M4 em {name}/{pin}: {label}')
        if pin in ('VDD','VSS') and access.bbox().height()*layout.dbu < 20:
            raise ValueError(f'Tronco curto em {name}/{pin}')
        pins[pin] = {'met4': access}
    draw_lef(name, top.bbox(), layout.dbu, metal, pins, out / f'{name}.lef')
    dims = [top.bbox().width()*layout.dbu, top.bbox().height()*layout.dbu]
    meta = {'master': name, 'size_um': dims, 'pins': pin_names,
            'source_gds_sha256': sha(source), 'gds_sha256': sha(target),
            'lef_sha256': sha(out / f'{name}.lef')}
    (out / f'{name}.lib').write_text(macro_interface(meta).replace('cell (leaf_fabric)',f'cell ({name})')
                                     .replace('phase2_uncharacterized_interface',name+'_interface'))
    save(out / f'{name}.json', meta)
    return meta


def bus(net):
    return re.sub(r'^(ADDR|DATA)(\d+)$',r'\1[\2]',net)


def binding(core, depth, block_infos):
    top = f'sram_{depth}x8_wrapper'
    public = ports(core[top])
    wires, statements, hd = set(), [], set()

    def instance(master, name, pins, nodes):
        conns = []
        for pin, net in zip(pins, nodes, strict=True):
            if pin in ('VPWR','VPB','VGND','VNB','VDD','VSS'):
                if net != ('VDD' if pin in ('VPWR','VPB','VDD') else 'VSS'):
                    raise ValueError(f'Rail divergente em {name}.{pin}')
                continue
            if net not in public:
                wires.add(net)
            conns.append(f'.{pin}({bus(net)})')
        statements.append(f'  {master} {name} (' + ', '.join(conns) + ');')

    for card in cards(core[top]).values():
        name, *nets, master = card
        if master == FABRIC:
            connected = dict(zip(ports(core[master]), nets, strict=True))
            for b in block_infos:
                ps = b['pins']
                instance(b['master'], b['master']+'_inst', ps, [connected[p] for p in ps])
        else:
            instance(master, name, ports(core[master]), nets)
            hd.add(master)
    header = [f'module {top}(CLK, CSb, OEb, WEb, ADDR, DATA, VDD, VSS);',
              '  input CLK, CSb, OEb, WEb;', f'  input [{depth.bit_length()-2}:0] ADDR;',
              '  inout [7:0] DATA;', '  inout VDD, VSS;', '  wire '+', '.join(sorted(wires))+';']
    return '\n'.join(header + statements + ['endmodule'])+'\n', hd


def route(cfg, out):
    dec, fab = cfg['blocks']
    design, hd = binding(blocks(Path(cfg['schematic']).read_text()), cfg['depth'], cfg['blocks'])
    (out / 'binding.v').write_text(design)
    hd.update({'sky130_fd_sc_hd__tapvpwrvgnd_1', *(f'sky130_fd_sc_hd__fill_{x}' for x in (1,2,4,8))})
    (out / 'used.lef').write_text(selected_hd_lef(hd))
    margin, gap = 42, 36
    fx = math.ceil(margin + dec['size_um'][0] + gap)
    dy = margin
    fy = max(margin, math.ceil((dec['size_um'][1]-fab['size_um'][1])/2+margin))
    width = math.ceil(fx + fab['size_um'][0] + margin)
    height = math.ceil(max(dy+dec['size_um'][1],fy+fab['size_um'][1])+margin)
    root = Path(cfg['blocks_path'])
    flow = ['set_thread_count 1', f'read_lef {TECH}', f'read_lef {out}/used.lef',f'read_liberty {LIB}']
    for b in cfg['blocks']:
        master = b['master']
        flow += [f'read_lef {root}/{master}.lef', f'read_liberty {root}/{master}.lib']
    flow += [f'read_verilog {out}/binding.v', f'link_design {cfg["top"]}',
             f'initialize_floorplan -die_area {{0 0 {width} {height}}} -core_area {{10 10 {width-10} {height-10}}} -site unithd',
             f'source {ORFS}/make_tracks.tcl']
    for b,x,y in ((dec,margin,dy),(fab,fx,fy)):
        flow.append(f'place_inst -name {b["master"]}_inst -origin {{{x} {y}}} -orient R0 -status FIRM')
    flow += ['tapcell -distance 14 -tapcell_master sky130_fd_sc_hd__tapvpwrvgnd_1',
             'add_global_connection -net VDD -pin_pattern {^(VPWR|VPB|VDD)$} -power',
             'add_global_connection -net VSS -pin_pattern {^(VGND|VNB|VSS)$} -ground',
             'global_connect','create_clock -name CLK -period 20 [get_ports CLK]',
             'set_wire_rc -signal -layer met2','set_wire_rc -clock -layer met2',
             'place_pins -hor_layers met3 -ver_layers met2','global_placement -density 0.20',
             'detailed_placement','check_placement -verbose','write_def placed.def',
             f'source {ORFS}/pdn.tcl','pdngen',
             'foreach net {VDD VSS} {check_power_grid -net $net -error_file pg_$net.rpt}',
             'puts PDN_CONNECTED','set_routing_layers -signal met1-met5 -clock met3-met5',
             'set_global_routing_layer_adjustment met1-met5 0.2','pin_access','global_route',
             'detailed_route -output_drc route_drc.rpt -droute_end_iter 30 -verbose 0',
             'write_def routed.def',
             'if {![design_is_routed] || [detailed_route_num_drvs] != 0} {error "Roteamento incompleto"}',
             'filler_placement {sky130_fd_sc_hd__fill_8 sky130_fd_sc_hd__fill_4 sky130_fd_sc_hd__fill_2 sky130_fd_sc_hd__fill_1}',
             'global_connect','check_placement -verbose','write_def final.def','puts ROUTE_COMPLETE','exit']
    script = out/'route.tcl'
    script.write_text('\n'.join(flow)+'\n')
    log = run(['openroad','-exit',script], out, out/'openroad.log',timeout=1200)
    if 'ROUTE_COMPLETE' not in log:
        raise ValueError('Roteamento não concluído.')
    return [width,height]


def reference(core, top):
    devices = []

    def expand(master, nets, prefix):
        block = core[master]
        links = dict(zip(ports(block), nets, strict=True))
        for card in cards(block).values():
            name = f'{prefix}_{card[0]}'
            if card[5].startswith('sky130_fd_pr__'):
                terminals = [links.get(x,prefix+'_'+x) for x in card[1:5]]
                devices.append(' '.join([name,*terminals,*card[5:]]))
            else:
                child = card[-1]
                expand(child,[links.get(n,prefix+'_'+n) for n in card[1:-1]],name)
    pins = ports(core[top])
    expand(top,pins,'Xtop')
    return normal_mos('\n'.join(['.subckt '+top+' '+' '.join(pins),*devices,'.ends '+top]),top)


def stream(cfg, routed, out):
    top = cfg['top']
    components = re.search(r'(?ms)^COMPONENTS .*?^END COMPONENTS',(routed/'final.def').read_text())[0]
    masters = Counter(re.findall(r'(?m)^\s*-\s+\S+\s+(\S+)',components))
    root = Path(cfg['blocks_path'])
    commands = [f'path search +{HD}/mag', f'lef read {TECH}']
    macro_names = {b['master'] for b in cfg['blocks']}
    for name in sorted(macro_names):
        commands += [f'gds read {root}/{name}.gds', f'load {name}', f'lef read {root}/{name}.lef -annotate']
    commands += [f'load {name}' for name in sorted(masters.keys() - macro_names)]
    gds = out/f'{top}.gds'
    commands += [f'lef read {routed}/used.lef -annotate', f'def read {routed}/final.def',f'load {top}',
                 'select top cell','expand',f'gds write {gds}','quit -noprompt']
    log = magic(out,'import','\n'.join(commands)+'\n',600)
    if re.search(r'encountered [1-9]\d* errors',log,re.I):
        raise ValueError('DEF import falhou.')
    return gds, masters


def verify(cfg, gds, out, stop_on_drc=False):
    top = cfg['top']
    native = out/'layout.spice'
    script = f'''gds read {gds}
load {top}
select top cell
expand
flatten verified_flat
load verified_flat
select top cell
expand
drc euclidean on
drc style drc(full)
drc on
drc check
drc catchup
puts "STREAM_DRC=[llength [drc listall why]]"
puts "STREAM_DETAILS=[drc listall why]"
drc count total
extract all
ext2spice lvs
ext2spice scale off
ext2spice -o {native}
quit -noprompt
'''
    report = magic(out,'verify',script,600)
    total = int(re.findall(r'Total DRC errors found: (\d+)', report)[-1])
    if stop_on_drc and total != 0:
        return dict(drc=total, lvs_unique=False, ports_match=False, lvs_status="SKIPPED_DRC")
    return verify_lvs(cfg, gds, out, total)


def verify_lvs(cfg, gds, out, total):
    top = cfg['top']
    native = out/'layout.spice'
    actual, count = normal_mos(re.sub(r'\\?(ADDR|DATA)\[(\d+)\]',r'\1\2',native.read_text()),top)
    header = next(l for l in actual.splitlines() if l.startswith('.subckt '))
    # Magic 8.3.589 exports the electrically connected substrate as VSS in
    # device cards but can omit it from the formal list. Accept only a
    # physically labeled port with a unique extracted substrate alias.
    if 'VSS' not in header.split()[2:]:
        ext = (out/'verified_flat.ext').read_text()
        labels = {label.text for label in gdstk.read_gds(gds).top_level()[0].labels
                  if label.layer == 72 and label.texttype == 5}
        declared = re.findall(r'(?m)^port "VSS" (\d+) .* m5$', ext)
        alias, = re.findall(r'(?m)^equiv "([^"]+)" "VSS"$',ext)
        connected = re.search(r'(?m)^substrate "' + re.escape(alias) + '" ',ext)
        terminals = sum(card[1:5].count('VSS') for card in
                        (l.split() for l in actual.splitlines() if l.startswith('M')))
        if ('VSS' not in labels or len(set(declared)) != 1 or not connected or not terminals
                or not (out/'routed'/'final.def').exists()):
            raise ValueError('VSS ausente sem comprovação física para normalizar o cabeçalho.')
        def_text = (out/'routed'/'final.def').read_text()
        if not re.search(r'(?m)^\s*- VSS \+ NET VSS \+ SPECIAL \+ DIRECTION INOUT \+ USE GROUND', def_text):
            raise ValueError('VSS não consta como porta pública de alimentação no DEF.')
        actual = actual.replace(header+'\n',header+' VSS\n',1)
        save(out/'vss_export.json',{'change':'append VSS to SPICE formal list only',
             'physical_m5_ports':len(declared), 'extracted_substrate_node':alias, 'device_terminals_vss':terminals,
             'raw_spice_sha256':sha(native), 'ext_sha256':sha(out/'verified_flat.ext'),
             'gds_sha256':sha(gds)})
    core = blocks(Path(cfg['schematic']).read_text())
    ref, expected = reference(core,top)
    (out/'layout_mos.spice').write_text(actual)
    (out/'reference_mos.spice').write_text(ref)
    lvs = out/'lvs.txt'
    run(['netgen','-batch','lvs',f'{out}/layout_mos.spice {top}', f'{out}/reference_mos.spice {top}',SETUP,lvs],
        out,out/'netgen.log',timeout=600)
    comparison = lvs.read_text()
    unique = ('Circuits match uniquely.' in comparison
              and not re.search(r'property errors|do not match|failed to open',comparison,re.I))
    pins = next(l.split()[2:] for l in actual.splitlines() if l.startswith('.subckt '))
    return {'drc':total,'lvs_unique':unique,'mos_actual':count,'mos_expected':expected,
            'ports_match':set(pins)==set(ports(core[top]))}


def public_lef(routed, gds, out):
    # Physical public ports and pads are geometry, the macro is uncharacterized.
    layout = db.Layout()
    layout.read(str(gds))
    top = layout.top_cell()
    metal = regions(layout, top)
    definition = (routed/'final.def').read_text()
    unit = int(re.search(r'UNITS DISTANCE MICRONS (\d+)',definition)[1])
    section = re.search(r'(?ms)^PINS \d+\s*;\n(.*?)^END PINS',definition)[1]
    pins = {}
    for pin, body in re.findall(r'(?ms)^\s*- (\S+)\s+(.*?);',section):
        ox,oy = map(int,re.search(r'\+ (?:FIXED|PLACED)\s*\( (-?\d+) (-?\d+) \) N',body).groups())
        shapes = {}
        for layer, x1,y1,x2,y2 in re.findall(r'\+ LAYER (\S+)\s*\( (-?\d+) (-?\d+) \)\s*\( (-?\d+) (-?\d+) \)',body):
            shapes.setdefault(layer, db.Region()).insert(db.Box(
                *(round((int(v)+offset)/unit/layout.dbu) for v,offset in zip((x1,y1,x2,y2),(ox,oy,ox,oy)))))
        pins[pin] = shapes
    if len(pins) != len(ports(blocks((out/'spec.spice').read_text())[top.name])):
        raise ValueError('Interface pública DEF incompleta.')
    draw_lef(top.name,top.bbox(),layout.dbu,metal,pins,out/f'{top.name}.lef')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('depth',type=int, choices=[8,16,32])
    parser.add_argument('schematic',type=Path)
    parser.add_argument('fabric',type=Path)
    parser.add_argument('decoder',type=Path)
    parser.add_argument('output',type=Path)
    a = parser.parse_args()
    out = a.output.resolve()
    out.mkdir()
    absdir, routed = (out / d for d in ('blocks','routed'))
    absdir.mkdir()
    routed.mkdir()
    depth = a.depth
    top = f'sram_{depth}x8_wrapper'
    core = blocks(a.schematic.read_text())
    decpins = ports(core[f'decoder_{depth}'])
    fabpins = [p for p in ports(core[FABRIC]) if p in ('VDD','VSS') or p not in decpins]
    block_infos = [block(a.decoder.resolve(),decpins,absdir),block(a.fabric.resolve(),fabpins,absdir)]
    cfg = {'depth':depth,'top':top,'schematic':str(a.schematic.resolve()),
           'blocks_path':str(absdir),'blocks':block_infos}
    save(out/'inputs.json',cfg)
    dims = route(cfg,routed)
    shutil.copyfile(a.schematic,out/'spec.spice')
    gds, counts = stream(cfg,routed,out)
    proof = verify(cfg,gds,out)
    save(out/'verification.json',proof)
    public_lef(routed,gds,out)
    script = out/'lef_check.tcl'
    script.write_text(f'read_lef {TECH}\nread_lef {out}/{top}.lef\nputs LEF_READ_OK\nexit\n')
    if 'LEF_READ_OK' not in run(['openroad','-exit',script],out,out/'lef_check.log'):
        raise ValueError('OpenROAD recusou o LEF final.')
    return seal(out, dims, counts, proof)


def seal(out, dims, counts, proof):
    passed = proof['drc']==0 and proof['lvs_unique'] and proof['ports_match'] and proof['mos_expected']==proof['mos_actual']
    save(out/'results.json',{'status':'PASS_PHYSICAL_PILOT' if passed else 'FAIL_PHYSICAL_PILOT',
        'footprint_um':dims,'area_um2':math.prod(dims),'placed_masters':dict(counts),'verification':proof,
        'artifacts':{p.name:sha(p) for p in out.iterdir() if p.is_file() and p.name not in ('results.json','verified_flat.ext')}})
    return int(not passed)



if __name__=='__main__':
    raise SystemExit(main())
