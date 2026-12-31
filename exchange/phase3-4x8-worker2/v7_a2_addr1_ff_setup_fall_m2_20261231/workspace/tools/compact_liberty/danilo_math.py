"""Offline measurement kernels from d22b7846:tools/phase3_rc_characterization.py."""

def crossing(rows, col, start, stop, threshold, direction):
    found = []
    for a, b in zip(rows, rows[1:]):
        if a[0] > stop:
            break
        if b[0] < start:
            continue
        lo, hi = a[col], b[col]
        if (lo < threshold <= hi if direction == 'rise' else lo > threshold >= hi):
            t = a[0] + (threshold - lo) * (b[0] - a[0]) / (hi - lo)
            if start <= t <= stop:
                found.append(t)
    return found


def at(rows, t, col):
    import bisect
    # Limit compensation to IEEE-754 rounding at an exact sample boundary.
    epsilon = 1e-15
    if t < rows[0][0] - epsilon or t > rows[-1][0] + epsilon:
        raise ValueError('Probe outside sampled transient')
    if t <= rows[0][0]:
        return rows[0][col]
    if t >= rows[-1][0]:
        return rows[-1][col]
    i = bisect.bisect_left([r[0] for r in rows], t)
    a, b = rows[i - 1], rows[i]
    fraction = (t - a[0]) / (b[0] - a[0])
    return a[col] + fraction * (b[col] - a[col])


def supply_energy(rows, start, stop):
    # Integral of -V(VDD) * I(VDD_SRC); includes clock/precharge and leakage.
    points = [start]
    vals = [-at(rows, start, 10) * at(rows, start, 11)]
    for row in rows:
        if start < row[0] < stop:
            points.append(row[0])
            vals.append(-row[10] * row[11])
    points.append(stop)
    vals.append(-at(rows, stop, 10) * at(rows, stop, 11))
    return sum((v + w) * (b - a) * .5
               for a, b, v, w in zip(points, points[1:], vals, vals[1:]))
