"""Map RC probes to physical terminals and compare distributed parasitics."""
import argparse
from collections import defaultdict
import json
import math
from pathlib import Path
import re
import sys

from audit import logical_cards, reference_node_map, PORTS
from generate import save, sha
sys.path.append(str(Path(__file__).resolve().parents[2]/'strongarm_uniform_physical'))
from audit_pex import adjacency, effective_matrix, shortest_tree
from extraction_helpers import capacitances_ff

FABRIC = 'leaf_fabric_inst'
ARCH = {
    'READ_SELECT': ('Xmapped12675.Y', ['Xmapped12725.D']),
    'READ_Q': ('Xmapped12725.Q', ['Xmapped12739.A','Xmapped12837.A','Xmapped12677.S']),
    'WRITE_SELECT': ('Xmapped12685.Y', ['Xmapped12724.D']),
    'WRITE_Q': ('Xmapped12724.Q', ['Xmapped12739.B','Xmapped12838.A']),
    'CAPTURE_CLK01': ('Xmapped12737.X', ['Xmapped12725.CLK','Xmapped12726.CLK','Xmapped12727.CLK','Xaddr2.CLK']),
    'CAPTURE_CLK47': ('Xmapped12738.X', [f'Xmapped{i}.CLK' for i in range(12712,12716)]),
    'PCLK': ('Xmapped12749.X', ['decoder_8_inst.PCLK','Xmapped12832.B','Xqual7.B']),
    'SCLK': ('Xmapped12837.X', []),
    'WE': ('Xmapped12838.X', [f'{FABRIC}.WE']),
    'PRECH': ('Xmapped12830.X', [f'{FABRIC}.PRECH']),
}


class Network:
    def __init__(self, rc, ext, res, mag='', cap=None):
        self.adj = adjacency(rc)
        self.mos = [c.split() for c in logical_cards(rc) if c.startswith('X')]
        self.nodes = set(self.adj) | {n for m in self.mos for n in m[1:5]}
        self.pred = {}
        for a,b in re.findall(r'(?m)^equiv "([^"]+)" "([^"]+)"',ext):
            self.pred.setdefault(a,set()).add(b)
            self.pred.setdefault(b,set()).add(a)
        self.locations = {}
        for name,x,y in re.findall(r'(?m)^(?:rnode|node|substrate) "([^"]+)" \S+ \S+ (-?\d+) (-?\d+)',ext+'\n'+res):
            self.locations[name] = (int(x),int(y))
        self.label_pos = defaultdict(list)
        head = re.compile(r'^[fr]label \S+ (-?\d+) (-?\d+) (-?\d+) (-?\d+) .* (\S+)$')
        for line in mag.splitlines():
            m = head.match(line)
            if m:
                x0,y0,x1,y1 = map(int,m.groups()[:4])
                self.label_pos[m[5]].append(((x0+x1)/2,(y0+y1)/2))
        self.bases = defaultdict(set)
        for node in self.nodes:
            self.bases[re.sub(r'\.[nt]\d+$','',node)].add(node)
        self.cap = capacitances_ff(rc,{})
        self.map = reference_node_map(rc,cap,expected_mos=len(self.mos)) if cap is not None else {}
        self.port_paths = {rail:shortest_tree(self.adj,rail)[0] for rail in ('VDD','VSS')}

    def resolve(self,label):
        visited = set()
        pending = {label}
        while pending:
            item=pending.pop()
            visited.add(item)
            pending.update(self.pred.get(item,set())-visited)
        choices = {n for member in visited for n in self.bases.get(member.removesuffix('#'),())}
        choices.update(visited & self.nodes)
        if not choices:
            raise ValueError(f'Rótulo sem correspondência RC: {label}')
        positions = self.label_pos.get(label) or ([self.locations[label]] if label in self.locations else [])
        located = [(sum((a-b)**2 for a,b in zip(self.locations[n],xy)),n)
                   for n in choices if n in self.locations for xy in positions]
        if located:
            dist,n = min(located)
            return self.point(n, label, distance_um=math.sqrt(dist)*.005)
        return self.point(min(choices), label, distance_um=None)

    def point(self,node,label=None,**extra):
        if node not in self.nodes:
            raise ValueError(f'Nó inexistente: {node}')
        result = {'node':node, 'c_only_net':self.map.get(node), 'coordinate_5nm':self.locations.get(node),
                  'spice_vector': f'v(xdut.{node.lower()})'}
        if label:
            result.update(label=label,**extra)
        return result

    def metrics(self,origin,ends):
        distances,_ = shortest_tree(self.adj,origin['node'])
        group = set(distances)
        return {'incident_ff':math.fsum(c for (a,b),c in self.cap.items() if (a in group) != (b in group)),
                'resistive_nodes':len(group),
                'path_ohm': {key:distances[v['node']] for key,v in ends.items()}}

    def grid(self, locations):
        output={}
        for rail in ('VDD','VSS'):
            ends = {str(b):p[rail] for b,p in enumerate(locations)}
            transfer = effective_matrix(self.adj,rail,[n['node'] for n in ends.values()])
            output[rail] = self.metrics(self.point(rail),ends) | {
                'local_effective_ohm':[row[i] for i,row in enumerate(transfer)],
                'transfer_ohm':transfer}
        return output


