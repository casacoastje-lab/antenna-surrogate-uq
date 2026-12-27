"""Baseline reproduction QA against the published simulated results."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from common import (
    BASELINE_REFERENCE_FILE,
    CLEAN_DIR,
    METADATA_DIR,
    PROCESSED_DIR,
    parse_optional_float,
    read_csv_dicts,
)
from metadata import (
    load_baseline_reference,
    load_outputs,
    load_simulations,
)
from responses import load_clean_response
from targets import (
    extract_all,
    threshold_crossing_down,
    threshold_crossing_up,
    value_at_frequency,
)

QA_COLUMNS = [
    "metric_id",
    "unit",
    "computed_value",
    "paper_value",
    "delta",
    "provisional_abs_tolerance",
    "status",
    "computation",
    "flags",
    "note",
]


def _fmt(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.10g}"


def _evaluate_computation(
    computation: str,
    rows: list[dict[str, float]],
    outputs: list[dict[str, str]],
    extraction: dict[str, Any],
) -> tuple[float | None, list[str]]:
    """Evaluate a baseline_reference_paper.csv computation string."""
    computation = computation.strip()
    if computation.startswith("target:"):
        target_id = computation.split(":", 1)[1].strip()
        value = extraction["values"].get(target_id)
        flags = list(extraction["flags"].get(target_id, []))
        if target_id not in extraction["values"]:
            flags.append(f"unknown_target:{target_id}")
        return value, flags

    if computation.startswith("interp:"):
        body = computation.split(":", 1)[1]
        if "@" not in body:
            raise ValueError(f"invalid interp computation: {computation!r}")
        column, freq_text = body.split("@", 1)
        column = column.strip()
        freq = float(freq_text)
        value = value_at_frequency(rows, column, freq)
        return value, ([] if value is not None else ["evaluation_frequency_outside_export"])

    for prefix, is_down in (("edge_down:", True), ("edge_up:", False)):
        if computation.startswith(prefix):
            body = computation[len(prefix):]
            parts = body.split("@")
            if len(parts) != 3:
                raise ValueError(f"invalid edge computation: {computation!r}")
            _column = parts[0].strip()
            window_parts = parts[1].split(":")
            if len(window_parts) != 3:
                raise ValueError(f"invalid edge window/threshold in: {computation!r}")
            window_low, window_high, threshold = (float(part) for part in window_parts)
            resonance_target = parts[2].strip()
            if resonance_target not in extraction["values"]:
                return None, [f"unknown_resonance_target:{resonance_target}"]
            if extraction["values"].get(resonance_target) is None:
                return None, ["source_target_unavailable"]
            index = extraction["resonance_index"].get(resonance_target)
            if index is None:
                return None, ["source_target_unavailable"]
            fn = threshold_crossing_down if is_down else threshold_crossing_up
            return fn(rows, index, window_low, window_high, threshold)

    raise ValueError(f"unsupported baseline QA computation: {computation!r}")


def build_baseline_qa(
    design_id: str,
    metadata_dir: str | Path = METADATA_DIR,
    processed_dir: str | Path = PROCESSED_DIR,
    clean_dir: str | Path | None = None,
) -> dict[str, Any]:
    metadata_dir = Path(metadata_dir)
    processed_dir = Path(processed_dir)
    clean_path = (Path(clean_dir) if clean_dir is not None else processed_dir / "clean") / f"{design_id}.csv"
    if not clean_path.exists():
        raise FileNotFoundError(
            f"cleaned baseline export not found: {clean_path}; place the raw CSV in data/raw/{design_id}.csv "
            "and run scripts/03_parse_exports.py first"
        )
    _headers, rows = load_clean_response(clean_path)
    outputs = load_outputs(metadata_dir)
    reference_rows = load_baseline_reference(metadata_dir)
    script_warnings: list[str] = []

    extraction = extract_all(rows, outputs)
    report_rows: list[dict[str, str]] = []
    counts = {"OK (provisional tolerance)": 0, "REVIEW": 0, "NO_DATA": 0, "other": 0}
    for ref in reference_rows:
        metric_id = ref["metric_id"]
        try:
            value, flags = _evaluate_computation(ref["computation"], rows, outputs, extraction)
        except ValueError as exc:
            value, flags = None, [f"computation_error:{exc}"]
        paper_value = float(ref["paper_value"])
        tolerance = parse_optional_float(
            ref.get("provisional_abs_tolerance", ""),
            "provisional_abs_tolerance",
            f"baseline_reference_paper.csv ({metric_id})",
        )
        delta = (value - paper_value) if value is not None else None
        if value is None:
            status = "NO_DATA"
        elif tolerance is None:
            status = "COMPUTED (no tolerance)"
        elif abs(delta) <= tolerance:
            status = "OK (provisional tolerance)"
        else:
            status = "REVIEW"
        if status in counts:
            counts[status] += 1
        else:
            counts["other"] += 1
        report_rows.append(
            {
                "metric_id": metric_id,
                "unit": ref["unit"],
                "computed_value": _fmt(value),
                "paper_value": _fmt(paper_value),
                "delta": _fmt(delta),
                "provisional_abs_tolerance": _fmt(tolerance),
                "status": status,
                "computation": ref["computation"],
                "flags": "|".join(flags),
                "note": ref.get("note", ""),
            }
        )

    # Optional export index / simulation metadata for the report.
    export_flags = ""
    export_index_path = processed_dir / "export_index.csv"
    if export_index_path.exists():
        try:
            _, index_rows = read_csv_dicts(export_index_path, ["design_id", "flags"])
            for row in index_rows:
                if row["design_id"] == design_id:
                    export_flags = row.get("flags", "")
                    break
        except ValueError as exc:
            script_warnings.append(f"could not read export_index.csv: {exc}")

    simulations = load_simulations(metadata_dir)
    sim_row = next((row for row in simulations if row["design_id"] == design_id), None)
    if sim_row is None:
        script_warnings.append(
            f"no row for {design_id} in data/metadata/simulations.csv; mesh/solver/convergence metadata missing"
        )
        convergence_ok = ""
    else:
        convergence_ok = sim_row.get("convergence_ok", "").strip().lower()
        if convergence_ok != "yes":
            script_warnings.append(
                f"convergence_ok is {sim_row.get('convergence_ok', '')!r} for {design_id}; Gate 1 requires an explicit convergence check"
            )

    freqs = [row["freq_GHz"] for row in rows]
    lines: list[str] = []
    lines.append("Baseline QA report")
    lines.append(f"Design ID: {design_id}")
    lines.append(f"Clean response: {clean_path} ({len(rows)} points, {freqs[0]:.6g}-{freqs[-1]:.6g} GHz)")
    lines.append(f"Export parser flags: {export_flags if export_flags else 'none'}")
    lines.append("")
    lines.append("Simulation manifest (data/metadata/simulations.csv):")
    if sim_row is None:
        lines.append("  [MISSING] no metadata row found; fill simulator, solver, mesh_cells, air_domain_mm, convergence_ok, runtime_min.")
    else:
        for key in ("simulator", "simulator_version", "solver", "mesh_cells", "air_domain_mm", "runtime_min", "convergence_ok", "run_date", "operator", "notes"):
            value = sim_row.get(key, "")
            lines.append(f"  {key}: {value if value else '(blank)'}")
    lines.append("")
    lines.append("Extracted targets and QA flags:")
    for target in outputs:
        tid = target["target_id"]
        value = extraction["values"].get(tid)
        flags = extraction["flags"].get(tid, [])
        flag_text = " flag=" + "|".join(flags) if flags else ""
        lines.append(f"  {tid}: {_fmt(value) if value is not None else 'MISSING'} {target['unit']}{flag_text}")
    lines.append("")
    lines.append("Comparison with Anwar 2026 dual-band paper (simulated results):")
    for row in report_rows:
        lines.append(
            f"  {row['metric_id']}: computed={row['computed_value'] or 'MISSING'} "
            f"paper={row['paper_value']} delta={row['delta'] or 'n/a'} "
            f"tol=+/-{row['provisional_abs_tolerance'] or 'n/a'} [{row['status']}]"
            + (f" flags={row['flags']}" if row["flags"] else "")
        )
    lines.append("")
    lines.append(
        "Summary: "
        f"{counts['OK (provisional tolerance)']} OK (provisional), "
        f"{counts['REVIEW']} REVIEW, {counts['NO_DATA']} NO_DATA, {counts['other']} other"
    )
    lines.append(
        "NOTE: these tolerances are provisional screening values only. Final baseline acceptance "
        "thresholds and the air-domain/mesh convergence decision must be agreed with Anwar before Gate 1 sign-off."
    )
    if script_warnings:
        lines.append("")
        lines.append("Warnings:")
        for warning in script_warnings:
            lines.append(f"  - {warning}")
    summary_text = "\n".join(lines) + "\n"
    return {
        "design_id": design_id,
        "report_rows": report_rows,
        "counts": counts,
        "warnings": script_warnings,
        "summary_text": summary_text,
        "extraction": extraction,
    }
