"""Produce an isolated complete 4x8 PEX contrast with a single virtual sense ECO."""
import argparse
from collections import Counter
import difflib
import json
from pathlib import Path
import re
import shutil

from audit_phase3_sense3_diff_boundary import extract_cards, ResistanceGraph
from prepare_capture import digest

BUILD = Path("build/phase3")
ROOT = Path(__file__).resolve().parent
REF = BUILD / "strongarm_physical_sclk_campaign_20261121/A_capture"
C250 = BUILD / "data3_tt_20261120"
ACTIVE = BUILD / "sense3_strongarm_active_column_tt_20261121"
PEX = BUILD / "danilo_ss_ff2_spaced_pex_sealed/extracted_rc.spice"
REMOVED = {"X102","X234","X235","X351","X521","X1267","X1560"}
PIN = {"BL":"rc8210","BLB":"rc8222","SCLK":"rc8585","VDD":"rc1713","VSS":"rc5874",
       "SA":"eco_sa","SAB":"eco_sab","NTAIL":"rc7187","DI_BL":"eco_di_bl","DI_BLB":"eco_di_blb"}
OUT = ("rc5993","rc8025")
STD = "sky130_fd_sc_hd__buf_1"
NEW_V = ("eco_sa","eco_sab","eco_di_bl","eco_di_blb","rc1713","rc5874","rc8571")
CURRENT = {"xtail":"nfet_01v8","xin_bl":"nfet_01v8","xin_blb":"nfet_01v8",
           "xr_di_bl":"pfet_01v8","xr_di_blb":"pfet_01v8","xr_sa":"pfet_01v8","xr_sab":"pfet_01v8"}
PRECH = ("x1352","x1645","x374")


def load(p):
    return json.loads(p.read_text())


def write(p,data):
    p.write_text(json.dumps(data,indent=2)+"\n")


def prove_topology(d):
    g = ResistanceGraph(d)
    group = g.group
    sa, sab, tail = group(OUT[0]),group(OUT[1]),group(PIN["NTAIL"])
    clk, vdd, vss = group("rc8562"), group("VDD"), group("VSS")
    assert len({sa,sab,tail,clk,vdd,vss}) == 6
    def channels(group_):
        return {n for n,c in d.items() if n.startswith("X") and {c[0],c[2]} & group_}
    assert channels(tail) == {"X102","X234","X351"}
    assert channels(sa) == {"X102","X235","X1267"}
    assert channels(sab) == {"X234","X521","X1560"}
    assert channels(sa) | channels(sab) | channels(tail) == REMOVED
    assert {n for n,c in d.items() if n.startswith("X") and c[1] in sa} == {"X173","X920","X234","X1560"}
    assert {n for n,c in d.items() if n.startswith("X") and c[1] in sab} == {"X102","X1267"}
    assert set(d["X235"][::2][:2]) == {PIN["BL"],OUT[0]}
    assert set(d["X521"][::2][:2]) == {PIN["BLB"],OUT[1]}
    assert d["X351"][:3] == [PIN["VSS"],PIN["SCLK"],PIN["NTAIL"]]
    assert PIN["VDD"] in vdd and PIN["VSS"] in vss
    assert d["R87"] == ["rc8562","rc8571","6.46438"]
    assert d["C131"] == ["rc8562","rc8467","7.54814f"]
    assert {d[n][1] for n in ("X235","X351","X521")} <= clk
    assert all(n in d for n in ("X1352","X1645","X374","X1592","X663"))
    return sa,sab,tail,clk


def add_virtual(old, core_source, buffer_source):
    cards = extract_cards(old)
    groups = prove_topology(cards)
    core = []
    for line in core_source.splitlines():
        if not line.startswith("X"):
            continue
        n,*p = line.split()
        mapped = [PIN[str.upper(k)] for k in p[:4]]
        core.append(" ".join(["XECO_"+n,*mapped,*p[4:]]))
    assert len(core)==11
    native = [line for line in old.splitlines(keepends=True) if not line.split() or line.split()[0] not in REMOVED]
    finish, = [i for i,line in enumerate(native) if line.strip().lower() == ".ends sram_4x8_wrapper"]
    add = core + [
        f"XECO_BUF_SA {PIN['SA']} {PIN['VSS']} {PIN['VSS']} {PIN['VDD']} {PIN['VDD']} {OUT[0]} {STD}",
        f"XECO_BUF_SAB {PIN['SAB']} {PIN['VSS']} {PIN['VSS']} {PIN['VDD']} {PIN['VDD']} {OUT[1]} {STD}",
    ]
    assert not any("XECO_" in line for line in native)
    native[finish:finish] = [line+"\n" for line in add]
    virtual = "".join(native)
    model, = re.findall(r"^\.subckt sky130_fd_sc_hd__buf_1\b.*?^\.ends\s*$", buffer_source, re.M|re.S)
    assert model.splitlines()[0].split()[2:] == ["A","VGND","VNB","VPB","VPWR","X"]
    post = extract_cards(virtual)
    assert cards.keys() - post.keys() == REMOVED and post.keys() - cards.keys() == set()
    assert all(post[k] == cards[k] for k in post)
    # With these retained routes every passive island formerly incident to the
    # replaced transistors is driven by a physical device, R-connected clock or rail.
    assert all(n in virtual for n in (*OUT,PIN["NTAIL"]))
    local = set.union(*(set(x) for x in groups[:3]))| {"rc8584","rc8585","rc8586"}
    cap_inventory = [dict(card=n, terminals=c[:2], value=c[2],
                          treatment="legacy_local_envelope" if set(c[:2]) <= local or
                          (set(c[:2]) & groups[2] and set(c[:2]) & {"VSS","VDD"})
                          else "coupling_or_rail_unchanged") for n,c in cards.items()
                     if n.startswith("C") and set(c[:2]) & local]
    return virtual,model+"\n",add,cards,post,cap_inventory


