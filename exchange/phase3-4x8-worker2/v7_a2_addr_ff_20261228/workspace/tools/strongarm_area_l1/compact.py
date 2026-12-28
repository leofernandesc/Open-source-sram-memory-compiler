"""Build Level 1 geometry from the sealed macro_r05 and its fabric recipe."""
import argparse
from collections import Counter
from pathlib import Path
import re
import shutil
import sys

import klayout.db as db

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "strongarm_uniform_physical"))
from prepare_uniform import load_module, route_column, sha, write, TRIPLE
from verify import LEAF, ORIGIN, TOP

BASE = Path("build/phase3/strongarm_uniform_physical_20261202")
IDENTITY = {
    "macro_r05/sram_4x8.gds": "05196357a3e19f8f5548a06e2d7e16b5081f6e7a776c839a6e6891af512eb91f",
    "macro_r05/sram_4x8.lef": "c4361617edb9ae967985d4c16883d6791bd00bc5fdb98f46e19a7adff3d38814",
    "pex_verified/extracted_rc.spice": "431dc268ed230373408c6b5ebfb950fec9657267b42d46e1bd90f58a6c01e36a",
}


def check_baseline():
    for name, expected in IDENTITY.items():
        assert sha(BASE / name) == expected, name


MATRIX_SHIFT = 600
WL_SHIFTS = (0, 1100, 2400, 3800)
ROW_RAIL_SHIFTS = (0, 1100, 3400, 5100)


def compact_upper_fabric(lines):
    """Translate device rows and re-stitch their existing metal tracks."""
    edits = {}

    def change(old, new):
        assert old not in edits
        edits[old] = new

    for row, shift in enumerate(WL_SHIFTS):
        dy = 5000 * row
        rail_shift = ROW_RAIL_SHIFTS[row]
        mat_y = 36000 + 2800 * row
        for col in range(8):
            x = 3450 * col
            change(f"getcell bitcell_6t child 0 0 parent {x} {mat_y}",
                   f"getcell bitcell_6t child 0 0 parent {x} {mat_y-MATRIX_SHIFT}")
        x = -1800 + 400*row
        before_rail = 36800+dy
        rail = before_rail-rail_shift
        before_wl = 36450+2800*row
        wl = before_wl-MATRIX_SHIFT
        for old, new in (
            (f"getcell wl_driver child 0 0 parent -7000 {35600+dy}",
             f"getcell wl_driver child 0 0 parent -7000 {35600+dy-shift}"),
            (f"promote34 -5200 {35300+dy}", f"promote34 -5200 {35300+dy-shift}"),
            (f"promote34 -4600 {32000+dy}", f"promote34 -4600 {32000+dy-shift}"),
            (f"promote34 -7230 {33400+dy}", f"promote34 -7230 {33400+dy-shift}"),
            (f"rect metal4 -7278 {33400+dy} -7182 {before_rail}",
             f"rect metal4 -7278 {33400+dy-shift} -7182 {rail}"),
            (f"via45 -7230 {before_rail}", f"via45 -7230 {rail}"),
            (f"rect metal5 -7410 {before_rail-200} {x+180} {before_rail+200}",
             f"rect metal5 -7410 {rail-200} {x+180} {rail+200}"),
            (f"via45 {x} {before_rail}", f"via45 {x} {rail}"),
            (f"rect metal4 {x-48} {before_wl} {x+48} {before_rail}",
             f"rect metal4 {x-48} {wl} {x+48} {rail}"),
            (f"promote34 {x} {before_wl}", f"promote34 {x} {wl}"),
            (f"rect metal3 {x-48} {before_wl-48} 100 {before_wl+48}",
             f"rect metal3 {x-48} {wl-48} 100 {wl+48}"),
            (f"promote34 -6000 {35100+dy}", f"promote34 -6000 {35100+dy-shift}"),
            (f"rect metal4 -6120 {35020+dy} -5880 {35180+dy}",
             f"rect metal4 -6120 {35020+dy-shift} -5880 {35180+dy-shift}"),
            (f"pin ROW{row} {33+row} -6000 {35100+dy}",
             f"pin ROW{row} {33+row} -6000 {35100+dy-shift}"),
        ):
            assert old in lines, old
            change(old, new)

    for line in lines:
        fields = line.split()
        if not fields or line[0].isspace():
            continue
        if fields[0] == "promote34" and 33200 <= int(fields[2]) <= 35900 and int(fields[1]) > 0:
            fields[2] = str(int(fields[2])-MATRIX_SHIFT)
        elif fields[0] == "rect" and fields[1] in ("metal3", "metal4") and int(fields[2]) > 0:
            for i in (3, 5):
                y = int(fields[i])
                if 33152 <= y <= 36000 or y == 47200:
                    fields[i] = str(y-MATRIX_SHIFT)
                elif 47940 <= y <= 48060:
                    fields[i] = str(y-1260)
                elif 48540 <= y <= 48660:
                    fields[i] = str(y-1740)
        else:
            continue
        if " ".join(fields) != line:
            assert line not in edits
            edits[line] = " ".join(fields)
    for line in lines:
        if line.startswith("rect metal4 -5248 31500 -5152 "):
            edits[line] = "rect metal4 -5248 31500 -5152 46548"
    return [edits.get(line, line) for line in lines]


