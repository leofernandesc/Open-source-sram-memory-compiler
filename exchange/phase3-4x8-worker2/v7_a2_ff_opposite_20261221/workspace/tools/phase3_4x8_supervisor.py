import hashlib
import json
from pathlib import Path
V7 = Path(__file__).resolve().parents[1]
V7_BATCH = V7 / 'build/phase3/compact_sweep_v7_20261208'
V7_PEX_SHA = 'ecafcaf4c4d48e28811e95988f4ba6e9638e6c3c9340f49c01963336b2b481e9'
def read(path):
    return json.loads(path.read_text())
def sha(path):
    with path.open('rb') as stream:
        return hashlib.file_digest(stream, 'sha256').hexdigest()
def require(condition, message):
    if not condition:
        raise RuntimeError(message)
def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False) + '\n')
