#!/usr/bin/env python3
"""Select a prepared FF falling hold point from electrically valid observations."""
import math


def choose(points, prepared):
    """Return (next offset, decision). Offsets and measured hold are in ps."""
    def review(reason):
        return None, {'status': 'REVIEW_REQUIRED', 'reason': reason}

    if not all(p.get('status') in ('PASS', 'FAIL') and
               isinstance(p.get('hold'), (int, float)) and math.isfinite(p['hold']) and
               isinstance(p.get('offset'), int) and abs(p['hold'] - p['offset']) <= 1
               for p in points):
        return review('Invalid or inconclusive electrical observation')
    points = sorted(points, key=lambda p: p['offset'])
    offsets = {p['offset'] for p in points}
    if len(offsets) != len(points):
        return review('Duplicate programmed offset')
    if any(a['hold'] >= b['hold'] for a, b in zip(points, points[1:])):
        return review('Nonmonotonic measured hold')
    if not {0, 250} <= offsets:
        return None, {'status': 'AWAITING_AUDITED_ANCHORS'}
    fail = [p for p in points if p['status'] == 'FAIL']
    passed = [p for p in points if p['status'] == 'PASS']
    if not fail or not passed:
        options = (-250, -1000) if not fail else (2000,)
        for offset in options:
            if offset in prepared and offset not in offsets:
                return offset, {'status': 'REFINING'}
        return review('Missing valid electrical bound in prepared range')
    low = max(fail, key=lambda p: p['offset'])
    high = min(passed, key=lambda p: p['offset'])
    if low['offset'] >= high['offset']:
        return review('Nonmonotonic electrical verdict')
    width = high['hold'] - low['hold']
    result = {'fail_point': low, 'pass_point': high, 'width_ps': width}
    if width <= 50:
        return None, dict(result, status='BRACKET_OBSERVED')
    offset = (low['offset'] + high['offset']) // 2
    if offset in offsets or offset not in prepared:
        return None, dict(result, status='REVIEW_REQUIRED', reason='Required midpoint is not prepared')
    return offset, dict(result, status='REFINING')
