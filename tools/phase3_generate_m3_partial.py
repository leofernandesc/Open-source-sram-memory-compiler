#!/usr/bin/env python3
"""Regenerate the partial Phase 3 characterization report from sealed evidence."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import statistics

ROOT = Path(__file__).resolve().parents[1]
EXPORT = ROOT / "build/phase3/m3_replay_20261201/export"
METRICS = EXPORT / "metrics.csv"
EXPORT_MANIFEST = EXPORT / "manifest.json"
SNM_ROOT = ROOT / "build/phase6_array_snm_20261129"
REPORT_DIR = ROOT / "reports/phase3"
REPORT = REPORT_DIR / "phase3_m3_characterization_partial_20261201.md"
SNM_PLOT = REPORT_DIR / "phase3_m3_snm_percentiles_20261201.svg"
RECEIPT = REPORT_DIR / "phase3_m3_characterization_partial_20261201.json"


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def verify_sources(manifest):
    missing = []
    for relative, expected in manifest["sources"].items():
        path = ROOT / relative
        if not path.is_file() or sha256(path) != expected:
            missing.append(relative)
    if missing:
        raise RuntimeError("Source hash mismatch or missing: " + ", ".join(missing))


def load_inputs():
    export_manifest = read_json(EXPORT_MANIFEST)
    if sha256(METRICS) != export_manifest["metrics_sha256"]:
        raise RuntimeError("Metrics CSV hash differs from export manifest")
    verify_sources(export_manifest)
    with METRICS.open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != export_manifest["row_count"]:
        raise RuntimeError("Metrics row count differs from export manifest")
    missing = sum(not row["value"] for row in rows)
    if missing != export_manifest["missing_value_count"]:
        raise RuntimeError("Metrics missing-value count differs from export manifest")

    snm = {}
    for dimension in ("8x8", "32x8"):
        snm[dimension] = {}
        for kind in ("nominal", "mismatch"):
            folder = SNM_ROOT / dimension / kind
            manifest_path, summary_path = folder / "manifest.json", folder / "summary.json"
            manifest, summary = read_json(manifest_path), read_json(summary_path)
            if sha256(manifest_path) != summary["manifest_sha256"]:
                raise RuntimeError(f"SNM summary does not bind to manifest: {folder}")
            if manifest.get("status") != "PROVISIONAL" or summary.get("status") != "PROVISIONAL":
                raise RuntimeError(f"Unexpected SNM evidence status: {folder}")
            cases, groups, result_count, artifact_hash_links = audit_snm_campaign(
                folder, manifest, summary, sha(manifest_path))
            snm[dimension][kind] = {
                "manifest": manifest,
                "summary": summary,
                "manifest_sha256": sha256(manifest_path),
                "summary_sha256": sha256(summary_path),
                "cases": cases,
                "recomputed": groups,
                "result_count": result_count,
                "artifact_hash_links": artifact_hash_links,
            }
    return rows, export_manifest, snm


def metric_values(rows, name, corner):
    selected = [r for r in rows if r["metric"] == name and r["corner"] == corner]
    values = [float(r["value"]) for r in selected if r["value"]]
    return values, len(selected)


def stats_text(rows, metric, corner, factor=1.0, digits=3):
    values, total = metric_values(rows, metric, corner)
    if not values:
        return f"— (0/{total})"
    vals = [x * factor for x in values]
    return (f"{min(vals):.{digits}f} / {statistics.mean(vals):.{digits}f} / "
            f"{max(vals):.{digits}f} (n={len(vals)}/{total})")


def snm_stats(entry, group):
    return entry["recomputed"][group]


def quantile(values, q):
    ordered = sorted(values)
    position = (len(ordered) - 1) * q
    lower = int(position)
    upper = min(lower + 1, len(ordered) - 1)
    fraction = position - lower
    return ordered[lower] * (1 - fraction) + ordered[upper] * fraction


def calculated_stats(values):
    ordered = sorted(values)
    n = len(ordered)
    mean = math.fsum(ordered) / n
    sample_std = (math.sqrt(math.fsum((x - mean) ** 2 for x in ordered) / (n - 1))
                  if n > 1 else None)
    return {
        "count": n,
        "zero_count": sum(x == 0 for x in ordered),
        "mean_v": mean,
        "sample_std_v": sample_std,
        "min_v": ordered[0],
        "max_v": ordered[-1],
        "median_v": quantile(ordered, 0.5),
        "percentiles_v": {name: quantile(ordered, q) for name, q in
                           (("p05", .05), ("p25", .25), ("p75", .75), ("p95", .95))},
    }


def audit_snm_campaign(folder, manifest, summary, manifest_sha):
    cases = manifest["cases"]
    seen = set()
    values = {}
    attempted = {}
    linked_artifact_hashes = 0
    for case in cases:
        key = (case["mode"], case["corner"], int(case["seed"]))
        if key in seen:
            raise RuntimeError(f"Duplicate SNM seed/case in {folder}: {key}")
        seen.add(key)
        mode, corner, seed = key
        bucket = f"{mode}/{corner}"
        attempted[bucket] = attempted.get(bucket, 0) + 1
        path = folder / mode / str(seed) / "result.json"
        if not path.is_file():
            raise RuntimeError(f"Missing SNM result: {path}")
        result = read_json(path)
        if (result.get("manifest_sha256") != manifest_sha
                or result.get("mode") != mode or result.get("corner") != corner
                or int(result.get("seed", -1)) != seed
                or int(result.get("seed_reported", -1)) != seed):
            raise RuntimeError(f"SNM result identity mismatch: {path}")
        if result.get("status") != "MEASURED" or int(result.get("returncode", -1)) != 0:
            raise RuntimeError(f"SNM attempt is not a successful measurement: {path}")
        value = float(result["snm_v"])
        if not math.isfinite(value) or value < 0 or result.get("classification") != "BISTABLE":
            raise RuntimeError(f"Invalid SNM measurement: {path}")
        values.setdefault(bucket, []).append(value)
        for name, digest in result.get("artifacts", {}).items():
            artifact = path.parent / name
            if not artifact.is_file() or sha256(artifact) != digest:
                raise RuntimeError(f"SNM artifact hash mismatch: {artifact}")
            linked_artifact_hashes += 1

    recomputed = {}
    if set(attempted) != set(summary["groups"]):
        raise RuntimeError(f"SNM summary groups differ from cases: {folder}")
    for bucket, expected in summary["groups"].items():
        actual_values = values.get(bucket, [])
        group_summary = summary["groups"][bucket]
        if (group_summary["attempted"] != attempted[bucket]
                or group_summary["valid"] != len(actual_values)
                or group_summary["invalid"] != attempted[bucket] - len(actual_values)):
            raise RuntimeError(f"SNM attempt counts differ from results: {folder}/{bucket}")
        computed = calculated_stats(actual_values)
        recorded = group_summary["statistics"]
        for key, value in computed.items():
            if key == "percentiles_v":
                for percentile, number in value.items():
                    if abs(number - recorded[key][percentile]) > 1e-12:
                        raise RuntimeError(f"SNM {percentile} differs from summary: {folder}/{bucket}")
            elif value is None:
                if recorded.get(key) is not None:
                    raise RuntimeError(f"SNM {key} differs from summary: {folder}/{bucket}")
            elif isinstance(value, float):
                if abs(value - recorded[key]) > 1e-12:
                    raise RuntimeError(f"SNM {key} differs from summary: {folder}/{bucket}")
            elif value != recorded[key]:
                raise RuntimeError(f"SNM {key} differs from summary: {folder}/{bucket}")
        recomputed[bucket] = {
            "attempted": attempted[bucket], "valid": len(actual_values),
            "invalid": attempted[bucket] - len(actual_values),
            "statistics": computed,
        }
    return cases, recomputed, len(cases), linked_artifact_hashes


def f(value, places=3):
    return f"{value:.{places}f}"


def report_text(rows, export_manifest, snm):
    lines = [
        "# Relatório parcial de caracterização — Fase 3 (M3)",
        "",
        "**Estado:** parcial, provisório; `NOT_CHARACTERIZED`; M3 não aprovado.",
        "**Base:** evidências locais disponíveis em 01/12/2026; sem nova simulação EDA.",
        "",
        "Este relatório consolida pilotos existentes para tornar o estado e as lacunas verificáveis. Os valores não são limites de projeto nem dados aprovados para Liberty.",
        "",
        "## 4×8 — timing e potência",
        "",
        "Fonte: `build/phase3/m3_replay_20261201/export/metrics.csv`, manifesto `PROVISIONAL`, ligado à PEX v6 `a1e812f7…` e binding `3b6f7205…`. Condições nominais do pacote: 1,8 V, 27 °C, slew 50 ps e carga 10 fF/bit; corners de modelo TT/SS/FF. Cada célula abaixo mostra mínimo / média / máximo, seguido de amostras válidas/esperadas.",
        "",
        "| Métrica | Unidade | TT | SS | FF |",
        "|---|---:|---:|---:|---:|",
        f"| Acesso público `tACCESS` | ns | {stats_text(rows, 'tACCESS', 'TT')} | {stats_text(rows, 'tACCESS', 'SS')} | {stats_text(rows, 'tACCESS', 'FF')} |",
        f"| Energia de leitura `E_READ` | pJ | {stats_text(rows, 'E_READ', 'TT', 1e12)} | {stats_text(rows, 'E_READ', 'SS', 1e12)} | {stats_text(rows, 'E_READ', 'FF', 1e12)} |",
        f"| Energia de escrita `E_WRITE` | pJ | {stats_text(rows, 'E_WRITE', 'TT', 1e12)} | {stats_text(rows, 'E_WRITE', 'SS', 1e12)} | {stats_text(rows, 'E_WRITE', 'FF', 1e12)} |",
        f"| Potência em idle `P_IDLE` | µW | {stats_text(rows, 'P_IDLE', 'TT', 1e6)} | {stats_text(rows, 'P_IDLE', 'SS', 1e6)} | {stats_text(rows, 'P_IDLE', 'FF', 1e6)} |",
        f"| Potência estática `P_STATIC` | µW | {stats_text(rows, 'P_STATIC', 'TT', 1e6)} | {stats_text(rows, 'P_STATIC', 'SS', 1e6)} | {stats_text(rows, 'P_STATIC', 'FF', 1e6)} |",
        f"| `tCLK_TO_DATA` | ns | {stats_text(rows, 'tCLK_TO_DATA', 'TT')} | {stats_text(rows, 'tCLK_TO_DATA', 'SS')} | {stats_text(rows, 'tCLK_TO_DATA', 'FF')} |",
        f"| Slew de DATA | ps | {stats_text(rows, 'DATA_slew', 'TT')} | {stats_text(rows, 'DATA_slew', 'SS')} | {stats_text(rows, 'DATA_slew', 'FF')} |",
        "",
        "Acesso/energia de leitura: 9 ciclos por corner; energia de escrita: 6 ciclos por corner; idle e estática: um piloto por corner. `tCLK_TO_DATA` e slew têm 48/72 lanes com transição mensurável por corner. Internos, envelopes de setup/hold e controles foram consolidados no CSV, mas permanecem observações sob a mesma condição nominal, sem domínio de operação aprovado. Para CSb/OEb, existem lacunas de habilitação; WEb TT/SS/FF não tem piloto incluído. Ausência de transição não foi convertida em zero nem em limite.",
        "",
        f"Integridade do CSV: {len(rows)} observações; {sum(bool(r['value']) for r in rows)} valores presentes e {sum(not r['value'] for r in rows)} ausentes; SHA-256 `{sha256(METRICS)}`. O manifesto registra `{export_manifest['status']}` e declara explicitamente que a exportação não é reauditoria independente nem entrada Liberty.",
        "",
        "## SNM — arrays 8×8 e 32×8",
        "",
        "Método registrado nos manifestos: bitcell central da matriz bare-array, MOS retirados da extração física e reutilizados em bench DC de VTC; rails locais ideais, `BL=BLB=VDD`, `WL=0` em Hold e `WL=VDD` em Read. O piloto não inclui RC distribuído da macro completa nem periféricos. Monte Carlo é mismatch local TT (`tt_mm`), 240 seeds por modo e dimensão; intervalo bootstrap informado mede incerteza da média, não yield. O gerador verificou as 972 medições individuais, unicidade de seeds/cases e 2.916 hashes de artefatos (ondas, benches e logs); recalculou N, média, desvio amostral, extremos, mediana e percentis e comparou com os summaries. Os quatro summaries foram conferidos contra os hashes dos respectivos manifestos (total de 2.920 vínculos de hash auditados). O intervalo bootstrap de 95% é reportado nos dados de origem e não foi recalculado pelo resumo independente.",
        "",
        "| Dimensão | Condição / modo | N válido | Média ± desvio-padrão (mV) | Mín–máx (mV) | P05 / P25 / mediana / P75 / P95 (mV) |",
        "|---|---|---:|---:|---:|---:|",
    ]
    for dimension in ("8x8", "32x8"):
        for group in ("hold/tt_mm", "read/tt_mm"):
            s = snm_stats(snm[dimension]["mismatch"], group)
            st = s["statistics"]
            p = st["percentiles_v"]
            mode = "Hold" if group.startswith("hold") else "Read"
            lines.append(
                f"| {dimension.replace('x','×')} | TT mismatch, {mode} | {s['valid']}/240 | "
                f"{f(st['mean_v']*1e3)} ± {f(st['sample_std_v']*1e3)} | "
                f"{f(st['min_v']*1e3)}–{f(st['max_v']*1e3)} | "
                f"{f(p['p05']*1e3)} / {f(p['p25']*1e3)} / {f(st['median_v']*1e3)} / "
                f"{f(p['p75']*1e3)} / {f(p['p95']*1e3)} |"
            )
    lines.extend([
        "",
        "| Dimensão | Modo | TT nominal (mV, N=1) | SS nominal (mV, N=1) | FF nominal (mV, N=1) |",
        "|---|---|---:|---:|---:|",
    ])
    for dimension in ("8x8", "32x8"):
        for mode in ("hold", "read"):
            values = []
            for corner in ("tt", "ss", "ff"):
                st = snm_stats(snm[dimension]["nominal"], f"{mode}/{corner}")["statistics"]
                values.append(f(st["mean_v"] * 1e3))
            lines.append(f"| {dimension.replace('x','×')} | {mode.title()} | " + " | ".join(values) + " |")
    lines.extend([
        "",
        "Nominal não é distribuição: há somente uma observação por condição. O Monte Carlo chega ao N≥200 pedido na proposta para 8×8/32×8, mas somente para a bitcell central, TT mismatch e método clamped descrito. Não demonstra qualificação PVT de SNM nem yield do macro.",
        "",
        "![Resumo empírico de percentis SNM](phase3_m3_snm_percentiles_20261201.svg)",
        "",
        "As barras representam P05–P95 e P25–P75, com mediana marcada; são estatísticas dos summaries hash-bound, não histogramas dos samples individuais.",
        "",
        "## Cobertura, limites e gate M3",
        "",
        "- **4×8:** métricas de timing/energia/potência em TT/SS/FF sob uma condição nominal; não há sweep acordado de tensão, temperatura, slew/carga, margens públicas completas de setup/hold ou cobertura de todos os controles/arcos. O export possui 304/1.123 observações sem valor, tratadas como `NOT_CHARACTERIZED`.",
        "- **8×8:** PEX pública passou o gate estrutural RC, mas a função pública completa ainda está pendente; os resultados SNM são da bitcell central extraída, não da macro elétrica integrada.",
        "- **32×8:** sem conclusão de PEX/função pública no checkpoint utilizado; os resultados SNM são somente da bitcell central extraída, não qualificam o macro.",
        "- **SNM 8×8/32×8:** nominal Hold/Read em TT/SS/FF com N=1, e mismatch TT com N=240 por modo. São campanhas clamped; o método/representatividade ainda aguardam revisão e aceite.",
        "- **Liberty:** há um emissor experimental `tools/phase3_p5_read_liberty.py` para arcos CLK-fall→DATA da 4×8 v6 em um ponto nominal. Ele omite arcs sem transição e declara explicitamente que não é qualificado; não emite potência, setup/hold, controles nem views 8×8/16×8/32×8. Ainda não existe emissor SRAM qualificado nem `.lib` caracterizada para a faixa. O arquivo de interface não caracterizada usado em etapas anteriores também não atende a este gate.",
        "- **M3 da proposta:** entrega é relatório de caracterização e `.lib` simplificada gerada automaticamente; gate permanece **ABERTO** até aprovar domínio/método, completar arcos e potência requeridos, aceitar o escopo SNM com N≥200 para 8×8/32×8, emitir/validar a Liberty piloto de 4×8 e comparar STA × SPICE sob tolerância aprovada. O emissor atual é apenas experimental e de leitura CLK-fall→DATA em um ponto nominal. Este relatório parcial não altera `NOT_CHARACTERIZED` nem `signoff_achieved=false`.",
        "- **M4 da proposta (separado):** exige as quatro configurações 4/8/16/32×8 com GDSII, LEF, Verilog e Liberty simplificada, além de DRC/LVS limpos. A conclusão M3 não substitui este gate dimensional; M4 também permanece aberto.",
        "",
        "## Proveniência e regeneração",
        "",
        f"- Export: `{METRICS.relative_to(ROOT)}` — SHA-256 `{sha256(METRICS)}`; manifesto `{EXPORT_MANIFEST.relative_to(ROOT)}` — SHA-256 `{sha256(EXPORT_MANIFEST)}`; {len(export_manifest['sources'])} hashes de fontes validados.",
        "- SNM: `build/phase6_array_snm_20261129/{8x8,32x8}/{nominal,mismatch}/{manifest,summary}.json` e 972 resultados `.../{mode}/{seed}/result.json`; cada resultado liga seus hashes de onda, bench e log. Os hashes e as contagens detalhadas constam no JSON de proveniência ao lado deste relatório.",
        "- Regenerar: `python3 tools/phase3_generate_m3_partial.py`; conferir sem escrita: `python3 tools/phase3_generate_m3_partial.py --check`.",
        "",
    ])
    return "\n".join(lines)


def percentile_svg(snm):
    width, height = 920, 410
    left, right = 250, 870
    lo, hi = 0.34, 0.72
    x = lambda value: left + (value - lo) * (right - left) / (hi - lo)
    rows = []
    labels = []
    y = 80
    for dimension in ("8x8", "32x8"):
        for mode in ("hold", "read"):
            st = snm_stats(snm[dimension]["mismatch"], f"{mode}/tt_mm")["statistics"]
            p = st["percentiles_v"]
            rows.append((y, p["p05"], p["p25"], st["median_v"], p["p75"], p["p95"]))
            labels.append((y, f"{dimension.replace('x','×')} {mode.title()}"))
            y += 78
        y += 12
    svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" viewBox="0 0 {width} {height}">',
           '<rect width="100%" height="100%" fill="white"/>',
           '<text x="30" y="32" font-family="sans-serif" font-size="19" font-weight="bold">TT mismatch SNM percentiles (V)</text>',
           '<text x="30" y="55" font-family="sans-serif" font-size="12">P05–P95 whiskers; P25–P75 box; median line. Summary statistics only.</text>']
    for tick in range(35, 71, 5):
        value = tick / 100
        xx = x(value)
        svg.append(f'<line x1="{xx:.1f}" y1="65" x2="{xx:.1f}" y2="355" stroke="#ddd"/>')
        svg.append(f'<text x="{xx:.1f}" y="380" text-anchor="middle" font-family="sans-serif" font-size="12">{value:.2f}</text>')
    for row, label in zip(rows, labels):
        yy, p05, p25, med, p75, p95 = row
        color = "#2864a8" if "Hold" in label[1] else "#c26025"
        svg.append(f'<text x="25" y="{yy+5}" font-family="sans-serif" font-size="14">{label[1]}</text>')
        svg.append(f'<line x1="{x(p05):.1f}" y1="{yy}" x2="{x(p95):.1f}" y2="{yy}" stroke="{color}" stroke-width="2"/>')
        svg.append(f'<line x1="{x(p05):.1f}" y1="{yy-6}" x2="{x(p05):.1f}" y2="{yy+6}" stroke="{color}"/>')
        svg.append(f'<line x1="{x(p95):.1f}" y1="{yy-6}" x2="{x(p95):.1f}" y2="{yy+6}" stroke="{color}"/>')
        svg.append(f'<rect x="{x(p25):.1f}" y="{yy-12}" width="{x(p75)-x(p25):.1f}" height="24" fill="{color}" fill-opacity="0.25" stroke="{color}"/>')
        svg.append(f'<line x1="{x(med):.1f}" y1="{yy-12}" x2="{x(med):.1f}" y2="{yy+12}" stroke="{color}" stroke-width="3"/>')
    svg.append('<text x="560" y="402" text-anchor="middle" font-family="sans-serif" font-size="12">SNM (V)</text>')
    svg.append('</svg>')
    return "\n".join(svg) + "\n"


def build_receipt(export_manifest, snm):
    hashes = {
        "metrics_csv": sha256(METRICS),
        "export_manifest": sha256(EXPORT_MANIFEST),
    }
    for dimension in ("8x8", "32x8"):
        for kind in ("nominal", "mismatch"):
            hashes[f"{dimension}_{kind}_manifest"] = snm[dimension][kind]["manifest_sha256"]
            hashes[f"{dimension}_{kind}_summary"] = snm[dimension][kind]["summary_sha256"]
    result_counts = sum(snm[d][k]["result_count"] for d in ("8x8", "32x8")
                        for k in ("nominal", "mismatch"))
    artifact_links = sum(snm[d][k]["artifact_hash_links"] for d in ("8x8", "32x8")
                         for k in ("nominal", "mismatch"))
    return {
        "report_status": "PARTIAL_PROVISIONAL",
        "qualification": "NOT_CHARACTERIZED",
        "signoff_achieved": False,
        "export_manifest_status": export_manifest["status"],
        "export_rows": export_manifest["row_count"],
        "export_missing": export_manifest["missing_value_count"],
        "validated_source_hash_count": len(export_manifest["sources"]),
        "snm_result_count": result_counts,
        "snm_artifact_hash_links": artifact_links,
        "snm_manifest_binding_links": 4,
        "snm_total_hash_links_audited": artifact_links + 4,
        "input_sha256": hashes,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="verify outputs without writing")
    args = parser.parse_args()
    REPORT_DIR.mkdir(parents=True, exist_ok=True)
    rows, export_manifest, snm = load_inputs()
    outputs = {
        REPORT: report_text(rows, export_manifest, snm),
        SNM_PLOT: percentile_svg(snm),
        RECEIPT: json.dumps(build_receipt(export_manifest, snm), indent=2, sort_keys=True) + "\n",
    }
    if args.check:
        errors = [str(path.relative_to(ROOT)) for path, content in outputs.items()
                  if not path.is_file() or path.read_text() != content]
        if errors:
            raise SystemExit("Output mismatch: " + ", ".join(errors))
        print(f"PASS: {len(outputs)} generated artifacts match sealed inputs")
    else:
        for path, content in outputs.items():
            path.write_text(content)
        print(f"Wrote {len(outputs)} artifacts under {REPORT_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
