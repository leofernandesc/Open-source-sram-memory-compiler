"""Construct the frozen hybrid C250 deck, with three unmodified extracted leaves."""
import argparse
from collections import Counter
from decimal import Decimal
import difflib
import json
from pathlib import Path
import re
import shutil
import sys

from audit_phase3_sense3_diff_boundary import extract_cards, ResistanceGraph
from prepare_capture import digest

BASE = Path("build/phase3")
ROOT = Path(__file__).resolve().parent
NATIVE = BASE/"strongarm_isolated_and_native_ff_20261122"
ECO = BASE/"strongarm_virtual_eco_20261121"
SOURCE = NATIVE/"FF_native"
PHYSICAL = NATIVE/"physical/signoff"
PEX = BASE/"danilo_ss_ff2_spaced_pex_sealed/extracted_rc.spice"
BITS = (3,6,7)
CLK = "rc8562"
RAILS = ("VDD","VSS")
MUX_INPUTS = ("rc6015","rc6010","rc6002","rc5991","rc5986","rc5975","rc5970","rc5962")
MUX_NAMES = ("_43_","_42_","_41_","_40_","_39_","_38_","_37_","_36_")
FF_NAMES = ("_75_","_76_","_77_","_78_","_79_","_80_","_81_","_82_")
WL = ("rc8059","rc8084","rc8109","rc7944")
PIN_NAMES = ("BL","BLB","SCLK","VDD","VSS","SA","SAB")
CTRL = dict(tap80="rc8464",read_n="rc6252",read_p="rc6253",nand="rc7285",
            precharge_plate="rc8467",trunk=CLK)
PRIOR_BRANCH = "integration/phase3-danilo-ss"
PRIOR_HEAD = "8e1d961d65054b59f9032ed5f9338d9ee4353c33"
V = lambda n: f"v(xdut.{n})"


def read(path):
    return json.loads(path.read_text())


def write(path, payload):
    path.write_text(json.dumps(payload, indent=2)+"\n")


def sole(items):
    item, = items
    return item


def ends(card):
    return {card[0],card[2]}


def outside(card, group):
    return sole(ends(card)-group)


def kind(card, model):
    return card[4].endswith("__"+model+"_01v8")


