"""Draw measured instance boxes in integrated GDS coordinates."""
import argparse
from collections import Counter
import json
from pathlib import Path
import re

import klayout.db as db
from matplotlib import pyplot as plt
from matplotlib.patches import Patch, Rectangle

COLORS = {
    "bitcell_6t": ("Matriz 6T", "#148477"),
    "strongarm_tt_v0": ("StrongARM", "#d86035"),
    "precharge": ("Pré-carga", "#779f35"),
    "write_driver": ("Escrita", "#9460ab"),
    "wl_driver": ("Drivers WL", "#1594a4"),
    "row_decoder": ("Decoder", "#316fb7"),
    "sense_support": ("Buffers e taps dos senses", "#dea43d"),
    "phase": ("Cadeia de fase", "#494499"),
    "data": ("Captura, mux e DATA", "#af3e73"),
    "control": ("Controle e clocks", "#687e9a"),
}


def box_um(box):
    return [axis/1000 for axis in (box.left, box.bottom, box.right, box.top)]


def view(ax, macro_path, fabric_path, title):
    layout = db.Layout()
    layout.read(str(macro_path))
    assert layout.dbu == .001
    top = layout.top_cell()
    instance, = [inst for inst in top.each_inst() if inst.cell.name == "leaf_fabric"]
    assert instance.trans.rot == 0
    transform = db.Trans(135000, -45000) * instance.trans
    width, height = top.bbox().width()/1000, top.bbox().height()/1000
    ax.set_title(f"{title} · {width:g} × {height:g} µm", fontweight="bold", loc="left")
    ax.add_patch(Rectangle((0, 0), width, height, fill=False, linewidth=1.2, edgecolor="#24364a"))
    ax.set(xlim=(-5, 545), ylim=(-5, 385), xlabel="µm", ylabel="µm", aspect="equal")
    ax.grid(color="#dfe6ec", linewidth=.6)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    for label in ax.get_xticklabels()+ax.get_yticklabels():
        label.set_fontsize(8)
    counts = Counter()
    boxes = {}

    def draw(name, box):
        x, y, right, top_y = box_um(box)
        boxes.setdefault(name, []).append([x, y, right, top_y])
        counts[name] += 1
        style = "#fff" if name == "bitcell_6t" else "none"
        ax.add_patch(Rectangle((x, y), right-x, top_y-y, facecolor=COLORS[name][1],
                               edgecolor=style, linewidth=.5))

    physical = fabric_path.read_text()
    assert "magscale 1 2" in physical
    entries = re.findall(r"^use (\S+)\s+\S+[^\n]*\ntimestamp \d+\ntransform ([\d -]+)\nbox ([\d -]+)", physical, re.M)
    assert len(entries) == 93, len(entries)
    for name, placement, bounds in entries:
        a, b, x, d, e, y = map(int, placement.split())
        left, bottom, right, top_y = map(int, bounds.split())
        xs, ys = zip(*[(5*(a*i+b*j+x), 5*(d*i+e*j+y))
                       for i in (left, right) for j in (bottom, top_y)])
        box = db.Box(min(xs), min(ys), max(xs), max(ys)).transformed(transform)
        draw("sense_support" if name.startswith("sky130_fd_sc") else name, box)

    digital = {}
    fillers = Counter()
    for inst in top.each_inst():
        master = inst.cell.name.split("__")[-1]
        if master == "leaf_fabric":
            continue
        if master.startswith(("fill_", "tapvpwrvgnd_")):
            fillers[master] += 1
            continue
        label = str(inst.property(61))
        assert label not in digital, label
        digital[label] = {"master": master, "box_um": box_um(inst.bbox())}
        group = "control"
        if "phase_delay" in label:
            group = "phase"
        elif master.startswith(("dfxtp_", "mux2_", "ebufn_")):
            group = "data"
        draw(group, inst.bbox())
    return {"outline_um": [width,height], "counts": counts, "boxes_um": boxes,
            "fill_and_taps": fillers, "digital": digital}


parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("reference_gds", type=Path)
parser.add_argument("reference_mag", type=Path)
parser.add_argument("candidate_gds", type=Path)
parser.add_argument("candidate_mag", type=Path)
parser.add_argument("out", type=Path)
args = parser.parse_args()
figure, axes = plt.subplots(1,2, figsize=(12.8,5.7))
baseline = view(axes[0], args.reference_gds, args.reference_mag, "macro_r05")
candidate = view(axes[1], args.candidate_gds, args.candidate_mag,
                 "Candidato de nível 1")
figure.legend([Patch(color=color) for _,color in COLORS.values()],
              [label for label,_ in COLORS.values()], loc="lower center", ncol=5, frameon=False)
figure.subplots_adjust(bottom=.19, left=.06, right=.98, top=.9, wspace=.16)
args.out.mkdir(parents=True, exist_ok=True)
figure.savefig(args.out / "floorplan.png", dpi=180)
(args.out / "placement.json").write_text(json.dumps({
    "macro_r05": baseline, "candidate": candidate,
    "digital_placement_unchanged": baseline["digital"] == candidate["digital"],
}, ensure_ascii=False, indent=2)+"\n")
