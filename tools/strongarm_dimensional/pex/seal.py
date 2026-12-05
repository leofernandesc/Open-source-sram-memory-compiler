"""Seal the complete post-layout audit, including the checked PEX probe map."""
import argparse
import hashlib
import json
from pathlib import Path


def hash_file(path):
    with path.open('rb') as f:
        digest=hashlib.sha256()
        for block in iter(lambda:f.read(1024*1024),b''):
            digest.update(block)
        return digest.hexdigest()


def seal(output, magic_path, geometry, baseline, derived=False):
    report=json.loads((output/'audit.json').read_text())
    probes=json.loads((output/'physical_probes.json').read_text())
    measurements=json.loads((output/'parasites.json').read_text())
    pex=hash_file(output/'extracted_rc.spice')
    if (report['status']!='PASS_RC_DC_LVS' or report['extracted_sha256']!=pex or probes['pex_sha256']!=pex
            or hash_file(output/'binding.spice')!=probes['binding_sha256']
            or hash_file(geometry/'sram_8x8_wrapper.gds')!=report['gds_sha256']
            or measurements['baseline_4x8']['pex_sha256']!=hash_file(baseline/'extracted_rc.spice')):
        raise ValueError('Identidades ou critérios do fechamento incompletos.')
    expected={'VDD':1948,'VSS':1915}
    if derived:
        terminals = [l.split()[1:5] for l in (geometry/'reference_mos.spice').read_text().splitlines() if l.startswith('M')]
        expected = {rail:sum(t.count(rail) for t in terminals) for rail in expected}
    supplies=measurements['eco' if derived else 'try3']['supplies']
    for rail,count in expected.items():
        if (report['rail_connectivity'][rail]['mos_terminals_reachable']!=count
            or supplies[rail]['resistive_nodes'] < 2
            or any(v<=0 for v in supplies[rail]['local_effective_ohm'])):
            raise ValueError(f'Rede resistiva {rail} incompleta.')
    install=magic_path
    evidence={p.name:hash_file(p) for p in sorted(output.iterdir())
              if p.is_file() and p.name!='manifest.json'}
    receipt = dict(report,status='PASS_DISTRIBUTED_RC_DC_LVS_AND_PROBES',
                   electrical_qualification='NOT_CHARACTERIZED',
                   magic={'version':'8.3.703','launcher_sha256':hash_file(install/'bin/magic'),
                          'tcl_library_sha256':hash_file(install/'lib/magic/tcl/tclmagic.so'),
                          'precision_patch_sha256':hash_file(Path(__file__).with_name('magic-8.3.703-res-cap-precision.patch')),
                          'portcache_used':False},
                   baseline_pex_sha256=measurements['baseline_4x8']['pex_sha256'],
                   artifacts=evidence)
    (output/'manifest.json').write_text(json.dumps(receipt,indent=2)+'\n')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    for key in ('output','magic_path','geometry','baseline'):
        p.add_argument(key,type=Path)
    p.add_argument('--derived',action='store_true')
    a=p.parse_args()
    seal(a.output,a.magic_path,a.geometry,a.baseline,a.derived)
