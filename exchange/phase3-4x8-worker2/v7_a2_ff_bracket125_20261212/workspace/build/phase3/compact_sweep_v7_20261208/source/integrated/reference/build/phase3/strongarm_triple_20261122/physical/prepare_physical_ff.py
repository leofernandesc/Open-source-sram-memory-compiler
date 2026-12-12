"""Bind the verified new GDS PEX to unchanged C250 and audit its observation sites."""
from collections import defaultdict, deque
import difflib
import json
from pathlib import Path
import re
import shutil
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
sys.path.insert(0,str(ROOT))
from prepare_triple import (BITS, SOURCE, PEX, MUX_INPUTS, WL, CTRL, digest, read, write, sole,
                             ResistanceGraph, extract_cards, kind, outside, ends, id_inst, flatten, V)
from analyze_triple import D_PINS, Q_PINS
from compare_ff import CAPTURE_PINS, SCLK_PINS
from phase3_rc_characterization import bind_rc_deck
from phase3_rc_extraction import EXPECTED_PINS, logical_cards
from phase3_rc_probe import rc_node_map

STABLE=(D_PINS+Q_PINS+CAPTURE_PINS+MUX_INPUTS+WL+tuple(CTRL.values())+
        ("rc8657","rc6413","rc6451","rc6960","rc6955"))


def canonical_port_order(raw):
    cards = logical_cards(raw)
    index = sole(i for i, card in enumerate(cards) if card.lower().startswith(".subckt "))
    directive, name, *ports = cards[index].split()
    assert len(ports) == len(EXPECTED_PINS) and set(ports) == set(EXPECTED_PINS), ports
    cards[index] = " ".join((directive, name, *EXPECTED_PINS))
    return "\n".join(cards) + "\n"


def root_of(label):
    return re.sub(r"\.[tn]\d+$","",label)


def equivalent_labels(text):
    graph=defaultdict(set)
    for a,b in re.findall(r'^equiv "([^"]+)" "([^"]+)"',text,re.M):
        graph[a].add(b)
        graph[b].add(a)
    return graph


class PhysicalMap:
    def __init__(self, raw, ext):
        self.names=rc_node_map(raw)
        self.inverse={v:k for k,v in rc_node_map(PEX.read_text()).items()}
        self.aliases=equivalent_labels(ext)
        self.roots=defaultdict(list)
        for label in self.names:
            self.roots[root_of(label)].append(label)
        self.binding,_=bind_rc_deck(canonical_port_order(raw))
        self.binding=re.sub(r"(?<!\S)rc(\d+)(?!\S)",r"pnode\1",self.binding)
        self.graph=ResistanceGraph(extract_cards(self.binding))
        self.mos={n:c for n,c in extract_cards(self.binding).items() if n.startswith("X")}

    def rename(self,raw):
        key=self.names[raw]
        return ("pnode"+key[2:]) if re.fullmatch(r"rc\d+",key) else key

    def search(self,raw):
        if raw in self.names:
            return self.rename(raw)
        label=root_of(raw)
        visited=set()
        queue=deque([label])
        hits=set()
        while queue:
            a=queue.popleft()
            if a in visited:
                continue
            visited.add(a)
            hits.update(self.roots[a])
            queue.extend(self.aliases[a]-visited)
        assert hits,(raw,sorted(visited)[:20])
        assert len({self.graph.group(self.rename(v)) for v in hits})==1,(raw,sorted(hits))
        best=min(hits,key=lambda x:(not x.endswith(".n0"),not x==root_of(raw),x))
        return self.rename(best)

    def known(self,name):
        return self.search(self.inverse[name])

    def named_core(self,suffix):
        labels={label for label in set(self.roots)|set(self.aliases)
                if label.endswith("."+suffix) or label==suffix}
        label=sole(labels)
        return self.search(label)

    def channels(self,group):
        return {n:c for n,c in self.mos.items() if ends(c)&group}


def physical_vector(node):
    if not node.startswith("pnode"):
        return f"v({node.lower()})"
    return V(node)


