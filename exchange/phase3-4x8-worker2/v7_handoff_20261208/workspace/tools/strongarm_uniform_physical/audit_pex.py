"""Audit the new DC topology and compare distributed load with the v6 checkpoint."""
import argparse
from collections import Counter, defaultdict
import heapq
import math
import os
from pathlib import Path
import re
import shutil
import sys

from prepare_uniform import TRIPLE, read, sha, write

WORKSPACE = Path(__file__).resolve().parents[2]


def imports(ref):
    physical = ref / TRIPLE / "physical"
    sys.path[:0] = [str(path) for path in (physical, physical.parent,
                                          ref / "tools", physical.parent.parent / "sclk_capture_20261121")]
    os.chdir(ref)
    from prepare_physical_ff import PhysicalMap, circuit, canonical_port_order
    from phase3_rc_cap_audit import capacitances_ff
    from phase3_rc_extraction import inspect_netlist
    from run_phase2_physical_pilot import normal_mos
    from run_phase3_eco_pex import extract, restore
    import run_phase3_eco_pex

    # Reuse the same extractor and receipt validation with a separate output root.
    run_phase3_eco_pex.ROOT = WORKSPACE
    return PhysicalMap, circuit, canonical_port_order, capacitances_ff, inspect_netlist, normal_mos, extract, restore


def canonicalize(source, output, helpers):
    """Normalize only the public header of both Magic exports before RC/C audit."""
    from phase3_rc_extraction import logical_cards

    _, _, canonical_port_order, _, inspect_netlist, *_ = helpers
    receipt = read(source / "manifest.json")
    assert receipt["status"] == "PASS_RC_STRUCTURE"
    inputs = ("extracted_rc.spice", "c_only.spice", "phase3_rc_flat.ext", "phase3_rc_flat.res.ext")
    output.mkdir()
    port_orders = {}
    for name in inputs:
        original = source / name
        assert sha(original) == receipt["artifacts"][name], name
        dest = output / name
        if original.suffix == ".spice":
            base = original.read_text()
            reordered = canonical_port_order(base)
            old_cards, new_cards = logical_cards(base), logical_cards(reordered)
            assert old_cards[1:] == new_cards[1:], name
            port_orders[name] = {"original": old_cards[0], "canonical": new_cards[0]}
            dest.write_text(reordered)
        else:
            shutil.copyfile(original, dest)
    receipt["raw_magic_receipt_sha256"] = sha(source / "manifest.json")
    receipt["normalized_subcircuit_headers"] = port_orders
    receipt["extraction_stats"] = inspect_netlist(output / "extracted_rc.spice", expected_mos=receipt["mos"])
    receipt["artifacts"] = {name: sha(output / name) for name in inputs}
    write(output / "manifest.json", receipt)


def make_dc_audit(pex, geometry, output, helpers):
    physical_map, _, canonical_port_order, _, inspect_netlist, normal_mos, *_ = helpers
    manifest = read(pex / "manifest.json")
    assert manifest["status"] == "PASS_RC_STRUCTURE", manifest
    assert manifest["gds_sha256"] == sha(geometry / "sram_4x8.gds")
    assert manifest["geometry_receipt_sha256"] == sha(geometry / "results.json")
    for name, expected in manifest["artifacts"].items():
        assert sha(pex / name) == expected, name
    output.mkdir()
    raw = pex / "extracted_rc.spice"
    canonical = canonical_port_order(raw.read_text())
    (output / "extracted_rc.spice").write_text(canonical)
    for suffix in (".ext", ".res.ext"):
        name = "phase3_rc_flat" + suffix
        shutil.copyfile(pex / name, output / name)
    result = inspect_netlist(output / "extracted_rc.spice", expected_mos=1845)
    layout = physical_map(canonical, (pex / "phase3_rc_flat.ext").read_text())
    header = next(line for line in layout.binding.splitlines() if line.startswith(".subckt "))
    ports = set(header.split()[2:])
    group_to_alias = {}
    devices = []
    for name, card in layout.mos.items():
        connections = []
        for node in card[:4]:
            group = layout.graph.group(node)
            if group not in group_to_alias:
                public = ports & group
                assert len(public) <= 1, (public, group)
                group_to_alias[group] = min(public or group)
            connections.append(group_to_alias[group])
        devices.append(" ".join((name, *connections, *card[4:])))
    normalized, count = normal_mos("\n".join((header, *devices, ".ends")), "sram_4x8_wrapper")
    assert count == 1845
    (output / "dc_mos.spice").write_text(normalized)
    write(output / "manifest.json", {
        "status": "PENDING_DC_LVS",
        "gds_sha256": manifest["gds_sha256"],
        "lef_sha256": sha(geometry / "sram_4x8.lef"),
        "reference_sha256": sha(geometry / "macro_reference.spice"),
        "geometry_receipt_sha256": sha(geometry / "results.json"),
        "source_manifest_sha256": sha(pex / "manifest.json"),
        "active_devices": count,
        "terminal_resistive_groups": len(group_to_alias),
        "capacitance_audit": manifest["capacitance_audit"],
        "stats": result,
    })


