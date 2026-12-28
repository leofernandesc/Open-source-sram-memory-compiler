"""Run the archived observer imports in a standalone Python process."""
import argparse
from importlib.util import module_from_spec, spec_from_file_location
from pathlib import Path
import sys

from nominal_prepare import load, render, save


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('action',choices=('render','analyze'))
    parser.add_argument('case',type=Path)
    parser.add_argument('output',type=Path)
    args=parser.parse_args()
    case,output=args.case.resolve(),args.output.resolve()
    reference=case.parent/'reference'
    if args.action=='render':
        from integrated_analyzer import observers
        observers(reference)
        output.write_text(render(sys.stdin.read(),load(case/'voltage_nodes.json'),load(case/'schedule.json')))
    else:
        spec=spec_from_file_location('nominal_focus_analyzer',Path(__file__).resolve().with_name('analyze.py'))
        analyzer=module_from_spec(spec)
        spec.loader.exec_module(analyzer)
        result=analyzer.Results(case)
        evidence=analyzer.audit(case,result,reference)
        save(output,dict(evidence=evidence,measurements=result.items,gates=result.gates))


if __name__=='__main__':
    main()