def circuit(pm):
    g=pm.graph.group
    vg,sg=g("VDD"),g("VSS")
    assert vg.isdisjoint(sg)
    c={key:pm.known(old) for key,old in CTRL.items()}
    clk=g(c["trunk"])
    prech=g(c["precharge_plate"])
    wg={row:g(pm.known(key)) for row,key in enumerate(WL)}
    drv={n:s for n,s in pm.channels(clk).items() if s[1] in g(c["nand"])}
    assert len(drv)==len(pm.channels(clk))==8
    ports={old:pm.known(old) for old in STABLE}
    detailed={}
    for b in range(8):
        rawsa=ports[MUX_INPUTS[b]]
        if b in BITS:
            sa0,sab0,bl0,blb0,sclk=(pm.named_core(f"ECO_{n}{b}") for n in ("SA","SAB","BL","BLB","SCLK"))
            sa,sab,bl,blb=map(g,(sa0,sab0,bl0,blb0))
            assert sclk in clk
            a,b2=((sole(n for n,card in pm.channels(k).items() if kind(card,"nfet")
                   and card[1] in other)) for k,other in ((sa,sab),(sab,sa)))
            di_blb=outside(pm.mos[a],sa)
            di_bl=outside(pm.mos[b2],sab)
            dl,dr=map(g,(di_bl,di_blb))
            xi_l=sole(n for n,card in pm.channels(dl).items() if card[1] in bl and kind(card,"nfet"))
            xi_r=sole(n for n,card in pm.channels(dr).items() if card[1] in blb and kind(card,"nfet"))
            tail=outside(pm.mos[xi_l],dl)
            assert outside(pm.mos[xi_r],dr) in g(tail)
            tail_id=sole(n for n,card in pm.channels(g(tail)).items() if card[1] in clk and ends(card)&sg)
            tail_vss=outside(pm.mos[tail_id],g(tail))
            resets=[sole(n for n,card in pm.channels(group).items() if card[1] in clk and ends(card)&vg)
                    for group in (dl,dr,sa,sab)]
            vdd=outside(pm.mos[resets[2]],sa)
            # Complementary output is explicitly driven by its own buf_1; LVS
            # checked every MOS. Follow real latch/reset terminals for probes.
            core_sa=sole(ends(pm.mos[a])&sa)
            core_sab=sole(ends(pm.mos[b2])&sab)
            volts=dict(core_sa=core_sa,core_sab=core_sab,sa=sa0,sab=sab0,
                out_sa=pm.named_core(f"ECO_BUF_SA{b}"),out_sab=pm.named_core(f"ECO_BUF_SAB{b}"),
                mux_sa=rawsa,di_bl=di_bl,di_blb=di_blb,bl=pm.mos[xi_l][1],blb=pm.mos[xi_r][1],
                ntail=tail,sclk=pm.mos[tail_id][1],vdd=vdd,vss=tail_vss,clk_tail=pm.mos[tail_id][1])
            for role,n in zip(("clk_reset_dibl","clk_reset_diblb","clk_reset_sa","clk_reset_sab"),resets):
                volts[role]=pm.mos[n][1]
            currents=dict(tail=tail_id,**{f"reset{i}":n for i,n in enumerate(resets)})
            ports[SCLK_PINS[b]]=pm.mos[tail_id][1]
        else:
            true=g(rawsa)
            np=sole(n for n,card in pm.channels(true).items() if kind(card,"nfet"))
            neg=g(pm.mos[np][1])
            qp,pb=(sole(n for n,card in pm.channels(group).items() if kind(card,"pfet") and card[1] in clk)
                   for group in (true,neg))
            n=outside(pm.mos[np],true)
            tail_id=sole(nm for nm,card in pm.channels(g(n)).items() if card[1] in clk and ends(card)&sg)
            b1,b2=outside(pm.mos[qp],true),outside(pm.mos[pb],neg)
            bl,blb=g(b1),g(b2)
            volts=dict(sa=rawsa,sab=sole(ends(pm.mos[pb])&neg),mux_sa=rawsa,
                       sclk=pm.mos[tail_id][1],ntail=n,bl=b1,blb=b2,
                       native_sampler_bl=pm.mos[qp][1],native_sampler_blb=pm.mos[pb][1],
                       vdd=outside(pm.mos[sole(n for n,card in pm.channels(true).items()
                                if card[1] in neg and ends(card)&vg)],true),
                       vss=outside(pm.mos[tail_id],g(n)))
            ports[SCLK_PINS[b]]=pm.mos[qp][1]
            currents={}
        pmos={n:card for n,card in pm.mos.items() if card[1] in prech
              and (ends(card)&bl or ends(card)&blb)}
        assert len(pmos)==3,(b,pmos)
        currents.update((n,n) for n in pmos)
        states={}
        for row in range(4):
            ports_cell=[]
            for group in (bl,blb):
                a=sole(n for n,card in pm.channels(group).items() if kind(card,"nfet") and card[1] in wg[row])
                ports_cell.append(outside(pm.mos[a],group))
            assert g(ports_cell[0]).isdisjoint(g(ports_cell[1]))
            if b==3 and row==3:
                assert ports["rc6960"] in g(ports_cell[0]) and ports["rc6955"] in g(ports_cell[1])
            states[row]={p:physical_vector(v) for p,v in zip(("q","qb"),ports_cell)}
        probe={k:physical_vector(v) for k,v in volts.items()}
        probe["cells"]=states
        detailed[b]=dict(voltages=probe,currents={k:id_inst("",n,pm.mos[n][4]) for k,n in currents.items()})
    probes=dict(columns=detailed,control={k:physical_vector(v) for k,v in c.items()},
                driver={n:id_inst("",n,data[4]) for n,data in drv.items()})
    return probes,{V(k):physical_vector(v) for k,v in ports.items()}


