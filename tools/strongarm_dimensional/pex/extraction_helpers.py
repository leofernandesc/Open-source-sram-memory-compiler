"""Audited extraction helpers from Danilo 83d19301; no physical flow imports."""


import math
import re
from collections import Counter, defaultdict
from decimal import Decimal


FF_TOLERANCE = .0001
REL_TOLERANCE = .00001
SUFFIX_TO_FF = {'a': .001, 'f': 1., 'p': 1e3, 'n': 1e6, 'u': 1e9}


# Source: tools/phase3_rc_extraction.py
def logical_cards(text):
    result = []
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith('+') and result:
            result[-1] += ' ' + line[1:].strip()
        elif line and not line.startswith('*'):
            result.append(line)
    return result


# Source: tools/phase3_rc_extraction.py
def inspect_dc_supply_paths(extracted):
    """Audit power-pin connectivity to MOS terminals through DC resistances."""
    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(a, b):
        first, second = find(a), find(b)
        if first != second:
            parent[second] = first

    transistors = []
    for line in logical_cards(extracted):
        if line.startswith('.'):
            continue
        card = line.split()
        if card[0][0].upper() == 'R':
            union(card[1], card[2])
        elif card[0][0].upper() == 'X':
            transistors.append(card[1:5])
    terminals = Counter(find(node) for mos in transistors for node in mos)
    return {
        'VDD': {'mos_terminals_reachable': terminals[find('VDD')]},
        'VSS': {'mos_terminals_reachable': terminals[find('VSS')]},
        'rails_short_through_resistors': find('VDD') == find('VSS'),
    }


# Source: tools/phase3_rc_probe.py
def _mos(text):
    return [line.split() for line in logical_cards(text)
            if line and line[0].upper() == 'X']


# Source: tools/phase3_rc_probe.py
def reference_node_map(ideal, phase2, *, expected_mos=1493):
    """Map PEX nodes to Phase 2 through their signal resistor components.

    Resistors split a Phase 2 net into physical PEX MOS terminals. Reject
    resistor components that merge distinct reference nets, and preserve
    every resistor in the experimental circuit.
    """
    a, b = _mos(ideal), _mos(phase2)
    if len(a) != expected_mos or len(b) != len(a):
        raise ValueError('Unexpected MOS count in reference pairing')
    parent = {}

    def find(node):
        parent.setdefault(node, node)
        while parent[node] != node:
            parent[node] = parent[parent[node]]
            node = parent[node]
        return node

    def union(left, right):
        root_left, root_right = find(left), find(right)
        if root_left != root_right:
            parent[root_right] = root_left

    for line in logical_cards(ideal):
        words = line.split()
        if words and words[0][0].upper() == 'R' and not line.startswith('.'):
            union(words[1], words[2])

    root_to_ref = {}
    ref_to_root = {}
    for current, original in zip(a, b):
        if current[0] != original[0] or current[5:] != original[5:]:
            raise ValueError('MOS device differs between reference and RC')
        for node, equivalent in zip(current[1:5], original[1:5]):
            group = find(node)
            if group in root_to_ref and root_to_ref[group] != equivalent:
                raise ValueError('RC resistor component merges Phase 2 nets: '
                                 f'{root_to_ref[group]} vs {equivalent}')
            if equivalent in ref_to_root and ref_to_root[equivalent] != group:
                raise ValueError(f'Phase 2 net {equivalent} split across RC components')
            root_to_ref[group] = equivalent
            ref_to_root[equivalent] = group
    return {node: root_to_ref[find(node)] for node in parent
            if find(node) in root_to_ref}


# Source: tools/phase3_rc_cap_audit.py
def capacitances_ff(spice, mapping):
    totals = defaultdict(list)
    for line in logical_cards(spice):
        if line[0].upper() != 'C':
            continue
        _, a, b, literal, *_ = line.split()
        suffix = literal[-1].lower()
        ff = (float(literal[:-1]) * SUFFIX_TO_FF[suffix] if suffix in SUFFIX_TO_FF
              else float(literal) * 1e15)
        if not math.isfinite(ff) or ff < 0:
            raise ValueError(f'Invalid capacitance {literal}')
        a, b = mapping.get(a, a), mapping.get(b, b)
        if ff and a != b:
            totals[tuple(sorted((a, b)))].append(ff)
    return {pair: math.fsum(caps) for pair, caps in totals.items()}


