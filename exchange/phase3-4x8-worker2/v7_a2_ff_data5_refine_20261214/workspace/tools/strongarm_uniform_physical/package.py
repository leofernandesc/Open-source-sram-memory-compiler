"""Package verified geometry, RC and the source receipts without waveforms."""
import argparse
import hashlib
from pathlib import Path
from zipfile import ZIP_DEFLATED, ZipFile

from prepare_uniform import TRIPLE, read, sha

ROOT = Path(__file__).resolve().parents[2]
REPORT = Path("docs/phase3_oito_strongarm_fisico_20261202.md")
CODE = Path("tools/strongarm_uniform_physical")


def package(ref, run, archive):
    files = {str(REPORT): ROOT / REPORT}
    for script in sorted((ROOT / CODE).glob("*.py")):
        files[str(script.relative_to(ROOT))] = script
    for path in sorted(run.iterdir()):
        if path.is_file() and path.suffix in (".md", ".txt", ".json", ".log", ".sha256"):
            files[str(path.relative_to(ROOT))] = path
    for name in ("fabric_r05", "macro_r05", "pex_raw", "pex_canonical", "pex_conserved", "pex_verified"):
        for path in sorted((run / name).iterdir()):
            if path.is_file() and path.name != "phase3_rc_flat.mag":
                files[str(path.relative_to(ROOT))] = path
    for name in ("fabric_r01", "fabric_r02", "fabric_r03", "fabric_r04"):
        for item in ("fabric.tcl", "magic.log"):
            path = run / name / item
            files[str(path.relative_to(ROOT))] = path
    for path in sorted((run / "replay_source").iterdir()):
        if path.is_file() and path.suffix in (".json", ".txt"):
            files[str(path.relative_to(ROOT))] = path
    preflight = read(run / "replay_source/preflight.json")
    refs = preflight["reference_sha256"]
    for line in (run / "reference_code.sha256").read_text().splitlines():
        digest, path = line.split("  ", 1)
        refs[path] = digest
    for relative, expected in refs.items():
        path = ref / relative
        assert sha(path) == expected, path
        files[f"references/{relative}"] = path
    for relative in (TRIPLE / "manifest.json", TRIPLE / "physical/pex_verified/phase3_rc_flat.ext",
          TRIPLE / "physical/pex_verified/phase3_rc_flat.res.ext",
          Path("build/phase3/strongarm_isolated_and_native_ff_20261122/manifest.json"),
          Path("build/phase3/danilo_ss_ff2_spaced_pex_sealed/extracted_rc.spice")):
        files[f"references/{relative}"] = ref / relative
    for source in preflight["virtual"].values():
        path = ROOT / source["file"]
        assert sha(path) == source["sha256"]
        files[source["file"]] = path

    hashes = {name: sha(path) for name, path in sorted(files.items())}
    with ZipFile(archive, "x", compression=ZIP_DEFLATED, compresslevel=6) as z:
        for name, path in sorted(files.items()):
            z.write(path, name)
        z.writestr("SHA256SUMS", "".join(f"{digest}  {name}\n" for name, digest in hashes.items()))
    with ZipFile(archive) as z:
        assert z.testzip() is None
        assert set(z.namelist()) == set(hashes) | {"SHA256SUMS"}
        assert all(hashlib.sha256(z.read(name)).hexdigest() == value for name, value in hashes.items())
    archive.with_suffix(".zip.sha256").write_text(f"{sha(archive)}  {archive.name}\n")
    print(f"{len(files)} files plus SHA256SUMS verified, {archive.stat().st_size} bytes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ref", type=Path)
    parser.add_argument("run", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    package(args.ref.resolve(), args.run.resolve(), args.archive)