def bench(deck, probes, aliases):
    out=[]
    old=list(deck.splitlines())
    sig=set(flatten(probes))|set(aliases.values())
    currents={v for v in sig if v.startswith("@")}
    voltages=sig-currents
    for l in old:
        if l.startswith((".save ","wrdata waveform.dat ")):
            tokens=[v for v in l.split() if not v.lower().startswith(("v(xdut.","@m.xdut."))]
            used={v.lower() for v in tokens}
            add=(voltages|(currents if l.startswith(".save ") else set()))-used
            l=" ".join(tokens+sorted(add))
            if l.startswith("wrdata waveform.dat "):
                l+="\nwrdata currents.dat "+" ".join(sorted(currents))
        out.append(l)
    new="\n".join(out)+"\n"
    drop=lambda s:[l for l in s if not l.startswith((".save ","wrdata "))]
    assert drop(old)==drop(new.splitlines())
    assert "tran 10p 250n 0 25p" in new and ".lib" in new and '" ff' in new
    return new


def main(pex_folder, run):
    geo=read(HERE/"macro_v6/gds_check/results.json")
    base=HERE/"macro_v6/sram_4x8.gds"
    status=read(pex_folder/"manifest.json")
    dc=(pex_folder/"dc_lvs.log").read_text()
    assert "Circuits match uniquely." in dc and not re.search(r"(?i)property errors|do not match|black.box",dc)
    assert status["status"]=="PASS_RC_STRUCTURE" and status["power_connectivity"]["rails_short_through_resistors"] is False
    assert digest(base)==geo["artifacts"][base.name]==status["gds_sha256"]
    raw=pex_folder/"extracted_rc.spice"
    assert digest(raw)==status["artifacts"][raw.name]
    ext=pex_folder/"phase3_rc_flat.ext"
    assert digest(ext)==status["artifacts"][ext.name]
    pm=PhysicalMap(raw.read_text(),ext.read_text())
    assert len(pm.mos)==1785
    probes,aliases=circuit(pm)
    cards=extract_cards(pm.binding)
    actual={n for key,unit in cards.items() for n in (unit[:4] if key.startswith("X") else unit[:2])}
    for vector in set(flatten(probes))|set(aliases.values()):
        if m:=re.fullmatch(r"v\(xdut\.(pnode\d+)\)",vector):
            assert m[1] in actual,vector
        elif m:=re.fullmatch(r"@m\.xdut\.(x\d+)\.m(\w+)\[id\]",vector):
            assert pm.mos[m[1].upper()][4]==m[2],vector
        else:
            assert vector.upper() in {f"V({n.upper()})" for n in actual if not n.startswith("pnode")},vector
    original=(SOURCE/"bench.spice").read_text()
    new=bench(original,probes,aliases)
    run.mkdir(parents=True)
    (run/"bench.spice").write_text(new)
    (run/"binding.spice").write_text(pm.binding)
    for name in ("model_hashes.json","fabric.spice"):
        shutil.copyfile(SOURCE/name,run/name)
    write(run/"map.json",dict(probes=probes,analysis_aliases=aliases,
                              gds_sha256=digest(base),physical_pex_sha256=digest(raw),
                              scope="integrated physical. Probes identify real extracted terminals."))
    (run/"bench.diff").write_text("".join(difflib.unified_diff(original.splitlines(True),new.splitlines(True),
                                                            fromfile="native_C250",tofile="physical_C250")))
    keep=("bench.spice","binding.spice","model_hashes.json","fabric.spice","map.json")
    write(run/"preflight.json",dict(gate="READY",corner="ff",stop_ns=250,max_step_ps=25,nominal_v=1.8,temp_c=27,
         physical_pex_sha256=digest(raw),gds_sha256=digest(base),outputs={n:digest(run/n) for n in keep}))
    print("READY, fully physical C250 FF, stimuli unchanged")


if __name__=="__main__":
    main(*(Path(v) for v in sys.argv[1:]))
