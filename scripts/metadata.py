"""Load and validate the CSV metadata contract for the project."""
from __future__ import annotations

import math
import re
from pathlib import Path
from typing import Any

from common import (
    BASELINE_REFERENCE_FILE,
    FIXED_PARAMETERS_FILE,
    METADATA_DIR,
    OUTPUTS_FILE,
    PARAMETERS_FILE,
    SIMULATIONS_FILE,
    parse_optional_float,
    read_csv_dicts,
)

PARAMETER_REQUIRED = [
    "param_id",
    "symbol",
    "column",
    "name",
    "group",
    "unit",
    "baseline",
    "low",
    "high",
    "tolerance",
    "active",
    "status",
    "note",
]
FIXED_REQUIRED = ["const_id", "symbol", "name", "value", "unit", "status", "source", "note"]
OUTPUT_REQUIRED = [
    "target_id",
    "unit",
    "role",
    "method",
    "source_column",
    "source_target",
    "window_low_GHz",
    "window_high_GHz",
    "threshold_dB",
    "bound_freq_GHz",
    "scale",
    "status",
    "definition",
    "note",
]
SIMULATION_REQUIRED = [
    "design_id",
    "stage",
    "simulator",
    "simulator_version",
    "solver",
    "mesh_cells",
    "air_domain_mm",
    "runtime_min",
    "convergence_ok",
    "run_date",
    "operator",
    "raw_file",
    "notes",
]
REFERENCE_REQUIRED = [
    "metric_id",
    "unit",
    "paper_value",
    "provisional_abs_tolerance",
    "status",
    "source",
    "computation",
    "note",
]
DESIGN_BASE_REQUIRED = [
    "design_id",
    "stage",
    "sample_type",
    "varied_param",
    "level",
    "s_derived_mm",
    "p_fixed_mm",
]

ALLOWED_PARAM_GROUPS = {"geometry", "mesh", "material"}
ALLOWED_PARAM_STATUS = {"provisional", "confirmed", "retired"}
ALLOWED_FIXED_STATUS = {"paper", "agreed", "provisional", "confirmed", "retired"}
ALLOWED_OUTPUT_ROLES = {"primary", "secondary"}
ALLOWED_OUTPUT_STATUS = {"provisional", "confirmed", "retired"}
ALLOWED_REFERENCE_STATUS = {"provisional", "confirmed", "retired"}
ALLOWED_OUTPUT_METHODS = {
    "min_s11_freq",
    "min_s11_value",
    "max_s11_in_band",
    "threshold_crossing_lower",
    "threshold_crossing_upper",
    "interp_at_freq",
    "margin_below_bound",
    "margin_above_bound",
}
RESPONSE_COLUMNS_FOR_INTERP = {"S11_dB", "realized_gain_dBi", "radiation_efficiency_pct"}
IDENTIFIER_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
DESIGN_ID_RE = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._-]*$")


def load_parameters(metadata_dir: str | Path = METADATA_DIR) -> list[dict[str, str]]:
    _, rows = read_csv_dicts(Path(metadata_dir) / PARAMETERS_FILE, PARAMETER_REQUIRED)
    return rows


def load_fixed_parameters(metadata_dir: str | Path = METADATA_DIR) -> list[dict[str, str]]:
    _, rows = read_csv_dicts(Path(metadata_dir) / FIXED_PARAMETERS_FILE, FIXED_REQUIRED)
    return rows


def load_outputs(metadata_dir: str | Path = METADATA_DIR) -> list[dict[str, str]]:
    _, rows = read_csv_dicts(Path(metadata_dir) / OUTPUTS_FILE, OUTPUT_REQUIRED)
    return rows


def load_simulations(metadata_dir: str | Path = METADATA_DIR) -> list[dict[str, str]]:
    _, rows = read_csv_dicts(Path(metadata_dir) / SIMULATIONS_FILE, SIMULATION_REQUIRED)
    return rows


def load_baseline_reference(metadata_dir: str | Path = METADATA_DIR) -> list[dict[str, str]]:
    _, rows = read_csv_dicts(Path(metadata_dir) / BASELINE_REFERENCE_FILE, REFERENCE_REQUIRED)
    return rows


def active_parameters(parameters: list[dict[str, str]]) -> list[dict[str, str]]:
    return [row for row in parameters if row["active"].lower() == "yes"]


def fixed_value_map(fixed_rows: list[dict[str, str]]) -> dict[str, float]:
    values: dict[str, float] = {}
    for row in fixed_rows:
        try:
            values[row["const_id"]] = float(row["value"])
        except (TypeError, ValueError):
            continue
    return values


def _finite(value: float) -> bool:
    return isinstance(value, (int, float)) and math.isfinite(value)