def resistance_value(token):
    match = re.fullmatch(r"([\d.eE+-]+)([a-zA-Z]*)", token)
    assert match, token
    return float(match[1]) * {"": 1, "m": 1e-3, "k": 1e3, "meg": 1e6}[match[2].lower()]


def adjacency(binding):
    adjacent = defaultdict(list)
    for line in binding.splitlines():
        if not re.match(r"^R\S+\s", line, re.I):
            continue
        name, a, b, ohms, *_ = line.split()
        value = resistance_value(ohms)
        adjacent[a].append((b, value, name))
        adjacent[b].append((a, value, name))
    return adjacent


def shortest_tree(adjacent, source):
    distance = {source: 0.0}
    previous = {}
    queue = [(0.0, source)]
    while queue:
        cost, node = heapq.heappop(queue)
        if cost != distance[node]:
            continue
        for peer, ohms, resistor in adjacent[node]:
            trial = cost + ohms
            if trial < distance.get(peer, math.inf):
                previous[peer] = (node, resistor, ohms)
                distance[peer] = trial
                heapq.heappush(queue, (trial, peer))
    return distance, previous


def path(parent, target):
    nodes = {target}
    edges = {}
    while target in parent:
        target, resistor, ohms = parent[target]
        nodes.add(target)
        edges[resistor] = ohms
    return nodes, edges


def effective_matrix(adjacent, anchor, terminals):
    """Reduced conductance matrix with one ideal reference node and no MOS."""
    import numpy as np
    from scipy.sparse import coo_matrix
    from scipy.sparse.linalg import splu

    connected, _ = shortest_tree(adjacent, anchor)
    sites = sorted(set(connected) - {anchor})
    rank = {node: row for row, node in enumerate(sites)}
    row_index, column_index, values = [], [], []
    for node, row in rank.items():
        conductance = 0
        for peer, ohms, _ in adjacent[node]:
            value = 1 / ohms
            conductance += value
            if peer != anchor:
                row_index.append(row)
                column_index.append(rank[peer])
                values.append(-value)
        row_index.append(row)
        column_index.append(row)
        values.append(conductance)
    G = coo_matrix((values, (row_index, column_index)), shape=(len(sites), len(sites))).tocsc()
    injections = np.zeros((len(sites), len(terminals)))
    for i, terminal in enumerate(terminals):
        if terminal != anchor:
            injections[rank[terminal], i] = 1
    solutions = splu(G).solve(injections)
    effective = np.array([solutions[rank[t]] if t != anchor else np.zeros(len(terminals))
                          for t in terminals])
    assert np.allclose(effective, effective.T, atol=1e-6, rtol=1e-5)
    assert (effective >= -1e-8).all()
    return effective.tolist()