def topology(binding, original_pex):
    d = extract_cards(binding)
    raw = extract_cards(original_pex)
    graph = ResistanceGraph(d)
    mos = {name:card for name,card in d.items() if name.startswith("X")}
    vg,sg = map(graph.group, RAILS)
    clk = graph.group(CLK)
    assert {sg,vg,clk} and len({sg,vg,clk})==3
    channels = lambda group: {n:c for n,c in mos.items() if ends(c)&group}
    shared_driver = {n:mos[n] for n in channels(clk) if mos[n][1] in graph.group("rc7285")}
    assert len(shared_driver)==8 and len(channels(clk))==8, shared_driver
    column = {}
    for bit, sa_net in enumerate(MUX_INPUTS):
        sa = graph.group(sa_net)
        npm = channels(sa)
        ntrue = sole(n for n,c in npm.items() if kind(c,"nfet"))
        sab = graph.group(mos[ntrue][1])
        nbar = sole(n for n,c in channels(sab).items() if kind(c,"nfet"))
        assert mos[nbar][1] in sa
        tail_net = outside(mos[ntrue],sa)
        tail = graph.group(tail_net)
        assert outside(mos[nbar],sab) in tail
        ntail = sole(n for n,c in channels(tail).items() if ends(c)&sg and c[1] in clk)
        assert set(channels(tail))=={ntrue,nbar,ntail}
        assert not any({c[1],c[3]}&tail for c in mos.values())
        ps, pb = (sole(n for n,c in channels(group).items() if kind(c,"pfet") and c[1] in clk)
                  for group in (sa,sab))
        pr, prb = (sole(n for n,c in channels(group).items() if kind(c,"pfet") and c[1] in other)
                   for group,other in ((sa,sab),(sab,sa)))
        bl,blb = outside(mos[ps],sa),outside(mos[pb],sab)
        vdd,vss = outside(mos[pr],sa),outside(mos[ntail],tail)
        a,b = (sole(ends(mos[n])&group) for n,group in ((ps,sa),(pb,sab)))
        assert vdd in vg and outside(mos[prb],sab) in vg and vss in sg and vg.isdisjoint(sg)
        assert all(mos[n][3] in vg for n in (ps,pb,pr,prb))
        assert all(mos[n][3] in sg for n in (ntrue,nbar,ntail))
        assert len({graph.group(bl),graph.group(blb),sa,sab,clk,tail,vg,sg})==8
        assert f"write_driver_{bit}.BL." in ' '.join(raw[ps][:4])
        assert f"write_driver_{bit}.BLB." in ' '.join(raw[pb][:4])
        assert f"{MUX_NAMES[bit]}.A1." in ' '.join(raw[ps][:4])
        assert f"sense_amp_{bit}.SA_OUTB." in ' '.join(raw[pb][:4])
        removed = {ntrue,nbar,ntail,ps,pb,pr,prb}
        assert removed == set(channels(sa))|set(channels(sab))|set(channels(tail))
        mux_load={n for n,c in mos.items() if c[1] in sa and n not in removed}
        assert len(mux_load)==2 and all(c[1].startswith(f"{MUX_NAMES[bit]}.A1.")
                   for n in mux_load if (c:=raw[n]))
        assert not any(c[1] in sab for n,c in mos.items() if n not in removed)
        entry = dict(bl=bl,blb=blb,sclk=mos[ntail][1],vdd=vdd,vss=vss,sa=a,sab=b,
                     mux_sa=sa_net,mux=MUX_NAMES[bit],ff=FF_NAMES[bit],mux_loads=sorted(mux_load),
                     native_tail=tail_net, native_sampler_bl=mos[ps][1],
                     native_sampler_blb=mos[pb][1],native_sense_components=sorted(removed))
        cells = {}
        for row,wl in enumerate(WL):
            groups = [graph.group(bitline) for bitline in (bl,blb)]
            devices = [sole(n for n,c in channels(group).items()
                            if kind(c,"nfet") and c[1] in graph.group(wl)) for group in groups]
            q,qb = [outside(mos[n],group) for n,group in zip(devices,groups)]
            gq,gqb = map(graph.group,(q,qb))
            def transfer(group, complement):
                return sorted(n for n,c in channels(group).items()
                              if c[1] in complement and ends(c)&(vg|sg))
            assert len({gq,gqb,vg,sg,clk,sa,sab,*groups})==9
            assert len(transfer(gq,gqb))==len(transfer(gqb,gq))==2
            cells[row] = dict(q=q,qb=qb,access=devices)
        entry["cells"] = cells
        if bit in BITS:
            entry["excise"] = {n:c for n,c in d.items() if n.startswith(("R","C")) and set(c[:2])&tail}
            entry["legacy_tail_group"] = sorted(tail)
            named = f"xtriple{bit}."
            entry["observed_core"] = {k:named+x for k,x in
                dict(sa="sa.t3",sab="sab.t2",di_bl="a_577_1716.t0",di_blb="a_4077_n898.t1",
                     ntail="a_1165_n865.t2",clk_tail="sclk.t0",clk_reset_dibl="sclk.t4",
                     clk_reset_diblb="sclk.t1",clk_reset_sa="sclk.t2",clk_reset_sab="sclk.t3").items()}
            entry["core_inputs"] = dict(zip(PIN_NAMES, (bl,blb,entry["sclk"],vdd,vss,
                                                       f"triple{bit}_sa",f"triple{bit}_sab")))
        precharge = [n for n,c in mos.items() if kind(c,"pfet") and c[1] in graph.group("rc8467")
                  and (ends(c)&graph.group(bl) or ends(c)&graph.group(blb))]
        # The opposite plates of C131 have their own physical routes. PRECH
        # gate sensing uses the actual transistor terminals in the same group.
        assert len(precharge)==3,(bit,precharge)
        entry["precharge_devices"] = precharge
        column[bit] = entry
    assert sum(len(v["cells"]) for v in column.values())==32
    qgroups = {graph.group(record[k]) for col in column.values() for record in col["cells"].values()
               for k in ("q","qb")}
    assert len(qgroups)==64
    assert len(set.union(*(set(col["native_sense_components"]) for col in column.values())))==56
    return d,column,shared_driver