# Source: tools/run_phase3_eco_pex.py
def restore_subatto(raw, source_ext, *, flat_nodes=False, selected_nodes=None):
    """Recover substrate capacitance lost to zero printing from the pinned Magic node table."""
    if 'scale 1000 1 500000' not in source_ext.splitlines()[:5]:
        raise ValueError('Unknown Magic node capacitance scale')
    node_pattern = r'(?m)^node "([^"]+)" \S+ (\S+)' if flat_nodes else r'(?m)^rnode "([^"]+)" 0 (\S+)'
    nodes = {}
    for name, literal in re.findall(node_pattern, source_ext):
        value = float(literal)
        if name in nodes and nodes[name] != value:
            raise ValueError('Conflicting node capacitance: ' + name)
        nodes[name] = value
    repairs = []

    def replace(match):
        card, node, prefix = match['card'], match['node'], match['prefix']
        value = nodes.get(node, 0.)
        if not 0 < value < 1 or (selected_nodes is not None and node not in selected_nodes):
            return match[0]
        repairs.append(dict(card=card, node=node, capacitance_attofarads=value))
        return f'{prefix}{value * 1e-18:.12g}'

    repaired = re.sub(r'(?m)^(?P<prefix>(?P<card>C\d+) (?P<node>\S+) VSS )0(?=\s|$)',
                      replace, raw)
    return repaired, repairs


# Source: tools/phase6_array_pex.py
def restore_rounded_c_only(cap, ext, pairs):
    """Recover a rounded substrate card from its original Magic node value."""
    if 'scale 1000 1 500000' not in ext.splitlines()[:5]:
        raise ValueError('Unknown Magic node capacitance scale')
    native_nodes = re.findall(r'(?m)^node "([^"]+)" \S+ (\S+)', ext)
    counts = Counter(name for name, _ in native_nodes)
    nodes = {name: value for name, value in native_nodes if counts[name] == 1}
    coupled = {frozenset((a, b)) for a,b in re.findall(r'(?m)^cap "([^"]+)" "([^"]+)"', ext)}
    mismatched = {next(n for n in (p['net_a'], p['net_b']) if n != 'VSS')
                  for p in pairs if not p['match'] and p['c_only_ff'] > 0
                  and 'VSS' in (p['net_a'], p['net_b'])}
    repairs = []
    units = {'a': Decimal('1e-18'), 'f': Decimal('1e-15'), 'p': Decimal('1e-12'),
             'n': Decimal('1e-9'), 'u': Decimal('1e-6')}
    for node in sorted(mismatched):
        if node not in nodes or frozenset((node, 'VSS')) in coupled:
            continue
        pattern = rf'(?m)^(C\d+ {re.escape(node)} VSS )(\S+)(?=[ \t]*(?:;[^\r\n]*)?$)'
        matches = list(re.finditer(pattern, cap))
        if len(matches) != 1:
            continue
        match = matches[0]
        literal = match[2]
        if literal[-1] not in units:
            continue
        mantissa = Decimal(literal[:-1])
        unit = units[literal[-1]]
        original = Decimal(nodes[node])*Decimal('1e-18')
        printed = mantissa*unit
        half_step = Decimal(1).scaleb(mantissa.as_tuple().exponent)*unit/2
        if original <= 0 or original == printed or abs(original-printed) > half_step:
            continue
        # The original .ext precision, not a fitted value from the RC output.
        repaired = str(original)
        cap = cap[:match.start(2)] + repaired + cap[match.end(2):]
        repairs.append(dict(node=node, original_spice_literal=literal,
                            source_capacitance_af=nodes[node], restored_spice_literal=repaired))
    return cap, repairs
