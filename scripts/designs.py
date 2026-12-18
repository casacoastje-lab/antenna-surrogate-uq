"""Design-table construction and validation (OAT and future LHS requests)."""
from __future__ import annotations

import math
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

from common import DESIGN_DIR, parse_optional_float, read_csv_dicts, write_csv
from metadata import (
    DESIGN_BASE_REQUIRED,
    DESIGN_ID_RE,
    active_parameters,
    fixed_value_map,
    load_fixed_parameters,
    load_parameters,
)

DESIGN_HEAD = ["design_id", "stage", "sample_type", "varied_param", "level"]
DESIGN_TAIL = ["s_derived_mm", "p_fixed_mm"]


def design_columns(parameters: list[dict[str, str]]) -> list[str]:
    return DESIGN_HEAD + [row["column"] for row in active_parameters(parameters)] + DESIGN_TAIL


def _decimal(value: str, field_name: str) -> Decimal:
    try:
        parsed = Decimal(str(value).strip())
    except (InvalidOperation, ValueError) as exc:
        raise ValueError(f"{field_name}: expected a decimal number, got {value!r}") from exc
    if not parsed.is_finite():
        raise ValueError(f"{field_name}: expected a finite number, got {value!r}")
    return parsed


def format_decimal(value: Decimal) -> str:
    """Plain decimal string without exponent or unnecessary trailing zeros."""
    text = format(value, "f")
    if "." in text:
        text = text.rstrip("0").rstrip(".")
    return text or "0"


def derived_spacing_text(a_value: str, pitch_value: str) -> str:
    spacing = _decimal(pitch_value, "mesh_pitch_mm") - _decimal(a_value, "a_mm")
    return format_decimal(spacing)


def _pitch_text(fixed_rows: list[dict[str, str]]) -> str:
    for row in fixed_rows:
        if row["const_id"] == "mesh_pitch_mm":
            return row["value"]
    raise ValueError("fixed_parameters.csv: mesh_pitch_mm is required")


def _mesh_aperture_column(parameters: list[dict[str, str]]) -> dict[str, str]:
    for row in active_parameters(parameters):
        if row["symbol"] == "a":
            return row
    raise ValueError("parameters.csv: an active parameter with symbol 'a' (mesh aperture) is required")


def build_oat_rows(
    parameters: list[dict[str, str]],
    fixed_rows: list[dict[str, str]],
) -> list[dict[str, str]]:
    """Build the 1 + 2*N OAT request table from provisional/final metadata."""
    active = active_parameters(parameters)
    a_param = _mesh_aperture_column(parameters)
    pitch_value = _pitch_text(fixed_rows)
    rows: list[dict[str, str]] = []

    nominal = {
        "design_id": "BASE-000-NOMINAL",
        "stage": "oat",
        "sample_type": "nominal",
        "varied_param": "NONE",
        "level": "nominal",
    }
    for param in active:
        nominal[param["column"]] = param["baseline"]
    nominal["s_derived_mm"] = derived_spacing_text(nominal[a_param["column"]], pitch_value)
    nominal["p_fixed_mm"] = pitch_value
    rows.append(nominal)

    for index, param in enumerate(active, start=1):
        for level in ("low", "high"):
            row = {
                "design_id": f"OAT-{index:03d}-{param['symbol']}-{level.upper()}",
                "stage": "oat",
                "sample_type": "oat_one_at_a_time",
                "varied_param": param["symbol"],
                "level": level,
            }
            for other in active:
                row[other["column"]] = other["baseline"]
            row[param["column"]] = param[level]
            row["s_derived_mm"] = derived_spacing_text(row[a_param["column"]], pitch_value)
            row["p_fixed_mm"] = pitch_value
            rows.append(row)
    return rows