def candidate(old, cards, columns):
    removed = set()
    added = []
    for bit in BITS:
        col = columns[bit]
        removed.update(col["native_sense_components"])
        removed.update(col["excise"])
        pins = col["core_inputs"]
        added.extend((
            f"XTRIPLE{bit} {' '.join(pins.values())} strongarm_tt_v0",
            f"XTRIPLE_BUF{bit}_SA {pins['SA']} {col['vss']} {col['vss']} {col['vdd']} {col['vdd']} {col['sa']} sky130_fd_sc_hd__buf_1",
            f"XTRIPLE_BUF{bit}_SAB {pins['SAB']} {col['vss']} {col['vss']} {col['vdd']} {col['vdd']} {col['sab']} sky130_fd_sc_hd__buf_1"))
    lines = [s for s in old.splitlines() if not s.split() or s.split()[0] not in removed]
    i = sole(i for i,l in enumerate(lines) if l.strip().lower()==".ends sram_4x8_wrapper")
    lines[i:i] = added
    result="\n".join(lines)+"\n"
    now=extract_cards(result)
    assert cards.keys()-now.keys()==removed and not now.keys()-cards.keys()
    assert all(cards[k]==now[k] for k in now)
    assert sum(k.startswith("X") for k in removed)==21
    assert set(("C131","R87")) <= now.keys()
    assert not any(set(c[:2]) & set(columns[bit]["legacy_tail_group"])
                   for bit in BITS for n,c in now.items() if n.startswith(("R","C")))
    return result,added,{k:cards[k] for k in sorted(removed)}


def id_inst(prefix, device, model):
    return f"@m.xdut.{prefix}{device.lower()}.m{model}[id]"


def probe_map(columns, drivers):
    sig = {k:V(n) for k,n in CTRL.items()}
    drive = {n:id_inst("",n,c[4]) for n,c in drivers.items()}
    pins = {}
    for bit,c in columns.items():
        nodes = {k:V(c[k]) for k in ("bl","blb","sclk","vdd","vss","sa","sab","mux_sa",
                                    "native_sampler_bl","native_sampler_blb")}
        nodes["cells"] = {row:{k:V(cell[k]) for k in ("q","qb")} for row,cell in c["cells"].items()}
        currents = {}
        if bit in BITS:
            nodes.update({k: V(n) for k,n in c["observed_core"].items()
                          if k not in ("sa","sab")})
            nodes.update(core_sa=V(c["observed_core"]["sa"]),core_sab=V(c["observed_core"]["sab"]),
                         out_sa=V(c["core_inputs"]["SA"]),out_sab=V(c["core_inputs"]["SAB"]))
            currents.update({k:id_inst(f"xtriple{bit}.",n,"sky130_fd_pr__"+m)
                  for k,(n,m) in dict(tail=("x7","nfet_01v8"),reset0=("x1","pfet_01v8"),
                  reset1=("x3","pfet_01v8"),reset2=("x5","pfet_01v8"),reset3=("x8","pfet_01v8")).items()})
        else:
            nodes["ntail"] = V(c["native_tail"])
        currents.update({n:id_inst("",n,"sky130_fd_pr__pfet_01v8") for n in c["precharge_devices"]})
        pins[bit] = dict(voltages=nodes,currents=currents)
    return dict(control=sig,driver=drive,columns=pins)


def flatten(d):
    for v in d.values():
        if isinstance(v,dict):
            yield from flatten(v)
        else:
            yield v


def instrument(old, corner, probe):
    to_save=set(flatten(probe))
    saved_volts={v for v in to_save if not v.startswith("@")}
    idlist={v for v in to_save if v.startswith("@")}
    net=[]
    for l in old.splitlines():
        if l.startswith(".lib "):
            l=l.rsplit(" ",1)[0]+" "+corner
        elif l.startswith('.include "binding.spice"'):
            l+='\n.include "strongarm_pex.spice"\n.include "buf_1.spice"'
        elif l.startswith(".save "):
            l+=' '+' '.join(sorted((saved_volts|idlist)-{s.lower() for s in l.split()}))
        elif l.startswith("wrdata waveform.dat "):
            l+=' '+' '.join(sorted(saved_volts-{s.lower() for s in l.split()}))
            l+='\nwrdata currents.dat '+' '.join(sorted(idlist))
        net.append(l)
    result="\n".join(net)+"\n"
    comparison=lambda data:[line for line in data.splitlines()
                            if not line.startswith((".lib",".save","wrdata",'.include "strongarm_pex.spice"',
                                                    '.include "buf_1.spice"'))]
    assert comparison(old)==comparison(result)
    assert "tran 10p 250n 0 25p" in result
    return result


def remove_retired_probes(text, groups):
    retired={V(node).lower() for nodes in groups for node in nodes}
    output=[]
    for row in text.splitlines():
        if row.startswith((".save","wrdata waveform.dat")):
            row=" ".join(name for name in row.split() if name.lower() not in retired)
        output.append(row)
    return "\n".join(output)+"\n"


