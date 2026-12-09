"""Confirm placement and netlist deltas for the verified uniform ECO."""
from collections import Counter
import argparse
from pathlib import Path
import re

from prepare_uniform import BITS, TRIPLE, read, sha, write


def placements(path):
    layout = path.read_text()
    return Counter((cell, transform) for cell, transform in re.findall(
        r"(?m)^use (\S+) +[^\n]*\n(?:timestamp [^\n]*\n)?^transform ([^\n]+)$", layout))


def physical_scope(ref, work, out):
    source = ref / TRIPLE / "physical/fabric_v6"
    before = placements(source / "fabric_hier.mag")
    after = placements(work / "fabric_hier.mag")
    added, removed = after - before, before - after
    assert Counter(cell for cell, _ in removed) == {"sense_amp": 5}
    assert Counter(cell for cell, _ in added) == {
        "strongarm_tt_v0": 5,
        "sky130_fd_sc_hd__buf_1": 10,
        "sky130_fd_sc_hd__tapvpwrvgnd_1": 10,
    }
    assert sum(n for (cell, _), n in after.items() if cell == "bitcell_6t") == 32
    cores = read(work / "placements.json")
    for bit, meta in cores.items():
        x, y = meta["origin_magic_5nm"]
        position = ("strongarm_tt_v0", f"1 0 {x} 0 1 {y}")
        assert after[position] == 1
        assert (added[position] == 1) == (int(bit) in BITS)
    old = (source / "macro_reference.spice").read_text().splitlines()
    new = (work / "macro_reference.spice").read_text().splitlines()
    net_removed, net_added = Counter(old) - Counter(new), Counter(new) - Counter(old)
    assert sum(net_removed.values()) == 5 and sum(net_added.values()) == 15
    for bit in BITS:
        assert net_removed[f"Xsense{bit} VDD VSS BL{bit} BLB{bit} SCLK DOUT{bit} DOUT_B{bit} sense_amp"] == 1
        assert net_added[f"Xsense{bit} BL{bit} BLB{bit} SCLK VDD VSS ECO_SA{bit} ECO_SAB{bit} strongarm_tt_v0"] == 1
        for port, suffix in (("SA", ""), ("SAB", "_B")):
            buffer = f"Xbuf{port.lower()}{bit} ECO_{port}{bit} VSS VSS VDD VDD DOUT{suffix}{bit} sky130_fd_sc_hd__buf_1"
            assert net_added[buffer] == 1, buffer
    old_tcl = (source / "fabric.tcl").read_text().splitlines()
    new_tcl = (work / "fabric.tcl").read_text().splitlines()
    begin = new_tcl.index("# Physical uniform ECO: existing StrongARM 3, 6, 7 above.")
    end = new_tcl.index("save fabric_hier")
    new_without_eco = new_tcl[:begin] + new_tcl[end:]
    deleted = Counter(old_tcl) - Counter(new_without_eco)
    assert not Counter(new_without_eco) - Counter(old_tcl)
    assert sum(deleted.values()) == 39
    old_projected = [command for command in old_tcl if command not in deleted]
    assert old_projected == new_without_eco, "Retained routes must remain in original order"
    write(out, {
        "status": "PASS_SCOPE_COMPARISON",
        "source_mag_sha256": sha(source / "fabric_hier.mag"),
        "candidate_mag_sha256": sha(work / "fabric_hier.mag"),
        "counts": dict(Counter(cell for cell, _ in after)),
        "reported_placements": cores,
        "removed_fabric_commands": list(deleted),
        "removed_reference_lines": list(net_removed),
        "added_reference_lines": list(net_added),
        "retained_routes_have_identical_tcl_order": True,
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ref", type=Path)
    parser.add_argument("fabric", type=Path)
    parser.add_argument("receipt", type=Path)
    args = parser.parse_args()
    physical_scope(args.ref, args.fabric, args.receipt)
