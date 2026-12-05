"""Estimate the coordinated ECO from the three archived SCLK24 pilots."""
from pathlib import Path
import sys

import numpy as np

import frozen_corners as previous
from corner_checks import Trace

load,sha=previous.load,previous.sha


def size(advance_pairs, delay_pairs):
    report={}
    sources={}
    for corner in ('SS','FF','TT'):
        case=previous.FROZEN/'tt' if corner=='TT' else previous.OUT/corner
        receipt=load(case/'receipt.json')
        names=('internal.dat','observations.json')
        previous.PILOT.verify(case,{name:receipt['files'][name] for name in names})
        sources.update({str((case/name).relative_to(previous.ROOT)):sha(case/name)
                        for name in (*names,'receipt.json')})
        labels=load(case/'observations.json')['labels']
        wave=Trace(case/'internal.dat')
        def vector(n):
            return f'v({labels[n]})'
        def edge(n,a=49,b=69):
            x,=wave.edges(vector(n),a,b)
            return x
        pair=(edge('sclk_delayed_phase')-edge('sclk_phase'))/24
        delta_pclk=advance_pairs*pair
        delta_sclk=(24-delay_pairs)*pair
        wl=[max(edge(f'r7_wl_{side}_gate{i}') for side in ('left','right')) for i in range(8)]
        sclk=[edge(f'sclk_local{i}') for i in range(8)]
        captures=[edge(f'output_capture_clk{i}',54,69) for i in range(8)]
        settle=[]
        diffs=[]
        margins=[]
        setup=[]
        for i in range(8):
            bit=(0xA4>>i)&1
            d=wave.valid_since(vector(f'output_capture_d{i}'),sclk[i],min(sclk[i]+3,63),bit)
            if d is None:
                raise ValueError(f'{corner}: sem validade de D antes do retorno do precharge.')
            settle.append(d-sclk[i])
            effective=sclk[i]-delta_sclk+delta_pclk
            v=lambda key:float(np.interp(effective,wave.t,wave.nodes[vector(key)]))
            diffs.append((v(f'bl{i}')-v(f'blb{i}'))*(2*bit-1))
            margins.append(sclk[i]-delta_sclk-(wl[i]-delta_pclk))
            setup.append(captures[i]-(sclk[i]-delta_sclk)-settle[-1])
        report[corner]=dict(delay_per_pair_ns=pair,estimated_pclk_advance_ns=delta_pclk,
             estimated_wl7_ns=max(wl)-delta_pclk,estimated_sclk_ns=max(sclk)-delta_sclk,
             min_wl_to_sclk_ns=min(margins),min_diff_v_shifted_from_archive=min(diffs),
             worst_d_settle_from_sclk_ns=max(settle),min_d_margin_ns=min(setup),
             write_we_to_wl_ns=min(edge(f'r7_wl_{side}_gate{i}',29,41)
                   for i in range(8) for side in ('left','right'))-edge('we',29,41)-delta_pclk,
             read_prech_release_to_wl_ns=min(wl)-edge('prech')-delta_pclk)
    return dict(model='First order shift, tap delay estimated from measured average inverter pair; no new PEX or transient',
                advance_pairs=advance_pairs,delay_pairs=delay_pairs,corners=report,sources=sources)


if __name__=='__main__':
    import json
    print(json.dumps(size(int(sys.argv[1]),int(sys.argv[2])),indent=2))
