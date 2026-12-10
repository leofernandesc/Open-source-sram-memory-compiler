"""Generate the public abstract and seal the DRC/LVS and RC receipts."""
import argparse
import math
from pathlib import Path
import re

import klayout.db as db

from compact import BASE, MATRIX_SHIFT, TOP, gds_region
from prepare_uniform import read, sha, write


def clean_lvs(path):
    log = path.read_text()
    assert "Circuits match uniquely." in log, path
    assert not re.search(r"(?i)property errors|do not match|black.box|placeholder", log), path


def rect(values):
    return "        RECT " + " ".join(f"{value/1000:.3f}" for value in values) + " ;"


def abstract(folder, receipt):
    baseline = (BASE / "macro_r05/sram_4x8.lef").read_text().split("  OBS\n")[0]
    width, height = receipt["outline_um"]
    header = re.sub(r"(?m)^  SIZE .*?;", f"  SIZE {width:.3f} BY {height:.3f} ;", baseline)

    for rail, boxes in receipt["power_ports_nm"].items():
        start = re.search(rf"(?ms)^  PIN {rail}\n.*?(?=    PORT\n)", header)
        end = header.index(f"  END {rail}\n", start.end())
        ports = "".join(f"    PORT\n      LAYER met5 ;\n{rect(b)}\n    END\n" for b in sorted(boxes))
        header = header[:start.end()] + ports + header[end:]

    access = {}
    for layer, values in re.findall(r"LAYER (\w+) ;\n\s+RECT ([\d. ]+) ;", header):
        coords = [round(float(value)*1000) for value in values.split()]
        access.setdefault(layer, db.Region()).insert(db.Box(*coords))
    layout = db.Layout()
    layout.read(str(folder / "sram_4x8.gds"))
    top = layout.cell(TOP)
    outline = db.Box(0,0,width*1000,height*1000)
    obstructions = []
    for layer, number in (("nwell",64), ("li1",67), ("met1",68), ("met2",69),
                          ("met3",70), ("met4",71), ("met5",72)):
        metal = gds_region(layout, top, number)
        pins = access.get(layer, db.Region()).merged()
        assert (pins-metal).is_empty(), layer
        windows = pins.sized(280) if layer == "met2" else pins
        blockages = db.Region(metal.bbox()) - windows
        assert (blockages & pins).is_empty()
        assert (metal - blockages - windows).is_empty()
        obstructions.append(f"      LAYER {layer} ;")
        for polygon in blockages.decompose_trapezoids_to_region().each():
            assert polygon.is_box(), (layer,polygon)
            box = polygon.bbox()
            assert outline.contains(box.p1) and outline.contains(box.p2), box
            obstructions.append(rect((box.left, box.bottom, box.right, box.top)))

    lef = folder / "sram_4x8.lef"
    lef.write_text(header + "  OBS\n" + "\n".join(obstructions) + f"\n  END\nEND {TOP}\nEND LIBRARY\n")
    write(folder / "lef_delta.json", {
        "outline_um": [width,height], "pins_total": 16,
        "signal_access": "Original 14 signal pins and their rectangles are unchanged.",
        "power_access": receipt["power_ports_nm"], "lef_sha256": sha(lef),
    })


def geometry(folder):
    receipt = read(folder / "merge.json")
    gds = folder / "sram_4x8.gds"
    assert sha(gds) == receipt["candidate_gds_sha256"]
    magic = (folder / "magic.log").read_text()
    assert re.search(r"^Total DRC errors found: 0$", magic, re.M)
    assert not re.search(r"I/O error|\(Error\):|abstract view;", magic, re.I)
    clean_lvs(folder / "lvs_verified.log")
    abstract(folder, receipt)
    artifacts = ("sram_4x8.gds", "sram_4x8.lef", "integrated_flat.mag", "macro_reference.spice",
                 "layout_mos.spice", "reference_mos.spice", "macro_extracted.spice", "magic.log",
                 "lvs_verified.log", "merge.json", "lef_delta.json")
    write(folder / "results.json", {
        "status": "PASS_GEOMETRY_LVS", "mos": 1845, "drc": 0,
        "lvs": "UNIQUE_MATCH", "outline_um": receipt["outline_um"],
        "artifacts": {name: sha(folder / name) for name in artifacts},
    })