def measure(directory, uniform, helpers):
    physical_map, circuit, _, capacitances_ff, *_ = helpers
    netlist = directory / "extracted_rc.spice"
    pm = physical_map(netlist.read_text(), (directory / "phase3_rc_flat.ext").read_text())
    if uniform:
        circuit.__globals__["BITS"] = tuple(range(8))
    probes, aliases = circuit(pm)
    to_node = lambda value: value.removeprefix("v(xdut.").removesuffix(")")
    prech = to_node(probes["control"]["precharge_plate"])
    g = pm.graph.group
    explicit = capacitances_ff(pm.binding, {})
    clk_group = g(to_node(probes["control"]["trunk"]))
    # Magic can renumber .n0 onto a different branch after a layout change.
    # Compare from the same driver terminal at the same extracted coordinates.
    resistance_ext = (directory / "phase3_rc_flat.res.ext").read_text()
    anchor, = re.findall(r'^rnode "(macro_core\.sense_drive\.X\.t\d+)" \S+ \S+ 64465 14256 ', resistance_ext, re.M)
    clk = pm.rename(anchor)
    assert clk in clk_group
    assert any(clk in pm.mos[device][slice(0, 3, 2)] for device in probes["driver"]), clk
    prech_group = g(prech)

    def incident(group):
        return math.fsum(value for (a, b), value in explicit.items() if (a in group) != (b in group))

    clk_incident = {node: 0.0 for node in clk_group}
    for (a, b), value in explicit.items():
        if (a in clk_group) != (b in clk_group):
            clk_incident[a if a in clk_group else b] += value

    adj = adjacency(pm.binding)
    clk_dist, clk_parent = shortest_tree(adj, clk)
    vdd_dist, vdd_parent = shortest_tree(adj, "VDD")
    vss_dist, vss_parent = shortest_tree(adj, "VSS")
    columns = {}
    clock_cap_nodes_by_lane = {}
    for bit, column in probes["columns"].items():
        v = column["voltages"]
        if uniform:
            assert g(to_node(v["out_sa"])) == g(to_node(v["mux_sa"])), bit
            assert g(to_node(v["out_sab"])).isdisjoint(g(to_node(v["out_sa"]))), bit
        nodes = {k: to_node(v[k]) for k in ("sclk", "bl", "blb", "vdd", "vss")}
        bl, blb = g(nodes["bl"]), g(nodes["blb"])
        bl_fc, blb_fc = incident(bl), incident(blb)
        clk_nodes, clk_edges = path(clk_parent, nodes["sclk"])
        vdd_nodes, vdd_edges = path(vdd_parent, nodes["vdd"])
        vss_nodes, vss_edges = path(vss_parent, nodes["vss"])
        all_clocks = [to_node(value) for key, value in v.items() if key.startswith(("clk_reset", "native_sampler"))]
        cap_nodes = clk_nodes.union(*(path(clk_parent, node)[0] for node in all_clocks))
        clock_cap_nodes_by_lane[bit] = cap_nodes
        columns[bit] = {
            "sclk_tail_R_path_ohm": clk_dist[nodes["sclk"]],
            "sclk_other_gate_R_path_ohm": [clk_dist[node] for node in all_clocks],
            "sclk_tail_path_C_to_other_nets_ff": math.fsum(clk_incident[n] for n in clk_nodes),
            "sclk_all_gate_paths_C_to_other_nets_ff": math.fsum(clk_incident[n] for n in cap_nodes),
            "bl_incident_ff": bl_fc,
            "blb_incident_ff": blb_fc,
            "bl_minus_blb_ff": bl_fc - blb_fc,
            "vdd_to_local_R_path_ohm": vdd_dist[nodes["vdd"]],
            "vss_to_local_R_path_ohm": vss_dist[nodes["vss"]],
            "nodes": nodes,
            "clock_path_nodes": sorted(clk_nodes),
            "paths": {"sclk": clk_edges, "vdd": vdd_edges, "vss": vss_edges},
        }
    shared = {}
    for rail in ("sclk", "vdd", "vss"):
        paths = [item["paths"][rail] for item in columns.values()]
        participation = Counter(edge for lane in paths for edge in lane)
        resistance = {name: ohms for lane in paths for name, ohms in lane.items()}
        shared[rail] = {
            "edges_shared_by_two_or_more": {edge: resistance[edge] for edge in sorted(participation)
                                           if participation[edge] > 1},
            "common_to_all_eight_ohm": math.fsum(resistance[edge] for edge in participation if participation[edge] == 8),
        }
    path_usage = Counter(node for lane in clock_cap_nodes_by_lane.values() for node in lane)
    for bit, lane in columns.items():
        lane["sclk_unshared_path_C_ff"] = math.fsum(clk_incident[node]
            for node in clock_cap_nodes_by_lane[bit] if path_usage[node] == 1)
    power = {rail: effective_matrix(adj, rail, [item["nodes"][rail.lower()] for item in columns.values()])
             for rail in ("VDD", "VSS")}
    for i, lane in enumerate(columns.values()):
        lane["vdd_effective_dc_ohm"] = power["VDD"][i][i]
        lane["vss_effective_dc_ohm"] = power["VSS"][i][i]
    report = {
        "pex_sha256": sha(netlist),
        "sclk_driver_terminal": {"node": clk, "extracted_name": anchor, "coordinate_5nm": [64465, 14256]},
        "prech_node": prech,
        "sclk_incident_ff": math.fsum(clk_incident.values()),
        "sclk_prech_coupling_ff": math.fsum(value for (a, b), value in explicit.items()
                                          if (a in clk_group and b in prech_group) or (b in clk_group and a in prech_group)),
        "sclk_shared_path_C_ff": math.fsum(clk_incident[node] for node in path_usage if path_usage[node] > 1),
        "sclk_off_path_C_ff": math.fsum(clk_incident[node] for node in clk_group if node not in path_usage),
        "supply_transfer_resistance_ohm_rows_v_cols_i": power,
        "rail_incident_ff": {name: incident(g(name)) for name in ("VDD", "VSS")},
        "columns": columns,
        "shared_paths": shared,
    }
    return report, {"probes": probes, "aliases": aliases}