def _validate_parameters(rows: list[dict[str, str]], fixed_rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    ids: set[str] = set()
    symbols: set[str] = set()
    columns: set[str] = set()
    for index, row in enumerate(rows, start=2):
        where = f"parameters.csv row {index} ({row.get('param_id', '?')})"
        pid = row["param_id"]
        if not pid:
            errors.append(f"{where}: param_id is empty")
        elif pid in ids:
            errors.append(f"{where}: duplicate param_id {pid!r}")
        ids.add(pid)
        symbol = row["symbol"]
        if not symbol:
            errors.append(f"{where}: symbol is empty")
        elif symbol in symbols:
            errors.append(f"{where}: duplicate symbol {symbol!r}")
        symbols.add(symbol)
        column = row["column"]
        if not IDENTIFIER_RE.match(column):
            errors.append(f"{where}: column {column!r} is not a valid CSV identifier")
        elif column in columns:
            errors.append(f"{where}: duplicate column {column!r}")
        columns.add(column)
        if not row["name"]:
            errors.append(f"{where}: name is empty")
        if row["group"] not in ALLOWED_PARAM_GROUPS:
            errors.append(f"{where}: group {row['group']!r} not in {sorted(ALLOWED_PARAM_GROUPS)}")
        if not row["unit"]:
            errors.append(f"{where}: unit is empty")
        if row["active"].lower() not in {"yes", "no"}:
            errors.append(f"{where}: active must be yes or no, got {row['active']!r}")
        if row["status"] not in ALLOWED_PARAM_STATUS:
            errors.append(f"{where}: status {row['status']!r} not in {sorted(ALLOWED_PARAM_STATUS)}")
        try:
            baseline = float(row["baseline"])
            low = float(row["low"])
            high = float(row["high"])
            if not (_finite(baseline) and _finite(low) and _finite(high)):
                raise ValueError("non-finite number")
            if not (low < baseline < high):
                errors.append(f"{where}: require low < baseline < high, got {low}, {baseline}, {high}")
            tolerance = parse_optional_float(row["tolerance"], "tolerance", where)
            if tolerance is not None and tolerance < 0:
                errors.append(f"{where}: tolerance must be non-negative")
        except ValueError as exc:
            errors.append(f"{where}: {exc}")
    if not any(row["active"].lower() == "yes" for row in rows):
        errors.append("parameters.csv: at least one active parameter is required")

    fixed = fixed_value_map(fixed_rows)
    for required_id in ("mesh_pitch_mm", "mesh_nx", "mesh_ny"):
        if required_id not in fixed:
            errors.append(f"fixed_parameters.csv: required numeric entry {required_id!r} is missing")
    pitch = fixed.get("mesh_pitch_mm")
    if pitch is not None and pitch <= 0:
        errors.append("fixed_parameters.csv: mesh_pitch_mm must be positive")
    if pitch is not None:
        for row in rows:
            where = f"parameters.csv ({row['param_id']})"
            try:
                low = float(row["low"])
                high = float(row["high"])
            except ValueError:
                continue
            if row["group"] == "mesh" and not (0 < low and high < pitch):
                errors.append(
                    f"{where}: mesh aperture must satisfy 0 < low and high < mesh_pitch_mm ({pitch}); got {low}..{high}"
                )
    return errors, warnings


def _validate_fixed(rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    ids: set[str] = set()
    for index, row in enumerate(rows, start=2):
        cid = row["const_id"]
        where = f"fixed_parameters.csv row {index} ({cid or '?'})"
        if not cid:
            errors.append(f"{where}: const_id is empty")
        elif cid in ids:
            errors.append(f"{where}: duplicate const_id {cid!r}")
        ids.add(cid)
        if not row["name"]:
            errors.append(f"{where}: name is empty")
        if not row["unit"]:
            errors.append(f"{where}: unit is empty")
        if row["status"] not in ALLOWED_FIXED_STATUS:
            errors.append(f"{where}: status {row['status']!r} not in {sorted(ALLOWED_FIXED_STATUS)}")
        try:
            value = float(row["value"])
            if not _finite(value):
                raise ValueError("non-finite value")
        except ValueError as exc:
            errors.append(f"{where}: value must be numeric ({exc})")
        if not row["source"]:
            warnings.append(f"{where}: source is empty")
    for required_id in ("mesh_nx", "mesh_ny"):
        if required_id in ids:
            value = fixed_value_map(rows).get(required_id)
            if value is not None and (value <= 0 or abs(value - round(value)) > 1e-9):
                errors.append(f"fixed_parameters.csv: {required_id} must be a positive integer")
    return errors, warnings


def _validate_outputs(rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    by_id: dict[str, dict[str, str]] = {}
    for index, row in enumerate(rows, start=2):
        tid = row["target_id"]
        where = f"outputs.csv row {index} ({tid or '?'})"
        if not IDENTIFIER_RE.match(tid):
            errors.append(f"{where}: target_id must be a valid identifier")
        elif tid in by_id:
            errors.append(f"{where}: duplicate target_id {tid!r}")
        else:
            by_id[tid] = row
        if not row["unit"]:
            errors.append(f"{where}: unit is empty")
        if row["role"] not in ALLOWED_OUTPUT_ROLES:
            errors.append(f"{where}: role {row['role']!r} not in {sorted(ALLOWED_OUTPUT_ROLES)}")
        if row["method"] not in ALLOWED_OUTPUT_METHODS:
            errors.append(f"{where}: method {row['method']!r} not in {sorted(ALLOWED_OUTPUT_METHODS)}")
        if row["status"] not in ALLOWED_OUTPUT_STATUS:
            errors.append(f"{where}: status {row['status']!r} not in {sorted(ALLOWED_OUTPUT_STATUS)}")
        if not row["definition"]:
            errors.append(f"{where}: definition is empty")
    if not any(row["role"] == "primary" for row in rows):
        errors.append("outputs.csv: at least one primary target is required")

    numeric_fields = {
        "window_low_GHz": "Window low",
        "window_high_GHz": "Window high",
        "threshold_dB": "threshold",
        "bound_freq_GHz": "bound frequency",
        "scale": "scale",
    }
    parsed: dict[str, dict[str, float | None]] = {}
    for tid, row in by_id.items():
        where = f"outputs.csv ({tid})"
        values: dict[str, float | None] = {}
        for field_name, label in numeric_fields.items():
            try:
                values[field_name] = parse_optional_float(row[field_name], label, where)
            except ValueError as exc:
                errors.append(str(exc))
                values[field_name] = None
        parsed[tid] = values

    def positive(value: float | None) -> bool:
        return value is not None and math.isfinite(value) and value > 0

    for tid, row in by_id.items():
        where = f"outputs.csv ({tid})"
        method = row["method"]
        vals = parsed[tid]
        window_low = vals["window_low_GHz"]
        window_high = vals["window_high_GHz"]
        if method in {"min_s11_freq", "min_s11_value", "max_s11_in_band"}:
            if not (positive(window_low) and positive(window_high) and window_low < window_high):
                errors.append(f"{where}: {method} requires numeric window_low_GHz < window_high_GHz > 0")
        elif method in {"threshold_crossing_lower", "threshold_crossing_upper"}:
            if not (positive(window_low) and positive(window_high) and window_low < window_high):
                errors.append(f"{where}: {method} requires numeric window_low_GHz < window_high_GHz > 0")
            if vals["threshold_dB"] is None:
                errors.append(f"{where}: {method} requires threshold_dB")
            source_target = row["source_target"]
            if source_target not in by_id:
                errors.append(f"{where}: source_target {source_target!r} does not exist")
            elif by_id[source_target]["method"] != "min_s11_freq":
                errors.append(f"{where}: source_target must reference a min_s11_freq target")
        elif method == "interp_at_freq":
            if row["source_column"] not in RESPONSE_COLUMNS_FOR_INTERP:
                errors.append(
                    f"{where}: source_column must be one of {sorted(RESPONSE_COLUMNS_FOR_INTERP)}"
                )
            if not positive(vals["bound_freq_GHz"]):
                errors.append(f"{where}: interp_at_freq requires positive bound_freq_GHz (evaluation frequency)")
        elif method in {"margin_below_bound", "margin_above_bound"}:
            source_target = row["source_target"]
            if source_target not in by_id:
                errors.append(f"{where}: source_target {source_target!r} does not exist")
            elif by_id[source_target]["method"] not in {"threshold_crossing_lower", "threshold_crossing_upper"}:
                errors.append(f"{where}: source_target must reference a threshold-crossing edge target")
            if not positive(vals["bound_freq_GHz"]):
                errors.append(f"{where}: {method} requires positive bound_freq_GHz")
            if not positive(vals["scale"]):
                errors.append(f"{where}: {method} requires positive scale")

    # Dependency cycle check.
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(tid: str) -> bool:
        if tid in visited:
            return True
        if tid in visiting:
            return False
        visiting.add(tid)
        parent = by_id[tid]["source_target"]
        if parent and parent in by_id and not visit(parent):
            return False
        visiting.remove(tid)
        visited.add(tid)
        return True

    for tid in by_id:
        if not visit(tid):
            errors.append(f"outputs.csv: dependency cycle involving target {tid!r}")
            break
    return errors, warnings


def _validate_simulations(rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    ids: set[str] = set()
    for index, row in enumerate(rows, start=2):
        did = row["design_id"]
        where = f"simulations.csv row {index} ({did or '?'})"
        if not did:
            errors.append(f"{where}: design_id is empty")
        elif did in ids:
            errors.append(f"{where}: duplicate design_id {did!r}")
        ids.add(did)
        if row["convergence_ok"] not in {"yes", "no", "", "unknown"}:
            errors.append(f"{where}: convergence_ok must be yes, no, unknown or blank")
        try:
            runtime = parse_optional_float(row["runtime_min"], "runtime_min", where)
            if runtime is not None and runtime < 0:
                errors.append(f"{where}: runtime_min must be non-negative")
        except ValueError as exc:
            errors.append(str(exc))
        if row["convergence_ok"].lower() == "yes" and not row["mesh_cells"]:
            warnings.append(f"{where}: convergence_ok=yes but mesh_cells is blank")
    return errors, warnings


def _validate_reference(rows: list[dict[str, str]]) -> tuple[list[str], list[str]]:
    errors: list[str] = []
    warnings: list[str] = []
    ids: set[str] = set()
    for index, row in enumerate(rows, start=2):
        mid = row["metric_id"]
        where = f"baseline_reference_paper.csv row {index} ({mid or '?'})"
        if not mid:
            errors.append(f"{where}: metric_id is empty")
        elif mid in ids:
            errors.append(f"{where}: duplicate metric_id {mid!r}")
        ids.add(mid)
        if row["status"] not in ALLOWED_REFERENCE_STATUS:
            errors.append(f"{where}: status {row['status']!r} not in {sorted(ALLOWED_REFERENCE_STATUS)}")
        try:
            value = float(row["paper_value"])
            if not _finite(value):
                raise ValueError("non-finite value")
            tolerance = parse_optional_float(
                row["provisional_abs_tolerance"], "provisional_abs_tolerance", where
            )
            if tolerance is not None and tolerance < 0:
                errors.append(f"{where}: provisional_abs_tolerance must be non-negative")
        except ValueError as exc:
            errors.append(f"{where}: {exc}")
        if not row["computation"]:
            errors.append(f"{where}: computation is empty")
    return errors, warnings


def validate_metadata(metadata_dir: str | Path = METADATA_DIR) -> tuple[list[str], list[str], dict[str, Any]]:
    """Validate all metadata CSVs.

    Returns (errors, warnings, summary). Warnings are non-fatal.
    """
    md = Path(metadata_dir)
    errors: list[str] = []
    warnings: list[str] = []
    summary: dict[str, Any] = {}

    def load(name: str, required: list[str], label: str) -> list[dict[str, str]] | None:
        try:
            _, rows = read_csv_dicts(md / name, required)
            return rows
        except (FileNotFoundError, ValueError) as exc:
            errors.append(f"{label}: {exc}")
            return None

    params = load(PARAMETERS_FILE, PARAMETER_REQUIRED, "parameters.csv")
    fixed = load(FIXED_PARAMETERS_FILE, FIXED_REQUIRED, "fixed_parameters.csv")
    outputs = load(OUTPUTS_FILE, OUTPUT_REQUIRED, "outputs.csv")
    simulations = load(SIMULATIONS_FILE, SIMULATION_REQUIRED, "simulations.csv")
    reference = load(BASELINE_REFERENCE_FILE, REFERENCE_REQUIRED, "baseline_reference_paper.csv")

    if params is not None and fixed is not None:
        e, w = _validate_parameters(params, fixed)
        errors.extend(e)
        warnings.extend(w)
        summary["n_parameters"] = len(params)
        summary["n_active_parameters"] = len(active_parameters(params))
    if fixed is not None:
        e, w = _validate_fixed(fixed)
        errors.extend(e)
        warnings.extend(w)
        summary["n_fixed_parameters"] = len(fixed)
    if outputs is not None:
        e, w = _validate_outputs(outputs)
        errors.extend(e)
        warnings.extend(w)
        summary["n_targets"] = len(outputs)
        summary["n_primary_targets"] = sum(1 for row in outputs if row["role"] == "primary")
        summary["n_secondary_targets"] = sum(1 for row in outputs if row["role"] == "secondary")
    if simulations is not None:
        e, w = _validate_simulations(simulations)
        errors.extend(e)
        warnings.extend(w)
        summary["n_simulation_rows"] = len(simulations)
    if reference is not None:
        e, w = _validate_reference(reference)
        errors.extend(e)
        warnings.extend(w)
        summary["n_baseline_metrics"] = len(reference)
    return errors, warnings, summary