def move_row_routes(layout, top):
    """Lower the four ROW ports and their existing top-level route elbows."""
    for shift, (x_left, y_lower, y_elbow, x_right, y_port) in zip(
        WL_SHIFTS, ((75900, 185980, 209780, 181700, 210500),
                    (71300, 184620, 237660, 184460, 235500),
                    (127420, 224060, 259420, 184460, 260500),
                    (99820, 196180, 284580, 184460, 285500)),
    ):
        if shift == 0:
            continue
        delta = shift * 5
        for number, dtype in ((70,20),(70,44),(71,20)):
            shapes = top.shapes(layout.find_layer(number,dtype))
            for shape in list(shapes.each_overlapping(db.Box(x_left-400,y_elbow-400,185000,y_elbow+1500))):
                box = shape.bbox()
                assert shape.is_box(), str(shape)
                if number == 70 and y_elbow-170 <= box.bottom <= box.top <= y_elbow+170:
                    if x_left-400 <= box.left and box.right <= x_right+400:
                        shape.box = box.moved(0,-delta)
                elif number == 71:
                    if box.left >= x_left-200 and box.right <= x_left+200:
                        if box.bottom > y_elbow-200:
                            shape.box = box.moved(0,-delta)
                        elif y_lower-300 <= box.bottom <= y_lower and abs(box.top-y_elbow) <= 200:
                            shape.box = db.Box(box.left,box.bottom,box.right,box.top-delta)
                    elif box.left >= x_right-200 and box.right <= 184660:
                        if box.bottom >= min(y_elbow,y_port)-250 and box.top <= max(y_elbow,y_port)+250:
                            shape.box = box.moved(0,-delta)