def find_cells(net, bl, blb, wl):
    def access(bitline):
        matches = []
        for d in net.mos:
            a,g,b = d[1:4]
            if net.map.get(g) != wl:
                continue
            first,last=net.map.get(a),net.map.get(b)
            if first==bitline:
                matches.append((g,b,a))
            if last==bitline:
                matches.append((g,a,b))
        match, = matches
        return match
    left,right = access(bl),access(blb)
    return {'q':net.point(left[1]), 'qb':net.point(right[1]),
            'wl_left_gate':net.point(left[0]), 'wl_right_gate':net.point(right[0]),
            'bl_access':net.point(left[2]), 'blb_access':net.point(right[2])}


def networks(net):
    control = {}
    metrics = {}
    for role,(origin,target) in ARCH.items():
        control[role]={'driver':net.resolve(origin), 'loads':{label:net.resolve(label) for label in target}}
    columns=[]
    for bit in range(8):
        labels={'bl':f'ECO_BL{bit}','blb':f'ECO_BLB{bit}','sa':f'ECO_SA{bit}',
                'sab':f'ECO_SAB{bit}','sclk':f'ECO_SCLK{bit}',
                'VDD':f'ECO_VDD{bit}','VSS':f'ECO_VSS{bit}'}
        nodes={key:net.resolve(f'{FABRIC}.{label}') for key,label in labels.items()}
        for key,label in [('data_d_driver',f'Xmapped{12686+bit}.X'),
                          ('data_d',f'Xmapped{12708+bit}.D'),('din',f'Xmapped{12708+bit}.Q'),
                          ('data_ff_clk',f'Xmapped{12708+bit}.CLK'),
                          ('data_dout',f'{FABRIC}.DOUT{bit}'),
                          ('output_capture_d',f'Xmapped{12716+bit}.D'),
                          ('output_capture_clk',f'Xmapped{12716+bit}.CLK'),
                          ('data_oe',f'Xmapped{12728+bit}.TE_B')]:
            nodes[key] = net.resolve(label)
        nodes['data_pin'] = net.point(f'DATA[{bit}]')
        # Identify exact input-transistor gates by model, width and the
        # shared NTAIL channel terminal in the two BL/BLB branches.
        def inputs(probe):
            return [d for d in net.mos if d[5]=='sky130_fd_pr__nfet_01v8'
                    and any(re.fullmatch(r'(?i)w=0\.65', token) for token in d[6:])
                    and net.map.get(d[2])==probe['c_only_net']]
        (a,b,tail), = [(a,b,x) for a in inputs(nodes['bl']) for b in inputs(nodes['blb'])
                       for x in {net.map.get(a[1]),net.map.get(a[3])} & {net.map.get(b[1]),net.map.get(b[3])}]
        candidates = [d for d in net.mos if d[5]=='sky130_fd_pr__nfet_01v8'
                      and net.map.get(d[2])==control['SCLK']['driver']['c_only_net']
                      and tail in (net.map.get(d[1]),net.map.get(d[3]))]
        tail_mos, = candidates
        nodes.update(bl_gate=net.point(a[2]),blb_gate=net.point(b[2]),
                     tail_instance=tail_mos[0],
                     sclk_tail_gate=net.point(tail_mos[2]),
                     sclk_tail_source=net.point(tail_mos[3] if net.map.get(tail_mos[1])==tail else tail_mos[1]))
        control['SCLK']['loads'][f'tail_gate_{bit}']=nodes['sclk_tail_gate']
        columns.append(nodes)
    rows=[net.resolve(f'{FABRIC}.wl_driver_{i}.WL') for i in range(8)]
    cells = [[find_cells(net,col['bl']['c_only_net'],col['blb']['c_only_net'],wl['c_only_net'])
              for col in columns] for wl in rows]
    for role, probe in control.items():
        metrics[role] = net.metrics(probe['driver'],probe['loads'])
    bitlines = []
    for b, col in enumerate(columns):
        left=net.metrics(col['bl_gate'],{str(r):cells[r][b]['bl_access'] for r in range(8)})
        right=net.metrics(col['blb_gate'],{str(r):cells[r][b]['blb_access'] for r in range(8)})
        bitlines.append({'bl':left,'blb':right,'difference_bl_minus_blb_ff':left['incident_ff']-right['incident_ff']})
    wordlines = [net.metrics(wl,{f'{b}_{side}':c[f'wl_{side}_gate'] for b,c in enumerate(cells[r])
                                 for side in ('left','right')}) for r,wl in enumerate(rows)]
    dec = [net.resolve(f'decoder_8_inst.DEC{row}') for row in range(8)]
    address = [net.resolve(f'{name}.Q') for name in ('Xmapped12726','Xmapped12727','Xaddr2')]
    return ({'public_pins':{n:net.point(n) for n in PORTS}, 'decoder_outputs':dec,
             'registered_address':address, 'control':control,'columns':columns,
             'wl_driver_outputs':rows,'cells':cells},
            {'controls':metrics,'bitlines':bitlines,'wordlines':wordlines,'supplies':net.grid(columns)})