def instruments(bench,corner):
    currents = [f"@m.xdut.xeco_{x}.msky130_fd_pr__{model}[id]" for x,model in CURRENT.items()]
    currents += [f"@m.xdut.{x}.msky130_fd_pr__pfet_01v8[id]" for x in PRECH]
    voltage = [f"v(xdut.{x})" for x in NEW_V]
    changes={}
    for line in bench.splitlines():
        if line.startswith(".lib "):
            assert line.endswith(" tt")
            changes[line] = line[:-2]+corner
        elif line.startswith(".include \"binding.spice\""):
            changes[line] = line+'\n.include "buf_1.spice"'
        elif line.startswith(".save "):
            changes[line] = line+' '+' '.join(voltage+currents)
        elif line.startswith("wrdata waveform.dat "):
            changes[line] = line+' '+' '.join(voltage)+'\nwrdata currents.dat '+' '.join(currents)
    assert len(changes)==4
    candidate = "\n".join(changes.get(line,line) for line in bench.splitlines())+"\n"
    assert all(not line.startswith(("V","I","B","E","F","G","H")) for edit in changes.values() for line in edit.splitlines())
    assert [l for l in candidate.splitlines() if l.startswith("tran ")] == ["tran 10p 250n 0 25p"]
    return candidate, changes


def prepare(corner):
    if corner != "tt":
        assert load(ROOT/"TT"/"analysis.json")["verdict"] == "VIRTUAL_ECO_TT_PASS"
    gate = load(REF/"validation.json")
    assert gate["verdict"]=="REFERENCE_CAPTURE_VALIDATED"
    assert digest(PEX)==load(C250/"preflight.json")["pex_sha256"]
    original = load(C250/"preflight.json")["artifacts"]
    refs = load(REF/"preflight.json")["outputs"]
    for name,ha in refs.items():
        assert digest(REF/name)==ha
    for name in ("binding.spice","fabric.spice","model_hashes.json"):
        assert refs[name]==original[name]
    bench_old = (REF/"bench.spice").read_text()
    bind_old = (REF/"binding.spice").read_text()
    core, cell = [ACTIVE/"run"/n for n in ("strongarm.spice","cells.spice")]
    archived = load(ACTIVE/"preflight.json")["deck_hashes"]
    for source in (core,cell):
        assert digest(source)==archived[source.name]
    virtu, buf, adds, cards, post, cap = add_virtual(bind_old,core.read_text(),cell.read_text())
    net, changes = instruments(bench_old,corner)
    out = ROOT/corner.upper()
    out.mkdir()
    (out/"bench.spice").write_text(net)
    (out/"binding.spice").write_text(virtu)
    (out/"buf_1.spice").write_text(buf)
    shutil.copyfile(REF/"fabric.spice",out/"fabric.spice")
    # The archived manifest covers all regular SKY130 corners transitively.
    shutil.copyfile(REF/"model_hashes.json",out/"model_hashes.json")
    if corner != "tt":
        assert digest(out/"binding.spice") == digest(ROOT/"TT"/"binding.spice")
        assert digest(out/"buf_1.spice") == digest(ROOT/"TT"/"buf_1.spice")
        tt_text = (ROOT/"TT"/"bench.spice").read_text()
        assert net.replace(f'/sky130.lib.spice" {corner}', '/sky130.lib.spice" tt') == tt_text
    for name,prev,nxt in (("binding",bind_old,virtu),("bench",bench_old,net)):
        lines = difflib.unified_diff(prev.splitlines(keepends=True),nxt.splitlines(keepends=True),
                                     fromfile=f"C250_capture/{name}.spice",tofile=f"{corner.upper()}/{name}.spice")
        (out/f"{name}.diff").write_text("".join(lines))
    write(out/"eco_audit.json",{
       "verdict":"VIRTUAL_ECO_READY","core_pin_map":PIN,"buffer_outputs":dict(zip(("SA","SAB"),OUT)),
       "removed":{n:cards[n] for n in sorted(REMOVED)},"added":adds,
       "all_unchanged_cards":dict(Counter(k[0] for k in post)),
       "passive_treatment":"All extracted R/C unchanged. Existing SA and SAB route spurs remain driven after the matched output buffers. Old NTAIL net mapped to the StrongARM tail. Local extracted capacitance is a geometric envelope; the four new internal nodes use the intrinsic models only.",
       "retained_local_caps":cap,
       "sources":{"sealed_pex_sha256":digest(PEX),"capture_manifest_sha256":digest(REF/"preflight.json"),
                  "StrongARM_11_MOS_sha256":digest(core),"archive_buf_1_source_sha256":digest(cell)},
       "rail_scope":"StrongARM and both buffers use original nearby SA PMOS source node rc1713 / tail return rc5874. No supply clamp, extra voltage source, or short between supply nodes.",
       "edits_in_fixture":list(changes)})
    finish_model_preflight(out,corner)


def finish_model_preflight(out,corner):
    pinned = ("bench.spice","binding.spice","buf_1.spice","fabric.spice","model_hashes.json")
    write(out/"preflight.json",{"gate":"READY","topology":"VIRTUAL_ECO_READY","corner":corner,
            "stop_ns":250,"temperature_c":27,"vdd_nominal":1.8,"max_step_ps":25,
            "outputs":{n:digest(out/n) for n in pinned}})


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("corner",choices=("tt","ss","ff"))
    prepare(p.parse_args().corner)
