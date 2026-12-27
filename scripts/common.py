"""Shared paths and CSV helpers for the antenna-surrogate-uq scaffold.

Core pipeline scripts use only the Python standard library.
"""
from __future__ import annotations

import csv
from pathlib import Path
from typing import Iterable, Mapping, Sequence

ROOT = Path(__file__).resolve().parents[1]
METADATA_DIR = ROOT / "data" / "metadata"
RAW_DIR = ROOT / "data" / "raw"
PROCESSED_DIR = ROOT / "data" / "processed"
CLEAN_DIR = PROCESSED_DIR / "clean"
DESIGN_DIR = ROOT / "design"

PARAMETERS_FILE = "parameters.csv"
FIXED_PARAMETERS_FILE = "fixed_parameters.csv"
OUTPUTS_FILE = "outputs.csv"
SIMULATIONS_FILE = "simulations.csv"
BASELINE_REFERENCE_FILE = "baseline_reference_paper.csv"


def read_csv_dicts(
    path: str | Path,
    required_columns: Sequence[str] | None = None,
) -> tuple[list[str], list[dict[str, str]]]:
    """Read a CSV into stripped string dictionaries with header validation."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"CSV file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        headers = reader.fieldnames
        if headers is None:
            raise ValueError(f"{path}: missing header row")
        if len(headers) != len(set(headers)):
            raise ValueError(f"{path}: duplicate column names in header: {headers}")
        if any(header is None or str(header).strip() == "" for header in headers):
            raise ValueError(f"{path}: blank column name in header")
        if required_columns:
            missing = [column for column in required_columns if column not in headers]
            if missing:
                raise ValueError(f"{path}: missing required columns: {', '.join(missing)}")
        rows: list[dict[str, str]] = []
        for line_number, row in enumerate(reader, start=2):
            if None in row:
                raise ValueError(f"{path}:{line_number}: more values than header columns")
            cleaned = {
                key: (value.strip() if isinstance(value, str) else value)
                for key, value in row.items()
            }
            rows.append(cleaned)
    return list(headers), rows


def write_csv(
    path: str | Path,
    fieldnames: Sequence[str],
    rows: Iterable[Mapping[str, object]],
) -> None:
    """Write a CSV with UTF-8 encoding, LF newlines and minimal quoting."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=list(fieldnames),
            extrasaction="raise",
            lineterminator="\n",
            restval="",
        )
        writer.writeheader()
        for row in rows:
            writer.writerow({key: "" if row.get(key) is None else row.get(key) for key in fieldnames})


def parse_optional_float(value: str | None, field_name: str, context: str = "") -> float | None:
    """Parse an optional float cell; blank cells become None."""
    if value is None:
        return None
    text = str(value).strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError as exc:
        location = f" ({context})" if context else ""
        raise ValueError(f"{field_name}{location}: expected a number, got {text!r}") from exc


def require_float(value: str | None, field_name: str, context: str = "") -> float:
    parsed = parse_optional_float(value, field_name, context)
    if parsed is None:
        location = f" ({context})" if context else ""
        raise ValueError(f"{field_name}{location}: value is required")
    return parsed