def validate_design_rows(
    rows: list[dict[str, str]],
    headers: list[str],
    parameters: list[dict[str, str]],
    fixed_rows: list[dict[str, str]],
    check_oat_structure: bool | None = None,
) -> tuple[list[str], list[str]]:
    """Validate a design request table. Returns (errors, warnings)."""
    errors: list[str] = []
    warnings: list[str] = []
    active = active_parameters(parameters)
    columns = design_columns(parameters)
    missing = [column for column in columns if column not in headers]
    if missing:
        return [f"design table missing columns: {', '.join(missing)}"], warnings
    if not rows:
        return ["design table contains no rows"], warnings

    fixed_values = fixed_value_map(fixed_rows)
    pitch = fixed_values.get("mesh_pitch_mm")
    if pitch is None:
        return ["fixed_parameters.csv: mesh_pitch_mm is missing or non-numeric"], warnings
    try:
        a_column = _mesh_aperture_column(parameters)["column"]
    except ValueError as exc:
        return [str(exc)], warnings

    bounds: dict[str, tuple[float, float, float, str]] = {}
    for param in active:
        bounds[param["column"]] = (
            float(param["low"]),
            float(param["baseline"]),
            float(param["high"]),
            param["symbol"],
        )

    seen_ids: set[str] = set()
    parsed_rows: list[dict[str, Any]] = []
    for index, row in enumerate(rows, start=2):
        did = row.get("design_id", "")
        where = f"design row {index} ({did or '?'})"
        if not did:
            errors.append(f"{where}: design_id is empty")
        elif not DESIGN_ID_RE.match(did):
            errors.append(f"{where}: design_id contains unsupported characters: {did!r}")
        elif did in seen_ids:
            errors.append(f"{where}: duplicate design_id {did!r}")
        seen_ids.add(did)
        for field_name in ("stage", "sample_type", "varied_param", "level"):
            if not row.get(field_name, ""):
                errors.append(f"{where}: {field_name} is empty")

        try:
            row_pitch = float(row["p_fixed_mm"])
            if not math.isfinite(row_pitch) or abs(row_pitch - pitch) > 1e-9:
                errors.append(
                    f"{where}: p_fixed_mm={row['p_fixed_mm']!r} does not match fixed mesh_pitch_mm={pitch}"
                )
        except ValueError:
            errors.append(f"{where}: p_fixed_mm is not numeric: {row.get('p_fixed_mm')!r}")

        values: dict[str, float] = {}
        for column, (low, baseline, high, symbol) in bounds.items():
            try:
                value = float(row[column])
                if not math.isfinite(value):
                    raise ValueError("non-finite")
            except (TypeError, ValueError):
                errors.append(
                    f"{where}: {column} ({symbol}) is not numeric: {row.get(column)!r}"
                )
                continue
            values[column] = value
            if value < low - 1e-9 or value > high + 1e-9:
                errors.append(
                    f"{where}: {column} ({symbol}) = {value} is outside [{low}, {high}]"
                )

        try:
            a_value = float(row[a_column])
            reported_spacing = float(row["s_derived_mm"])
            expected_spacing = pitch - a_value
            if not math.isfinite(reported_spacing):
                raise ValueError("non-finite")
            if abs(reported_spacing - expected_spacing) > 1e-9:
                errors.append(
                    f"{where}: s_derived_mm={row['s_derived_mm']!r} inconsistent with p-a={expected_spacing}; "
                    "mesh pitch is fixed and spacing must equal p - a"
                )
            if expected_spacing <= 0:
                errors.append(f"{where}: mesh spacing p - a must be positive")
        except (TypeError, ValueError):
            errors.append(f"{where}: s_derived_mm or a_mm is not numeric")

        parsed_rows.append(
            {
                "design_id": did,
                "stage": row["stage"],
                "sample_type": row["sample_type"],
                "varied_param": row["varied_param"],
                "level": row["level"],
                "values": values,
            }
        )

    stages = {row["stage"] for row in rows}
    if check_oat_structure is None:
        check_oat_structure = stages == {"oat"}
    if check_oat_structure:
        expected_count = 1 + 2 * len(active)
        if len(rows) != expected_count:
            errors.append(
                f"OAT table must have exactly {expected_count} rows (nominal + low/high for "
                f"{len(active)} active inputs); found {len(rows)}"
            )
        nominal_rows = [row for row in parsed_rows if row["level"] == "nominal"]
        if len(nominal_rows) != 1:
            errors.append(f"OAT table must contain exactly one nominal row; found {len(nominal_rows)}")
        for nominal in nominal_rows:
            if nominal["design_id"] != "BASE-000-NOMINAL":
                warnings.append(
                    f"nominal design_id is {nominal['design_id']!r}; baseline QA defaults to 'BASE-000-NOMINAL'"
                )
            if nominal["varied_param"] != "NONE" or nominal["sample_type"] != "nominal":
                errors.append("nominal OAT row must have sample_type='nominal' and varied_param='NONE'")
            for param in active:
                column = param["column"]
                if column in nominal["values"] and abs(
                    nominal["values"][column] - float(param["baseline"])
                ) > 1e-9:
                    errors.append(
                        f"OAT nominal row has {column}={nominal['values'][column]}, expected baseline {param['baseline']}"
                    )

        for param in active:
            symbol = param["symbol"]
            column = param["column"]
            matching = [
                row for row in parsed_rows if row["varied_param"] == symbol and row["level"] in {"low", "high"}
            ]
            if len(matching) != 2:
                errors.append(
                    f"OAT table must contain exactly two rows (low, high) for parameter {symbol}; found {len(matching)}"
                )
            for row in matching:
                expected_value = float(param[row["level"]])
                actual = row["values"].get(column)
                if actual is None or abs(actual - expected_value) > 1e-9:
                    errors.append(
                        f"OAT row {row['design_id']}: {column}={actual}, expected {param[row['level']]} for level {row['level']}"
                    )
                for other in active:
                    if other["symbol"] == symbol:
                        continue
                    other_value = row["values"].get(other["column"])
                    if other_value is None or abs(other_value - float(other["baseline"])) > 1e-9:
                        errors.append(
                            f"OAT row {row['design_id']}: non-varied input {other['symbol']} must stay at baseline"
                        )
        recognized = set()
        for row in parsed_rows:
            if row["level"] == "nominal":
                recognized.add(row["design_id"])
            elif row["varied_param"] in {param["symbol"] for param in active} and row["level"] in {"low", "high"}:
                recognized.add(row["design_id"])
            else:
                errors.append(
                    f"unexpected OAT row {row['design_id']}: varied_param={row['varied_param']!r}, level={row['level']!r}"
                )
        extra = [row["design_id"] for row in parsed_rows if row["design_id"] not in recognized]
        if extra:
            errors.append(f"unrecognized OAT rows: {', '.join(extra)}")
    elif "oat" in stages and len(stages) > 1:
        errors.append("cannot mix stage='oat' with other stages in one design table")

    return errors, warnings