def baseline(path):
    archived=json.loads((path/'parasites.json').read_text())['candidate']
    rc=(path/'extracted_rc.spice').read_text()
    if sha(path/'extracted_rc.spice')!=archived['pex_sha256']:
        raise ValueError('Baseline 4×8 divergente.')
    ext,res=((path/x).read_text() for x in ('phase3_rc_flat.ext','phase3_rc_flat.res.ext'))
    geometry=path.parent.parent/'candidate_480_v7'/'integrated_flat.mag'
    net=Network(rc,ext,res,geometry.read_text() if geometry.is_file() else '')
    archived['wl_incident_and_path_rc']=[]
    for r in range(4):
        prefix='macro_core.array_and_peripherals'
        probe=net.resolve(f'{prefix}.wl_driver_{r}.WL')
        archived['wl_incident_and_path_rc'].append(net.metrics(probe,{
            str(b):net.resolve(f'{prefix}.bitcell_6t_{8*r+b}.WL') for b in range(8)}))
    labels = {'READ_SELECT':('_34_.Y',['_84_.D']),
              'READ_Q':('_84_.Q',['macro_core.access_valid.A','macro_core.sense_drive.A']),
              'CAPTURE_CLK01':('clkbuf_1_0__f_CLK.X',['_84_.CLK','_86_.CLK']),
              'CAPTURE_CLK47':('clkbuf_1_1__f_CLK.X',['_71_.CLK','_74_.CLK']),
              'PCLK':('macro_core.evaluation.X',['macro_core.array_and_peripherals.row_decoder_0.PCLK'])}
    archived['control_incident_and_path_rc'] = {
        role:net.metrics(net.resolve(origin),{label:net.resolve(label) for label in targets})
        for role,(origin,targets) in labels.items()}
    return archived


