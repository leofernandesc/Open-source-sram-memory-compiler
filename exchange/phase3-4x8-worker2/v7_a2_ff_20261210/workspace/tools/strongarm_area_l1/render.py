"""Render the integrated GDS and the StrongARM row with SKY130 layer colors."""
import argparse
from pathlib import Path

import klayout.db as db
from klayout import lay

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("gds", type=Path)
parser.add_argument("output", type=Path)
args = parser.parse_args()
args.output.mkdir(parents=True, exist_ok=True)
view = lay.LayoutView()
view.load_layout(str(args.gds), True)
view.load_layer_props("/opt/pdks/sky130A/libs.tech/klayout/tech/sky130A.lyp", False)
view.max_hier()
view.zoom_fit()
view.save_image(str(args.output / "macro.png"), 1500, 1050)
view.zoom_box(db.DBox(200, 115, 452, 190))
view.save_image(str(args.output / "strongarm.png"), 1500, 500)