def finish(ref, output, helpers):
    lvs = (output / "dc_lvs.log").read_text()
    assert "Circuits match uniquely." in lvs
    assert not re.search(r"(?i)property errors|do not match|black.box|placeholder", lvs)
    baseline = ref / TRIPLE / "physical/pex_verified"
    previous, _ = measure(baseline, False, helpers)
    candidate, probes = measure(output, True, helpers)
    write(output / "parasites.json", {
        "method": "Explicit R/C only. Path R is minimum summed R. Supply transfer matrices are "
                  "computed from extracted R with the public rail pin as reference and one unit-current "
                  "injection at a time. The diagonal is effective resistance. Clock path C counts caps "
                  "to other nets from nodes on shortest paths to the gates. Shared nodes can appear in "
                  "several path sums; exclusive, shared and off-path quantities form a partition.",
        "v6": previous, "uniform": candidate,
    })
    write(output / "physical_probes.json", probes)
    manifest = read(output / "manifest.json")
    manifest.update(status="PASS_RC_STRUCTURE_DC_LVS", electrical_qualification="NOT_CHARACTERIZED",
                    artifacts={path.name: sha(path) for path in sorted(output.iterdir())
                               if path.is_file() and path.name != "manifest.json"})
    write(output / "manifest.json", manifest)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("extract", "canonicalize", "restore", "contract", "finish"))
    parser.add_argument("reference", type=Path)
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    ref = args.reference.resolve()
    paths = [Path(path).resolve() for path in args.paths]
    helpers = imports(ref)
    if args.action == "extract":
        raise SystemExit(helpers[-2](*paths[:2], str(paths[2])))
    if args.action == "canonicalize":
        canonicalize(*paths, helpers)
    if args.action == "restore":
        raise SystemExit(helpers[-1](*paths))
    if args.action == "contract":
        make_dc_audit(*paths, helpers)
    if args.action == "finish":
        finish(ref, paths[0], helpers)