def domain_binding(raw, out):
    """A bijective renaming so .save vectors never need escaping."""
    cols = [x.split() for x in logical_cards(raw)[1:-1]]
    private = sorted({node for c in cols for node in c[1:(5 if c[0].startswith('X') else 3)]}
                     - set(PORTS) - {'0'})
    public = {n:re.sub(r'\[(\d+)\]',r'\1',n) for n in PORTS}
    nodes = {**public, **{n:f'pnode{i}' for i,n in enumerate(private)}, '0':'0'}
    assert len(set(nodes.values()))==len(nodes)
    lines = ['.subckt sram_8x8_wrapper ' + ' '.join(public.values())]
    for c in cols:
        n = 5 if c[0].startswith('X') else 3
        lines.append(' '.join([c[0],*[nodes[x] for x in c[1:n]],*c[n:]]))
    (out/'binding.spice').write_text('\n'.join(lines+['.ends sram_8x8_wrapper'])+'\n')
    save(out/'node_aliases.json',nodes)
    return nodes


def attach_vectors(item,names):
    if isinstance(item,dict):
        if 'node' in item and 'spice_vector' in item:
            item['binding_node']=names[item['node']]
            item['spice_vector']=f'v(xdut.{item["binding_node"].lower()})'
        for value in item.values():
            attach_vectors(value,names)
    elif isinstance(item,list):
        for member in item:
            attach_vectors(member,names)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('pex',type=Path)
    p.add_argument('baseline',type=Path)
    p.add_argument('--clock-eco',action='store_true')
    p.add_argument('--delayed-sclk',action='store_true')
    a=p.parse_args()
    read=lambda name:(a.pex/name).read_text()
    n=Network(read('extracted_rc.spice'),read('phase3_rc_flat.ext'),read('phase3_rc_flat.res.ext'),
              read('phase3_rc_flat.mag'),read('c_only.spice'))
    maps, metrics=networks(n)
    if a.clock_eco:
        pclk=maps['control']['PCLK']['driver']
        gates=sorted({d[2] for d in n.mos if n.map.get(d[2])==pclk['c_only_net']
                      and any(n.map.get(t,t).startswith('decoder_8_inst.') for t in (d[1],d[3]))})
        if not gates:
            raise ValueError('Terminais de PCLK do decoder não localizados.')
        taps={'pclk_phase':n.resolve('Xmapped12749.C'), 'sclk_phase':n.resolve('Xmapped12837.B')}
        if a.delayed_sclk:
            taps['sclk_delayed_phase']=n.resolve('Xmapped12837.C')
            prech=maps['control']['PRECH']['driver']['c_only_net']
            for bit,col in enumerate(maps['columns']):
                taps[f'prech_local{bit}']=n.resolve(f'{FABRIC}.precharge_{bit}.PRECH')
                bls={col[key]['c_only_net'] for key in ('bl','blb')}
                nodes=sorted({d[2] for d in n.mos if n.map.get(d[2])==prech
                              and bls.intersection(n.map.get(t) for t in (d[1],d[3]))})
                if not nodes:
                    raise ValueError(f'Gate físico de PRECH ausente no bit {bit}.')
                taps.update({f'prech_gate{bit}_{i}':n.point(g) for i,g in enumerate(nodes)})
        taps.update({f'pclk_decoder_gate{i}':n.point(node) for i,node in enumerate(gates)})
        maps['clock_eco_taps']=taps
        metrics['pclk_decoder_gate_paths']=n.metrics(pclk,{k:v for k,v in taps.items()
                                                           if k.startswith('pclk_decoder_gate')})
    names=domain_binding(read('extracted_rc.spice'),a.pex)
    attach_vectors(maps,names)
    save(a.pex/'physical_probes.json',{'pex_sha256':sha(a.pex/'extracted_rc.spice'),
         'binding_sha256':sha(a.pex/'binding.spice'),
         'scope':'spice_vector refers to binding.spice; labeled landing proxies carry distance_um',
         'probes':maps})
    save(a.pex/'parasites.json',{'method':'C incident on resistor component (explicit C only); shortest summed R; '
        'supply effective R via reduced Laplacian; storage Q/QB from access devices',
        ('eco' if a.clock_eco else 'try3'):metrics,'baseline_4x8':baseline(a.baseline),
        'p1_lumped_ff':{'BL':80,'BLB':80,'WL':15,'PCLK':20,'READ_SELECT':15,'SCLK':180},
        'p1_comparison':'Scale only. P1 added grounded lumped capacitances; here coupling/distributed C are counted.'})


if __name__=='__main__':
    main()
