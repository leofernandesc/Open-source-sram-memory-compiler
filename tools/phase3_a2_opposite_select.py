"""Pure selection of diagnostic setup-fall and hold-rise points."""
import math

OFFSET = {'setup_fall': (-1000, 500), 'hold_rise': (-250, 250)}


def midpoints(lo, hi):
    if hi - lo <= 40:
        return
    mid = (lo + hi)//2
    yield mid
    yield from midpoints(lo, mid)
    yield from midpoints(mid, hi)


def select(entries, observations):
    """Return one pending anchor/refinement, or a final diagnostic decision."""
    keys = {(e['timing_kind'],e['programmed_offset_ps']):name for name,e in entries.items()}
    if len(keys)!=len(entries) or not observations.keys() <= entries.keys():
        raise ValueError('Duplicate point or unknown observation')
    for name, point in observations.items():
        if point['status'] not in ('PASS','FAIL') or not point.get('gates') or not all(point['gates'].values()):
            return None, dict(status='REVIEW_REQUIRED', case=name)
    for kind, offsets in OFFSET.items():
        for offset in offsets:
            name = keys[kind,offset]
            if name not in observations:
                return name, None
    brackets = {}
    for kind in OFFSET:
        points = sorted((off, name) for (k,off),name in keys.items() if k==kind and name in observations)
        expected = ('PASS','FAIL') if kind=='setup_fall' else ('FAIL','PASS')
        states = [observations[name]['status'] for _,name in points]
        changes = [i for i in range(1,len(states)) if states[i]!=states[i-1]]
        measured = [observations[n]['crossings']['measured_ps'] for _,n in points]
        sign = -1 if kind=='setup_fall' else 1
        if (len(changes)!=1 or (states[0],states[-1])!=expected or
                not all(math.isfinite(m) and abs(sign*m-off)<=100 for m,(off,_) in zip(measured,points)) or
                not all(sign*(b-a)>0 for a,b in zip(measured,measured[1:]))):
            return None, dict(status='REVIEW_REQUIRED', kind=kind, reason='Missing or nonmonotonic crossing')
        i = changes[0]
        lo, left = points[i-1]
        hi, right = points[i]
        width = abs(measured[i]-measured[i-1])
        if width>50:
            name = keys.get((kind,(lo+hi)//2))
            if not name or name in observations:
                return None, dict(status='REVIEW_REQUIRED', kind=kind, reason='Search exhausted')
            return name, None
        brackets[kind] = dict(left=left,right=right,width_ps=width)
    return None, dict(status='BRACKET_OBSERVED',brackets=brackets)
