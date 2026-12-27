"""Validation and cleaning of simulator response exports (one CSV per design)."""
from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from common import read_csv_dicts, write_csv

CANONICAL_COLUMNS = ["freq_GHz", "S11_dB", "realized_gain_dBi", "radiation_efficiency_pct"]
OPTIONAL_COLUMNS = ["S11_real", "S11_imag"]
INDEX_COLUMNS = [
    "design_id",
    "raw_file",
    "n_rows",
    "freq_min_GHz",
    "freq_max_GHz",
    "min_step_GHz",
    "max_step_GHz",
    "monotonic_increasing",
    "flags",
    "clean_file",
]


def _fmt(value: float) -> str:
    return f"{value:.10g}"


def load_raw_response(path: str | Path) -> dict[str, Any]:
    """Validate a raw per-design response CSV and return cleaned rows plus diagnostics.

    Required columns: freq_GHz, S11_dB, realized_gain_dBi, radiation_efficiency_pct.
    Optional columns: S11_real, S11_imag (both numeric and complete to be retained).
    """
    path = Path(path)
    headers, raw_rows = read_csv_dicts(path)
    missing = [column for column in CANONICAL_COLUMNS if column not in headers]
    if missing:
        raise ValueError(f"missing required response columns: {', '.join(missing)}")
    if not raw_rows:
        raise ValueError("export contains no data rows")

    flags: list[str] = []
    optional_present: list[str] = []
    optional_skipped: list[str] = []
    for column in OPTIONAL_COLUMNS:
        if column in headers:
            present = True
            for row in raw_rows:
                text = row.get(column, "")
                if text == "":
                    present = False
                    break
                try:
                    if not math.isfinite(float(text)):
                        present = False
                        break
                except ValueError:
                    present = False
                    break
            if present:
                optional_present.append(column)
            else:
                optional_skipped.append(column)
    if optional_skipped:
        flags.append("optional_complex_column_incomplete_or_non_numeric")

    parsed: list[dict[str, float]] = []
    original_freqs: list[float] = []
    for index, raw_row in enumerate(raw_rows, start=2):
        row: dict[str, float] = {}
        for column in CANONICAL_COLUMNS:
            text = raw_row.get(column, "")
            if text == "":
                raise ValueError(f"data row {index}: {column} is blank")
            try:
                value = float(text)
            except ValueError as exc:
                raise ValueError(f"data row {index}: {column} is not numeric: {text!r}") from exc
            if not math.isfinite(value):
                raise ValueError(f"data row {index}: {column} is not finite: {text!r}")
            row[column] = value
        for column in optional_present:
            text = raw_row.get(column, "")
            try:
                value = float(text)
            except ValueError as exc:
                raise ValueError(f"data row {index}: {column} is not numeric: {text!r}") from exc
            if not math.isfinite(value):
                raise ValueError(f"data row {index}: {column} is not finite: {text!r}")
            row[column] = value
        original_freqs.append(row["freq_GHz"])
        parsed.append(row)

    if len(parsed) < 2:
        raise ValueError("at least two frequency points are required for target extraction")
    if len(set(original_freqs)) != len(original_freqs):
        duplicates = sorted({freq for freq in original_freqs if original_freqs.count(freq) > 1})
        raise ValueError(f"duplicate frequency points are not allowed: {duplicates[:5]}")
    if any(freq <= 0 for freq in original_freqs):
        raise ValueError("all frequencies must be positive")
    if any(b <= a for a, b in zip(original_freqs, original_freqs[1:])):
        flags.append("unsorted_input_sorted_during_cleaning")

    parsed.sort(key=lambda row: row["freq_GHz"])
    freqs = [row["freq_GHz"] for row in parsed]
    steps = [b - a for a, b in zip(freqs, freqs[1:])]
    if any(
        row["radiation_efficiency_pct"] < -0.01 or row["radiation_efficiency_pct"] > 100.01
        for row in parsed
    ):
        flags.append("efficiency_outside_0_100_pct_range")
    if any(row["S11_dB"] > 0.05 for row in parsed):
        flags.append("S11_above_0_dB")

    stats = {
        "n_rows": len(parsed),
        "freq_min_GHz": freqs[0],
        "freq_max_GHz": freqs[-1],
        "min_step_GHz": min(steps),
        "max_step_GHz": max(steps),
        "monotonic_increasing": "yes",
    }
    return {
        "columns": CANONICAL_COLUMNS + optional_present,
        "rows": parsed,
        "flags": flags,
        "stats": stats,
    }


def write_clean_response(path: str | Path, cleaned: dict[str, Any]) -> None:
    columns = cleaned["columns"]
    out_rows = [
        {column: _fmt(value) if isinstance(value, (int, float)) else value for column, value in row.items()}
        for row in cleaned["rows"]
    ]
    write_csv(path, columns, out_rows)


def load_clean_response(path: str | Path) -> tuple[list[str], list[dict[str, float]]]:
    """Load a cleaned response CSV as numeric dictionaries."""
    headers, raw_rows = read_csv_dicts(path, CANONICAL_COLUMNS)
    rows: list[dict[str, float]] = []
    for index, raw_row in enumerate(raw_rows, start=2):
        row: dict[str, float] = {}
        for column in headers:
            text = raw_row.get(column, "")
            if text == "":
                continue
            try:
                value = float(text)
            except ValueError as exc:
                raise ValueError(f"{path}:{index}: column {column!r} is not numeric: {text!r}") from exc
            if not math.isfinite(value):
                raise ValueError(f"{path}:{index}: column {column!r} is not finite: {text!r}")
            row[column] = value
        for required in CANONICAL_COLUMNS:
            if required not in row:
                raise ValueError(f"{path}:{index}: required column {required!r} is missing or blank")
        rows.append(row)
    return headers, rows


def clean_directory(
    raw_dir: str | Path,
    processed_dir: str | Path,
    allowed_design_ids: set[str] | None = None,
) -> tuple[list[dict[str, Any]], list[str]]:
    raw_dir = Path(raw_dir)
    processed_dir = Path(processed_dir)
    clean_dir = processed_dir / "clean"
    raw_dir.mkdir(parents=True, exist_ok=True)
    clean_dir.mkdir(parents=True, exist_ok=True)
    records: list[dict[str, Any]] = []
    errors: list[str] = []
    for raw_path in sorted(raw_dir.glob("*.csv")):
        design_id = raw_path.stem
        if allowed_design_ids is not None and design_id not in allowed_design_ids:
            errors.append(f"{raw_path.name}: design_id {design_id!r} is not registered in design request tables")
            continue
        try:
            cleaned = load_raw_response(raw_path)
        except ValueError as exc:
            errors.append(f"{raw_path.name}: {exc}")
            continue
        clean_path = clean_dir / f"{design_id}.csv"
        write_clean_response(clean_path, cleaned)
        stats = cleaned["stats"]
        records.append(
            {
                "design_id": design_id,
                "raw_file": raw_path.name,
                "n_rows": stats["n_rows"],
                "freq_min_GHz": _fmt(stats["freq_min_GHz"]),
                "freq_max_GHz": _fmt(stats["freq_max_GHz"]),
                "min_step_GHz": _fmt(stats["min_step_GHz"]),
                "max_step_GHz": _fmt(stats["max_step_GHz"]),
                "monotonic_increasing": stats["monotonic_increasing"],
                "flags": "|".join(cleaned["flags"]),
                "clean_file": f"clean/{clean_path.name}",
            }
        )
    if records:
        write_csv(processed_dir / "export_index.csv", INDEX_COLUMNS, records)
    return records, errors
