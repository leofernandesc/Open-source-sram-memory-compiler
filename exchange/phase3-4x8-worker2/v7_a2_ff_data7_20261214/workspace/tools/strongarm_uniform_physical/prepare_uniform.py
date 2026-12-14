"""Gate and stage only the five new lanes using the archived v6 physical source."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import shutil

TRIPLE = Path("build/phase3/strongarm_triple_20261122")
ISOLATED = Path("build/phase3/strongarm_isolated_and_native_ff_20261122")
BITS = (0, 1, 2, 4, 5)
BASE = Path("build/phase3/strongarm_uniform_20261127")


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text())


def write(path, data):
    path.write_text(json.dumps(data, indent=2) + "\n")


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def rewrite_reference(old):
    for bit in BITS:
        native = f"Xsense{bit} VDD VSS BL{bit} BLB{bit} SCLK DOUT{bit} DOUT_B{bit} sense_amp"
        assert old.splitlines().count(native) == 1, native
        core = f"Xsense{bit} BL{bit} BLB{bit} SCLK VDD VSS ECO_SA{bit} ECO_SAB{bit} strongarm_tt_v0"
        buffers = [
            f"Xbuf{pin.lower()}{bit} ECO_{pin}{bit} VSS VSS VDD VDD DOUT{suffix}{bit} sky130_fd_sc_hd__buf_1"
            for pin, suffix in (("SA", ""), ("SAB", "_B"))
        ]
        old = old.replace(native + "\n", "\n".join([core, *buffers]) + "\n", 1)
    for bit in range(8):
        assert re.search(rf"^Xsense{bit} BL{bit} BLB{bit} SCLK VDD VSS ECO_SA{bit} ECO_SAB{bit} strongarm_tt_v0$", old, re.M)
    return old


def stage(ref, workspace, out):
    v6 = ref / TRIPLE / "physical"
    fabric = v6 / "fabric_v6"
    source = ref / ISOLATED / "physical"
    triple_manifest = read(ref / TRIPLE / "manifest.json")["files"]
    isolated_manifest = read(ref / ISOLATED / "manifest.json")["files"]
    checkpoints = [
        *(fabric.glob("*.mag")),
        *(fabric / n for n in ("fabric.tcl", "fabric_reference.spice", "macro_reference.spice",
                               "leaf_fabric.gds", "placement.json")),
        *(v6 / "macro_v6" / n for n in ("sram_4x8.gds", "sram_4x8.lef", "gds_check/results.json",
                                      "gds_check/magic.log", "gds_check/lvs_verified.log")),
        *(v6 / "pex_verified" / n for n in ("manifest.json", "extracted_rc.spice")),
        source / "reference.spice",
        *(source / "signoff" / n for n in ("strongarm_tt_v0.mag", "strongarm_tt_v0.gds",
                    "strongarm_tt_v0.lef", "strongarm_pex.spice", "pex_audit.json", "route.log", "lvs.log"))
    ]
    verify = {}
    for path in checkpoints:
        key = str(path.relative_to(ref))
        record = triple_manifest.get(key) or isolated_manifest[key]
        actual = sha(path)
        assert actual == record["sha256"], (path, actual, record)
        verify[key] = actual
    assert sha(fabric / "strongarm_tt_v0.mag") == sha(source / "signoff/strongarm_tt_v0.mag")
    receipt = read(v6 / "macro_v6/gds_check/results.json")
    pex = read(v6 / "pex_verified/manifest.json")
    assert receipt["drc"] == 0 and receipt["lvs"] == "UNIQUE_MATCH", receipt
    assert pex["gds_sha256"] == sha(v6 / "macro_v6/sram_4x8.gds")
    assert "Total DRC errors found: 0" in (source / "signoff/route.log").read_text()
    isolated_pex = read(source / "signoff/pex_audit.json")
    assert isolated_pex["gate"] == "PEX_VERIFIED"
    assert isolated_pex["cards"] == {"X": 11, "C": 84, "R": 113}
    assert isolated_pex["size_um"] == [28.77, 18.195]
    assert "Circuits match uniquely." in (source / "signoff/lvs.log").read_text()
    core = (source / "reference.spice").read_text()
    assert re.search(r"^\.subckt strongarm_tt_v0 BL BLB SCLK VDD VSS SA SAB$", core, re.M | re.I)
    assert len(re.findall(r"^[mMxX]\S+ ", core, re.M)) == 11
    virtual = {}
    for corner in ("TT", "SS", "FF"):
        directory = BASE if corner != "FF" else Path("build/phase3/strongarm_uniform_ff_20261201_tentativa2")
        path = workspace / directory / corner / "qualification.json"
        qualification = read(path)
        assert "PASS" in qualification["verdict"], qualification
        virtual[corner] = {"file": str(path.relative_to(workspace)), "sha256": sha(path),
                           "verdict": qualification["verdict"]}
    helper = v6 / "plan_fabric.py"
    verify[str(helper.relative_to(ref))] = sha(helper)
    plan = load_module("plan_fabric", helper)
    old = (fabric / "fabric.tcl").read_text().splitlines()
    remove = []
    for b in BITS:
        p = b * 6000
        remove += [
            f"getcell sense_amp child 0 0 parent {p} 23000",
            f"promote34 {p+1800} 22700", f"promote34 {p+2400} 19400",
            f"promote34 {p+600} 22500", f"promote34 {p+1200} 22350",
            f"promote34 {p-230} 20650",
            f"rect metal4 {p-278} 20650 {p-182} 23500",
        ]
        if b != 0:
            remove.append(f"via45 {p-230} 23500")
    assert all(old.count(line) == 1 for line in remove)
    candidate = [line for line in old if line not in remove]
    new_routes = []
    placements = read(fabric / "placement.json")["placements"]
    for bit in BITS:
        commands, placement = route_column(plan, bit)
        new_routes.extend(commands)
        placements[str(bit)] = placement
    mark = candidate.index("save fabric_hier")
    candidate[mark:mark] = ["# Physical uniform ECO: existing StrongARM 3, 6, 7 above.", *new_routes]
    out.mkdir()
    for path in fabric.glob("*.mag"):
        if path.name not in ("fabric_hier.mag", "leaf_fabric.mag", "sense_amp.mag"):
            shutil.copyfile(path, out / path.name)
    for stem in ("fabric_reference", "macro_reference"):
        (out / (stem + ".spice")).write_text(rewrite_reference((fabric / (stem + ".spice")).read_text()))
    (out / "fabric.tcl").write_text("\n".join(candidate) + "\n")
    write(out / "placements.json", placements)
    write(out / "preflight.json", {"status": "READY_FOR_PHYSICAL_IMPLEMENTATION",
          "geometry": "v6 with five local sense replacements, baseline SCLK rail, fixed top ports",
          "reference_sha256": verify, "virtual": virtual, "placements": placements,
          "position_unit_nm": 5, "native_senses_removed": list(BITS),
          "existing_strongarm_preserved": [3, 6, 7],
          "prospective_placement": "bit 5 staggered downward to preserve bits 3 and 6",
          "footprint_um": [540, 380]})


def route_column(plan, bit, *, core_offset=0, stagger_override=None, clock_track=None):
    native_x = 6000 * bit
    stagger = (bit == 5) if stagger_override is None else stagger_override
    x = (28700 if stagger else native_x) + core_offset
    shift = -5400 if stagger else 0
    oy = 25114 + shift
    ox = x - 262
    bl, blb = ox + 1150, ox + 5150
    sclk_pin = ox + 310
    sclk_route = -230 if bit == 0 else sclk_pin
    if clock_track is not None:
        sclk_route = clock_track
    vdd_route = 29380 if stagger else sclk_pin
    ground = native_x + 2400
    ybuf = 27472 + shift
    sa, sab = ox + 5980, ox + 660
    sa_route = 34270 if stagger else sa
    route = [f"getcell strongarm_tt_v0 child 0 0 parent {ox} {oy}"]
    for role, target, pin, level in (
        ("BL", native_x + 600, bl, 23020 + shift),
        ("BLB", native_x + 1200, blb, 23250 + shift),
    ):
        route.extend([f"vwire metal2 {pin} {level} {oy-1330} 34",
                      f"via23 {pin} {level}", f"promote34 {target} {level}",
                      f"hwire metal3 {pin} {target} {level} 48",
                      f"eco_label ECO_{role}{bit} metal2 {pin} {oy-1330}"])
    for role, track, y, rail in (("SCLK", sclk_route, oy+790, 23500), ("VDD", vdd_route, oy+980, 31400)):
        route.extend([f"hwire metal3 {sclk_pin} {track} {y} 48",
                      *plan.branch(track, y, rail),
                      f"eco_label ECO_{role}{bit} metal4 {track} {y}"])
    route.extend([f"promote34 {ground} {oy-350}",
                  f"hwire metal3 {sclk_pin} {ground} {oy-350} 48",
                  f"eco_label ECO_VSS{bit} metal4 {ground} {oy-350}"])
    if stagger:
        route.append(f"hwire metal3 {sa} {sa_route} {oy+410} 48")
    for role, track, y, bx in (("SAB", sab, oy+600, x+1230), ("SA", sa_route, oy+410, x+4930)):
        route.extend([f"promote34 {track} {y}",
                      f"vwire metal4 {track} {y} {ybuf+238} 48",
                      f"promote34 {track} {ybuf+238}",
                      f"eco_label ECO_{role}{bit} metal4 {track} {y}"])
        commands, access, _ = plan.buffer_at(bx, ybuf, track, vdd_route, ground, role, f"ECO_BUF_{role}{bit}")
        route.extend(commands)
        if access:
            px, py = access
            escape = {0: -580, 5: native_x + 170}.get(bit, native_x - 450)
            route.extend([f"hwire metal3 {px} {escape} {py} 48",
                          f"promote34 {escape} {py}",
                          f"vwire metal4 {escape} 20995 {py} 48",
                          f"promote34 {escape} 20995",
                          f"hwire metal3 {escape} {native_x+170} 20995 48"])
            if stagger:
                route.append("rect metal3 30106 20935 30234 21055")
    return route, {
        "origin_magic_5nm": [ox, oy],
        "core_bbox_nm": [v * 5 for v in (x, 23750 + shift, x + 5754, 27389 + shift)],
        "old_column_x_nm": native_x * 5,
        "buffer_left": [x + 1230, ybuf],
        "buffer_right": [x + 4930, ybuf],
        "branch": {"SCLK": [sclk_route, oy+790], "VDD": [vdd_route, oy+980],
                   "VSS": [ground, oy-350], "BL": [bl, oy-1330], "BLB": [blb, oy-1330],
                   "SA": [sa_route, oy+410], "SAB": [sab, oy+600]},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference_checkout", type=Path)
    parser.add_argument("workspace", type=Path)
    parser.add_argument("fabric_output", type=Path)
    args = parser.parse_args()
    stage(args.reference_checkout, args.workspace, args.fabric_output)