def assert_no_stale_top_probes(bench, binding):
    original=extract_cards(binding)
    top_nodes={n.lower() for k,v in original.items() for n in (v[:4] if k.startswith("X") else v[:2])}
    additions=re.findall(r"^XTRIPLE[0-9]+ (.+?) strongarm_tt_v0$",binding,re.M)
    top_nodes.update(n.lower() for pins in additions for n in pins.split())
    named=set(re.findall(r"v\(xdut\.([\w]+)\)",bench,re.I))
    assert {v.lower() for v in named}<=top_nodes, sorted({v.lower() for v in named}-top_nodes)


def main(corner):
    assert (ROOT/"branch.txt").read_text().strip()==PRIOR_BRANCH
    assert (ROOT/"head.txt").read_text().strip()==PRIOR_HEAD
    if corner!="ff":
        assert read(ROOT/"FF/analysis.json")["verdict"]=="TRIPLE_STRONGARM_FF_PASS"
    control=read(SOURCE/"preflight.json")
    assert digest(PEX)==control["sealed_pex_sha256"]
    for file,sha in control["outputs"].items():
        assert digest(SOURCE/file)==sha
    prev=read(ECO/"FF/preflight.json")
    assert digest(ECO/"FF/buf_1.spice")==prev["outputs"]["buf_1.spice"]
    cell=read(PHYSICAL/"pex_audit.json")
    leaf=PHYSICAL/"strongarm_pex.spice"
    assert digest(leaf)==cell["sha256"]["signoff/strongarm_pex.spice"] and cell["gate"]=="PEX_VERIFIED"
    assert f".subckt strongarm_tt_v0 {' '.join(PIN_NAMES)}" in leaf.read_text()
    assert ".ends" in leaf.read_text() and not re.search(r"^\s*\.end\s*$",leaf.read_text(),re.M)
    assert len(re.findall(r"^X[0-9]+ ",leaf.read_text(),re.M))==11
    old_bind=(SOURCE/"binding.spice").read_text()
    old_bench=(SOURCE/"bench.spice").read_text()
    cards, columns, drivers=topology(old_bind,PEX.read_text())
    binding, added, removed=candidate(old_bind,cards,columns)
    probes=probe_map(columns,drivers)
    retired=[columns[b]["legacy_tail_group"] for b in BITS]
    bench=remove_retired_probes(instrument(old_bench,corner,probes),retired)
    assert_no_stale_top_probes(bench,binding)
    out=ROOT/corner.upper()
    out.mkdir()
    (out/"binding.spice").write_text(binding)
    (out/"bench.spice").write_text(bench)
    for src in (leaf,ECO/"FF/buf_1.spice",SOURCE/"fabric.spice",SOURCE/"model_hashes.json"):
        shutil.copyfile(src,out/src.name)
    write(out/"map.json",dict(columns=columns,driver=drivers,probes=probes,fixture_stop_ns=250,
          added_instances=added,removed_cards=removed,identical_cards=dict(Counter(k[0] for k in cards if k not in removed)),
          treatment="Each old tail has no surviving galvanic attachment after the seven MOS disappear. Delete its cards, including any legacy coupling with one plate in that now removed island. Keep external SA/SAB routes on the buffer outputs, untouched BL/BLB, clock stubs and rail RC. Use each new leaf exactly once, with its own internal extracted parasitics and without reusing the old tail."))
    for n,a,b in (("bench",old_bench,bench),("binding",old_bind,binding)):
        (out/f"{n}.diff").write_text("".join(difflib.unified_diff(a.splitlines(True),b.splitlines(True),
                                                       fromfile="C250_native",tofile="TripleStrongARM")))
    files=("bench.spice","binding.spice","strongarm_pex.spice","buf_1.spice","fabric.spice","model_hashes.json","map.json")
    outputs={name:digest(out/name) for name in files}
    if corner!="ff":
        for n in files[1:]:
            assert outputs[n]==read(ROOT/"FF/preflight.json")["outputs"][n],n
        assert bench.replace(f'/sky130.lib.spice" {corner}', '/sky130.lib.spice" ff')==remove_retired_probes((ROOT/"FF/bench.spice").read_text(),retired)
    write(out/"preflight.json",dict(gate="READY",corner=corner,stop_ns=250,max_step_ps=25,
          nominal_v=1.8,temp_c=27,paired_original_pex=digest(PEX),strongarm_pex=digest(leaf),
          native_reference_sha256=digest(SOURCE/"preflight.json"),outputs=outputs))


if __name__=="__main__":
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument("corner",choices=("ff","tt","ss"))
    main(cli.parse_args().corner)
