#!/usr/bin/env python3
"""Build a partial, provisional B source inventory for the physical 4x8 nominal replays."""
import argparse
from collections import Counter
import json
from pathlib import Path

from phase3.qualification_b import digest
from phase3.qualification_b_sources import load_source
from phase3_replay_v6_integrated import PEX, GDS, BINDING


def inventory(root):
    root = root.resolve()
    identity = dict(gds_sha256=GDS, pex_sha256=PEX, binding_sha256=BINDING)
    points = {}
    for corner in ('TT', 'SS', 'FF'):
        conditions = dict(corner=corner, vdd_v=1.8, temp_c=27, period_ns=20,
                          duty_cycle=.5, slew_ps=50, load_ff=10)
        observations = []
        for kind in ('public', 'internal', 'ownership'):
            path = Path(f'build/phase3/p5_pvt_{kind}_audit_validation_20261205/{corner}.json')
            source = dict(kind=kind, report=dict(path=str(path), sha256=digest(root/path)),
                          run=f'build/phase3/integrated_v6_idle_247p5/{corner}')
            decoded = load_source(root, source, identity, conditions)
            observations.extend(dict(gate=gate, item=item, source=source, **value)
                                for (gate, item), value in sorted(decoded.items()))
        quiet_path = Path('build/phase3/p5_quiet_power_reaudit_20261128.json')
        quiet_report = json.loads((root/quiet_path).read_text())
        quiet_rows = [row for row in quiet_report['results'] if row['corner'] == corner]
        assert len(quiet_rows) == 2 and {row['mode'] for row in quiet_rows} == {'idle','static'}
        for row in quiet_rows:
            source = dict(kind='quiet', report=dict(path=str(quiet_path), sha256=digest(root/quiet_path)),
                          run=str(Path(row['receipt']).parent))
            decoded = load_source(root, source, identity, conditions)
            observations.extend(dict(gate=gate, item=item, source=source, **value)
                                for (gate, item), value in sorted(decoded.items()))
        assert len({(o['gate'],o['item']) for o in observations}) == len(observations)
        counts = {gate:dict(Counter(o['status'] for o in observations if o['gate']==gate))
                  for gate in sorted({o['gate'] for o in observations})}
        points[corner] = dict(conditions=conditions, counts=counts, observations=observations)
    return dict(schema='phase3_b_nominal_source_inventory_v1', configuration='4x8', identity=identity,
                status='PARTIAL_PROVISIONAL', domain_approval='PENDING', signoff_achieved=False,
                electrical_qualification='NOT_CHARACTERIZED', points=points,
                source_adapter_sha256=digest(root/'tools/phase3/qualification_b_sources.py'),
                pending=['approved B profile and numeric limits', 'internal continuous read timing witnesses',
                         'ownership supplements and physical acceptance', 'isolated control enable/disable arcs',
                         'setup/hold constraints for address, data and applicable controls',
                         'tACCESS, internal propagation and full domain table adapters',
                         'additional PVT, slew and load coverage', 'SNM method/domain acceptance',
                         'Liberty generation and independent SPICE/STA validation', 'external reproduction and acceptance'])


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    result = inventory(root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('x') as stream:
        json.dump(result, stream, indent=2, allow_nan=False)
        stream.write('\n')
    for corner, point in result['points'].items():
        print(corner, point['counts'])
    print(args.output, digest(args.output))