def validate_design_file(
    path: str | Path,
    parameters: list[dict[str, str]],
    fixed_rows: list[dict[str, str]],
    check_oat_structure: bool | None = None,
) -> tuple[list[str], list[str], list[dict[str, str]]]:
    columns = design_columns(parameters)
    try:
        headers, rows = read_csv_dicts(path, columns)
    except (FileNotFoundError, ValueError) as exc:
        return [str(exc)], [], []
    errors, warnings = validate_design_rows(rows, headers, parameters, fixed_rows, check_oat_structure)
    return errors, warnings, rows


def generate_oat_design(
    metadata_dir: str | Path,
    output_path: str | Path | None = None,
) -> tuple[Path, list[dict[str, str]]]:
    parameters = load_parameters(metadata_dir)
    fixed_rows = load_fixed_parameters(metadata_dir)
    rows = build_oat_rows(parameters, fixed_rows)
    errors, warnings = validate_design_rows(
        rows, design_columns(parameters), parameters, fixed_rows, check_oat_structure=True
    )
    if errors:
        raise ValueError("Generated OAT table failed validation:\n- " + "\n- ".join(errors))
    target_path = Path(output_path) if output_path is not None else Path(DESIGN_DIR) / "oat_requests.csv"
    write_csv(target_path, design_columns(parameters), rows)
    return target_path, rows
