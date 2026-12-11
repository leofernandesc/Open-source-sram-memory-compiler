"""Check link, arc count, active condition and numeric max paths in OpenSTA logs."""
import argparse
import json
import math
from pathlib import Path
import re

from build import CORNERS, require


def verify(root):
    metrics = json.loads((root/'audit.json').read_text())
    for corner in CORNERS:
        log = (root/f'opensta_{corner.lower()}.log').read_text()
        require(not re.search(r'(?im)^\s*(Error|Warning):', log), corner)
        pins = set(re.findall(r'^INTERFACE_OK (.+)$',log,re.M))
        expected = {'CLK','CSb','OEb','WEb','ADDR[0]','ADDR[1]',*(f'DATA[{j}]' for j in range(8))}
        require(pins==expected, corner)
        bits = metrics['corners'][corner]['emitted']
        edges = set(re.findall(r'^CLK -> DATA\[(\d+)\] driver Reg Clk to Q$',log,re.M))
        require(edges==set(bits), corner)
        if bits:
            require(log.count('Condition: (!CSb*!OEb)*WEb')==len(bits), corner)
            require(log.count('(falling edge-triggered flip-flop')==len(bits), corner)
            paths = re.findall(r'^\s+([.\d]+)\s+[.\d]+\s+[v\^] U/DATA\[(\d+)\]',log,re.M)
            require({b for _,b in paths}==set(bits), corner)
            for v,b in paths:
                expected = max(bits[b][f'cell_{edge}']['value'] for edge in ('rise','fall'))*1e9
                require(math.isclose(float(v),expected,abs_tol=5.01e-6), (corner,b,v,expected))
        else:
            require('No paths found.' in log, corner)
        print(f'{corner}: link PASS, {len(pins)} sinais funcionais, {len(edges)} arcos de descida')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('root',type=Path)
    verify(parser.parse_args().root)
