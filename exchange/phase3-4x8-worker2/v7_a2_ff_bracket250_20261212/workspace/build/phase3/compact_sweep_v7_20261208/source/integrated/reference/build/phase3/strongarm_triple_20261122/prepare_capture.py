#!/usr/bin/env python3
"""Stage A: make an isolated instrumented copy of the sealed C250 bench."""
import difflib
import hashlib
import json
from pathlib import Path
import re
import shutil

ROOT = Path(__file__).resolve().parent
SOURCE = Path("build/phase3/data3_tt_20261120")
PLAN = Path("build/phase3/sclk_temporal_reference_20261121/capture_plan.json")
PEX = Path("build/phase3/danilo_ss_ff2_spaced_pex_sealed/extracted_rc.spice")


def digest(path):
    with path.open("rb") as file:
        value = hashlib.sha256()
        for block in iter(lambda: file.read(1024 * 1024), b""):
            value.update(block)
        return value.hexdigest()


def main():
    capture = ROOT / "A_capture"
    capture.mkdir()
    prior = json.loads((SOURCE / "preflight.json").read_text())
    plan = json.loads(PLAN.read_text())
    assert digest(PEX) == prior["pex_sha256"]
    for filename, expected in prior["artifacts"].items():
        assert digest(SOURCE / filename) == expected, filename
        shutil.copyfile(SOURCE / filename, capture / filename)
    cards = {line.split()[0]: line.split()[1:] for line in (capture / "binding.spice").read_text().splitlines()
             if line and line[0] in "XRC"}
    assert cards["X658"][1] == cards["X1274"][1] == "rc8464"
    assert cards["X1160"][1] == "rc6252" and cards["X241"][1] == "rc6253"
    assert {cards[i][1] for i in ("X541", "X614", "X632", "X881", "X1455", "X1522", "X1542", "X1664")} == {"rc7285"}
    assert cards["C131"][:3] == ["rc8562", "rc8467", "7.54814f"] and cards["R87"][:3] == ["rc8562", "rc8571", "6.46438"]
    path = capture / "bench.spice"
    old = path.read_text()
    assert re.search(r"^XDUT .* sram_4x8_wrapper$", old, re.M)
    assert re.search(r"^tran 10p 250n 0 25p$", old, re.M)
    appendix = " " + " ".join(plan["save_additive_only"])
    edited = []
    changes = []
    for line in old.splitlines(keepends=True):
        if line.startswith((".save ", "wrdata waveform.dat ")):
            assert all(p not in line for p in plan["save_additive_only"])
            changes.append(line.split()[0])
            line = line.rstrip("\n") + appendix + "\n"
        edited.append(line)
    new = "".join(edited)
    assert changes == [".save", "wrdata"] and new.replace(appendix, "") == old
    path.write_text(new)
    diff = difflib.unified_diff(old.splitlines(keepends=True), new.splitlines(keepends=True),
                               fromfile=str(SOURCE / "bench.spice"), tofile="A_capture/bench.spice")
    (capture / "instrumentation.diff").write_text("".join(diff))
    out = {"gate": "READY", "conditions": prior["conditions"], "intervention": changes,
           "source_pex_sha256": digest(PEX), "source_deck_hashes": prior["artifacts"],
           "outputs": {filename: digest(capture / filename) for filename in prior["artifacts"]},
           "new_probes": plan["save_additive_only"], "policy": "250 ns normal completion"}
    (capture / "preflight.json").write_text(json.dumps(out, indent=2)+"\n")


if __name__ == "__main__":
    main()
