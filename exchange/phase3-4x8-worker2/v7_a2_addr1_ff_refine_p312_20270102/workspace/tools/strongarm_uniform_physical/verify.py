"""Assemble the candidate GDS and gate its LVS-verified geometry for full RC."""
import argparse
import json
from pathlib import Path
import re
import shutil
import sys

import klayout.db as db

from prepare_uniform import TRIPLE, load_module, sha, write

ROOT = Path(__file__).resolve().parents[2]
TOP = "sram_4x8_wrapper"
LEAF = "leaf_fabric"
FOOTPRINT = db.Box(0, 0, 540000, 380000)
ORIGIN = db.Trans(135000, -45000)


def assemble(ref, fabric, out):
    v6 = ref / TRIPLE / "physical"
    legacy = load_module("merge_macro", v6 / "merge_macro.py")
    source_gds = v6 / "macro_v6/sram_4x8.gds"
    base_gds = v6 / "fabric_v6/leaf_fabric.gds"
    candidate = legacy.loads(source_gds)
    base_fabric = legacy.loads(base_gds)
    target = candidate.cell(LEAF)
    assert target is not None and not list(target.each_inst())
    source = base_fabric.cell(LEAF)
    normalized = base_fabric.create_cell("v6_normalized")
    for (layer, dtype), shape in legacy.normalized_fabric(base_fabric, source):
        normalized.shapes(base_fabric.layer(layer, dtype)).insert(shape)
    for index in candidate.layer_indexes():
        info = candidate.get_info(index)
        if (info.layer, info.datatype) == (235, 4):
            continue
        reference = base_fabric.find_layer(info)
        compare = db.Region(normalized.begin_shapes_rec(reference)).transformed(ORIGIN) if reference is not None else db.Region()
        assert (db.Region(target.begin_shapes_rec(index)) ^ compare).area() == 0, info
    footprint_layer = candidate.find_layer(235, 4)
    boundary = [s.box for s in target.shapes(footprint_layer).each() if s.is_box()]
    assert boundary == [db.Box(0, 0, 367500, 238500)]
    for index in candidate.layer_indexes():
        target.shapes(index).clear()
    fresh = legacy.loads(fabric / "leaf_fabric.gds")
    assert fresh.dbu == candidate.dbu == 0.001
    for (layer, dtype), shape in legacy.normalized_fabric(fresh, fresh.cell(LEAF)):
        target.shapes(candidate.layer(layer, dtype)).insert(shape)
    target.transform(ORIGIN)
    target.shapes(footprint_layer).insert(boundary[0])
    assert candidate.cell(TOP).bbox() == FOOTPRINT
    out.mkdir()
    gds = out / "sram_4x8.gds"
    candidate.write(str(gds))
    legacy.die_check(legacy.loads(source_gds), legacy.loads(gds))
    shutil.copyfile(fabric / "macro_reference.spice", out / "macro_reference.spice")
    shutil.copyfile(v6 / "verify_macro_without_lef.tcl", out / "verify.tcl")
    write(out / "merge.json", {
        "baseline_gds_sha256": sha(source_gds),
        "baseline_leaf_gds_sha256": sha(base_gds),
        "baseline_leaf_area_xor_nm2": 0,
        "candidate_gds_sha256": sha(gds),
        "candidate_leaf_gds_sha256": sha(fabric / "leaf_fabric.gds"),
        "only_gds_cell_changed": LEAF,
        "retained_outline_um": [540, 380],
    })


def normalize(folder, kind):
    sys.path.insert(0, str(ROOT / "tools"))
    from finish_phase2_layout import normalized_hierarchy
    from run_phase2_physical_pilot import normal_mos

    top, expected_mos = (LEAF, 497) if kind == "fabric" else (TOP, 1845)
    data = (folder / f"{kind}_extracted.spice").read_text()
    data = re.sub(r"(?<![A-Za-z0-9_])\\?(ADDR|DATA)\[(\d+)\]", r"\1\2", data)
    out, count = normal_mos(data, top)
    assert count == expected_mos, (count, expected_mos)
    (folder / "layout_mos.spice").write_text(out)
    reference = (folder / f"{kind}_reference.spice").read_text()
    normalized, _ = normalized_hierarchy(reference)
    assert f".subckt {top} " in normalized
    (folder / "reference_mos.spice").write_text(normalized)
    print(f"{top}: {count} MOS")


def seal(ref, out):
    gds = out / "sram_4x8.gds"
    assert sha(gds) == json.loads((out / "merge.json").read_text())["candidate_gds_sha256"]
    magic = (out / "magic.log").read_text()
    assert re.search(r"^Total DRC errors found: 0$", magic, re.M)
    assert not re.search(r"(?i)I/O error|\(Error\):|abstract view;", magic)
    lvs = (out / "lvs_verified.log").read_text()
    assert "Circuits match uniquely." in lvs
    assert not re.search(r"(?i)property errors|do not match|black.box|placeholder", lvs)
    v6 = ref / TRIPLE / "physical"
    abstract = load_module("update_lef", v6 / "update_lef.py")
    abstract.ORIG = v6 / "macro_v6/sram_4x8.gds"
    abstract.LEF = v6 / "macro_v6/sram_4x8.lef"
    abstract.main(out)
    # Original directions and pin contents are retained verbatim.
    old_pins = abstract.LEF.read_text().split("  OBS\n")[0]
    new_pins = (out / "sram_4x8.lef").read_text().split("  OBS\n")[0]
    assert old_pins == new_pins and re.search(r"SIZE 540(?:\.0+)? BY 380(?:\.0+)?", new_pins)
    artifacts = ("sram_4x8.gds", "sram_4x8.lef", "integrated_flat.mag", "macro_reference.spice",
                 "layout_mos.spice", "reference_mos.spice", "macro_extracted.spice", "magic.log",
                 "lvs_verified.log", "merge.json", "lef_delta.json")
    write(out / "results.json", {
        "status": "PASS_GEOMETRY_LVS",
        "mos": 1845,
        "drc": 0,
        "lvs": "UNIQUE_MATCH",
        "count_strongarm": 8,
        "scope": "Uniform StrongARM macro, experimental geometry. Electrical validation pending.",
        "artifacts": {name: sha(out / name) for name in artifacts},
    })


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="action", required=True)
    assembly = sub.add_parser("assemble")
    assembly.add_argument("reference", type=Path)
    assembly.add_argument("fabric", type=Path)
    assembly.add_argument("out", type=Path)
    norm = sub.add_parser("normalize")
    norm.add_argument("folder", type=Path)
    norm.add_argument("kind", choices=("fabric", "macro"))
    sealing = sub.add_parser("seal")
    sealing.add_argument("reference", type=Path)
    sealing.add_argument("out", type=Path)
    args = parser.parse_args()
    if args.action == "assemble":
        assemble(args.reference, args.fabric, args.out)
    if args.action == "normalize":
        normalize(args.folder, args.kind)
    if args.action == "seal":
        seal(args.reference, args.out)