def stage(ref, out, row, precharge, write_shift, width):
    source = BASE / "fabric_r05"
    out.mkdir(parents=True)
    for path in source.glob("*.mag"):
        if path.name not in ("fabric_hier.mag", "leaf_fabric.mag"):
            shutil.copyfile(path, out / path.name)
    for name in ("fabric_reference.spice", "macro_reference.spice"):
        shutil.copyfile(source / name, out / name)
    tcl = (source / "fabric.tcl").read_text()
    if row == "single":
        plan = load_module("plan_fabric", ref / TRIPLE / "physical/plan_fabric.py")
        original = dict(zip((3, 6, 7, 0, 1, 2, 4, 5), list(re.finditer(r"^getcell strongarm_tt_v0 .*?(?=^getcell strongarm_tt_v0 |^save fabric_hier)", tcl, re.M | re.S))))
        for bit in range(8):
            commands, _ = route_column(plan, bit, core_offset=-1600,
                                       stagger_override=False,
                                       clock_track={0: -1552, 3: 16760}.get(bit))
            if bit == 5:
                commands.append("rect metal3 30106 20935 30234 21055")
            tcl = tcl.replace(original[bit][0], "\n".join(commands) + "\n", 1)
        tcl = tcl.replace("rect metal5 -410 23300 42180 23700", "rect metal5 -1732 23300 42180 23700")
    # Route the two former roof rails onto the reduced mesh. Their supply
    # labels remain on the original columns, now at the reconstructed rail.
    vdd_y, vss_y = (49576, 45800) if width == 500 else (44136, 45800)
    lines = tcl.splitlines()
    for old, new in ((55000, vdd_y), (56500, vss_y)):
        edits = {str(old): str(new)}
        for delta in (-200, -80, 80, 140, 200):
            edits[str(old+delta)] = str(new+delta)
        lines = [" ".join(edits.get(field, field) for field in line.split())
                 if line.startswith(("via45 ", "rect metal4 ", "rect metal5 ", "pin ")) else line
                 for line in lines]
    if width == 500:
        index = lines.index("rect metal4 -5248 31500 -5152 49716")
        lines[index] = "rect metal4 -5248 31500 -5152 50348"
        # Retain the highest digital-to-fabric ROW tap at 285.5 µm.
        edits = {str(y): str(y-1200) for y in (51600, 51800, 52000)}
        lines = [" ".join(edits.get(field, field) for field in line.split())
                 if line.startswith(("via45 ", "rect metal4 ", "rect metal5 ")) else line
                 for line in lines]

    for bit in range(8):
        x = bit * 6000
        updates = {}
        if precharge:
            updates[f"getcell precharge child 0 0 parent {x} 30000"] = f"getcell precharge child 0 0 parent {x} {30000+precharge}"
            for dx, y in ((1800, 29700), (2400, 28150), (600, 28500), (1200, 28350)):
                updates[f"promote34 {x+dx} {y}"] = f"promote34 {x+dx} {y+precharge}"
            updates[f"promote34 {x-230} 29500"] = f"promote34 {x-230} {29500+precharge}"
            updates[f"rect metal4 {x-278} 29500 {x-182} 30500"] = f"rect metal4 {x-370} {min(30500,29500+precharge)} {x-90} {max(30640,29500+precharge)}"
        if write_shift:
            updates[f"getcell write_driver child 0 0 parent {x} 15000"] = f"getcell write_driver child 0 0 parent {x} {15000+write_shift}"
            for dx, y in ((1800,14700), (2400,9300), (600,12700), (1200,12550)):
                updates[f"promote34 {x+dx} {y}"] = f"promote34 {x+dx} {y+write_shift}"
            for dx, y in ((4000,12850), (3600,13000),(-230,13300)):
                updates[f"promote34 {x+dx} {y}"] = (
                    f"promote34 {x+dx} {y+write_shift}\n"
                    f"rect metal4 {x+dx-48} {y} {x+dx+48} {y+write_shift}"
                )
        for original, revised in updates.items():
            assert lines.count(original) == 1, original
            lines[lines.index(original)] = revised
    if width == 480:
        lines = compact_upper_fabric(lines)
    for index, line in enumerate(lines):
        if line.startswith("rect "):
            command, layer, x0, y0, x1, y1 = line.split()
            if int(y0) > int(y1):
                lines[index] = f"{command} {layer} {x0} {y1} {x1} {y0}"
    (out / "fabric.tcl").write_text("\n".join(lines) + "\n")


def gds_region(layout, cell, number, dtype=20):
    index = layout.find_layer(number, dtype)
    return db.Region(cell.begin_shapes_rec(index)).merged() if index is not None else db.Region()