def compare(ref, output, geometry_path):
    from audit_pex import imports, measure

    baseline_dir = (BASE / "pex_verified").resolve()
    results = read(geometry_path / "results.json")
    clean_lvs(output / "dc_lvs.log")
    manifest = read(output / "manifest.json")
    assert manifest["status"] == "PENDING_DC_LVS"
    assert manifest["gds_sha256"] == results["artifacts"]["sram_4x8.gds"]
    helpers = imports(ref)
    old = read(baseline_dir / "parasites.json")["uniform"]
    assert old["pex_sha256"] == sha(baseline_dir / "extracted_rc.spice")
    if results["outline_um"] == [480, 270]:
        physical_map = helpers[0]

        class CompactPhysicalMap(physical_map):
            def known(self, name):
                # These two historical storage probes use anonymous
                # coordinate labels in the translated 6T matrix.
                if name in ("rc6960", "rc6955"):
                    source = self.inverse[name]
                    match = re.fullmatch(r"a_(\d+)_(\d+)#", source)
                    assert match, (name, source)
                    x, y = map(int, match.groups())
                    assert 43000 <= x <= 70600 and 43000 <= y <= 54200
                    return self.search(f"a_{x}_{y-MATRIX_SHIFT}#")
                return super().known(name)

        helpers = (CompactPhysicalMap, *helpers[1:])
    new, probes = measure(output, True, helpers)
    def supply_anchors(directory):
        text = (directory / "phase3_rc_flat.res.ext").read_text()
        return {rail: [float(x)*.005, float(y)*.005]
                for rail, x, y in re.findall(r'^rnode "(VDD|VSS)" \S+ \S+ (\S+) (\S+)', text, re.M)}

    anchors = supply_anchors(output)
    assert set(anchors) == {"VDD", "VSS"}
    assert anchors == supply_anchors(baseline_dir), anchors

    methods = "Explicit extracted R/C. Incident C counts each capacitor between a net and all other nets once. Supply effective resistance is the diagonal of the reduced R-only transfer matrix from the public rail node to each StrongARM supply probe. Shortest path sums are separately available in parasites.json."
    columns = {}
    keys = ("bl_incident_ff", "blb_incident_ff", "bl_minus_blb_ff",
            "vdd_effective_dc_ohm", "vss_effective_dc_ohm",
            "vdd_to_local_R_path_ohm", "vss_to_local_R_path_ohm")
    for bit, column in new["columns"].items():
        prior = old["columns"][str(bit)]
        columns[bit] = {key: [prior[key], column[key], column[key]-prior[key]] for key in keys}

    area = math.prod(results["outline_um"])
    write(output / "comparison.json", {
        "method": methods, "values_per_metric": ["macro_r05", "candidate", "candidate_minus_macro_r05"],
        "area_um2": [205200, area, area-205200], "mos": [1845, results["mos"], results["mos"]-1845],
        "sclk_incident_ff": [old["sclk_incident_ff"], new["sclk_incident_ff"],
                             new["sclk_incident_ff"]-old["sclk_incident_ff"]],
        "power_anchor_um": anchors, "lanes": columns,
    })
    write(output / "parasites.json", {"method": methods, "macro_r05": old, "candidate": new})
    write(output / "physical_probes.json", probes)
    manifest.update(status="PASS_RC_STRUCTURE_DC_LVS", electrical_qualification="NOT_CHARACTERIZED",
                    artifacts={p.name: sha(p) for p in sorted(output.iterdir())
                               if p.is_file() and p.name != "manifest.json"})
    write(output / "manifest.json", manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("geometry", type=Path)
    parser.add_argument("--pex", type=Path)
    parser.add_argument("--reference", type=Path, default=Path("/ref"))
    args = parser.parse_args()
    if args.pex:
        compare(args.reference.resolve(), args.pex.resolve(), args.geometry.resolve())
    else:
        geometry(args.geometry)