def assemble(ref, fabric, out, width, height):
    check_baseline()
    assert (width, height) in ((500, 290), (480, 270)), (width, height)
    legacy = load_module("merge_macro", ref / TRIPLE / "physical/merge_macro.py")
    baseline = BASE / "macro_r05"
    layout = legacy.loads(baseline / "sram_4x8.gds")
    top, leaf = layout.cell(TOP), layout.cell(LEAF)
    outline = db.Box(0, 0, width*1000, height*1000)
    boundary = layout.find_layer(235, 4)
    top.shapes(boundary).clear()
    top.shapes(boundary).insert(outline)

    # Re-terminate the inherited pitch and row grid at complete SKY130 sites.
    # M5 bars are retained only with their full width and attached via rows.
    east_margin = 10000 if width == 500 else 6500
    x_end = 10120 + ((width*1000-east_margin-10120)//460)*460
    y_end = 10640 + ((height*1000-2500-10640)//2720)*2720
    removed = Counter()
    for inst in list(top.each_inst()):
        if inst.cell_index == leaf.cell_index():
            continue
        box = inst.bbox()
        if box.right <= x_end and box.top <= y_end+480:
            continue
        master = inst.cell.name
        assert master.split("__")[-1].startswith(("fill_", "tapvpwrvgnd_")), (master, box)
        removed[master] += 1
        inst.delete()

    # Trim only top-level grid geometry. Signal ports and all fabric shapes
    # are kept out of this operation.
    grid = db.Box(0, 0, x_end, y_end+480)
    if width == 480:
        move_row_routes(layout, top)
    edits = Counter()
    for index in layout.layer_indexes():
        number, dtype = legacy.layer_key(layout.get_info(index))
        if (number, dtype) == (235, 4):
            continue
        for shape in list(top.shapes(index).each()):
            box = shape.bbox()
            if grid.contains(box.p1) and grid.contains(box.p2):
                continue
            if shape.is_text():
                assert (number, dtype) == (72, 5), (number, dtype, str(shape))
                shape.delete()
            elif (number, dtype) in ((68,20), (71,20), (72,20), (72,16)):
                assert shape.is_box(), (number, dtype, str(shape))
                clipped = box & grid
                if clipped.empty() or clipped.area() == 0 or (number == 72 and clipped.height() != box.height()):
                    shape.delete()
                else:
                    shape.box = clipped
            else:
                assert (number, dtype) in ((68,44),(69,20),(69,44),(70,20),(70,44),(71,44)), (number, dtype, str(shape))
                shape.delete()
            edits[f"{number}/{dtype}"] += 1

    # Label any retained supply rectangles whose original label was outside.
    # Ports and labels both stay in the reduced top-level M5 painting.
    source_layout = legacy.loads(baseline / "sram_4x8.gds")
    power = {}
    label_layer = layout.find_layer(72, 5)
    pins = layout.find_layer(72, 16)
    source_top = source_layout.cell(TOP)
    old_labels = [s.text for s in source_top.shapes(source_layout.find_layer(72, 5)).each()]
    for shape in top.shapes(pins).each():
        box = shape.bbox()
        location = box.center()
        old = [t for t in old_labels if t.y == location.y]
        assert old and len({t.string for t in old}) == 1, (box, old)
        name = old[0].string
        power.setdefault(name, []).append([box.left, box.bottom, box.right, box.top])
        if not any(t.string == name and box.contains(t.trans.disp)
                   for t in (s.text for s in top.shapes(label_layer).each())):
            top.shapes(label_layer).insert(db.Text(name, db.Trans(location.to_v())))

    if fabric is not None:
        y = 264000
        left, right = 105110, 430790
        top.shapes(layout.find_layer(72, 20)).insert(db.Box(left-800, y-1000, right+800, y+1000))
        for x in (left, right):
            top.shapes(layout.find_layer(71, 20)).insert(db.Box(x-800, y-1000, x+800, y+1000))
            top.shapes(layout.find_layer(71, 44)).insert(db.Box(x-400, y-400, x+400, y+400))
    leaf.shapes(boundary).clear()
    if fabric is not None:
        for index in layout.layer_indexes():
            leaf.shapes(index).clear()
        fresh = legacy.loads(fabric / "leaf_fabric.gds")
        for (number, dtype), shape in legacy.normalized_fabric(fresh, fresh.cell(LEAF)):
            leaf.shapes(layout.layer(number, dtype)).insert(shape)
        # Transform only the geometry just inserted, in the existing leaf coordinate system.
        leaf.transform(ORIGIN)

    for index in layout.layer_indexes():
        bbox = top.bbox(index)
        assert bbox.empty() or (outline.contains(bbox.p1) and outline.contains(bbox.p2)), (layout.get_info(index), bbox)
    assert top.bbox() == outline
    out.mkdir(parents=True)
    gds = out / "sram_4x8.gds"
    layout.write(str(gds))
    for name in ("macro_reference.spice", "verify.tcl"):
        shutil.copyfile(baseline / name, out / name)
    write(out / "merge.json", {"baseline": IDENTITY, "candidate_gds_sha256": sha(gds),
                "outline_um": [width, height], "grid_end_nm": [x_end, y_end],
                "retired_fill_tap_instances": removed, "grid_shapes_edited_by_layer": edits,
                "power_ports_nm": power, "fabric": str(fabric) if fabric else "macro_r05"})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference", type=Path)
    sub = parser.add_subparsers(dest="command", required=True)
    staging = sub.add_parser("stage")
    staging.add_argument("out", type=Path)
    staging.add_argument("--row", choices=("single", "staggered"), default="staggered")
    staging.add_argument("--width", type=int, choices=(500, 480), default=500)
    staging.add_argument("--precharge", type=int, default=700)
    staging.add_argument("--write-shift", type=int, default=0)
    assembly = sub.add_parser("assemble")
    assembly.add_argument("out", type=Path)
    assembly.add_argument("width", type=int)
    assembly.add_argument("height", type=int)
    assembly.add_argument("--fabric", type=Path)
    args = parser.parse_args()
    if args.command == "stage":
        check_baseline()
        stage(args.reference, args.out, args.row, args.precharge, args.write_shift, args.width)
    else:
        assemble(args.reference, args.fabric, args.out, args.width, args.height)
