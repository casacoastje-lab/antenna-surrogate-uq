#!/usr/bin/env python3
"""Step 06: OAT screening analysis on extracted targets (factor influence ranking)."""
from __future__ import annotations

import argparse
from pathlib import Path

from common import DESIGN_DIR, METADATA_DIR, PROCESSED_DIR, read_csv_dicts, write_csv
from designs import design_columns, validate_design_file
from metadata import load_outputs, load_parameters
from screening import (
    SCREENING_COLUMNS,
    SUMMARY_COLUMNS,
    analyze_oat,
    format_screening_rows,
)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Analyse OAT target swings and rank input factors.")
    parser.add_argument("--metadata-dir", type=Path, default=METADATA_DIR)
    parser.add_argument("--processed-dir", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--design-file", type=Path, default=DESIGN_DIR / "oat_requests.csv")
    args = parser.parse_args(argv)

    parameters = load_parameters(args.metadata_dir)
    outputs = load_outputs(args.metadata_dir)
    from metadata import load_fixed_parameters

    fixed_rows = load_fixed_parameters(args.metadata_dir)
    errors, _warnings, design_rows = validate_design_file(args.design_file, parameters, fixed_rows)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        return 1
    targets_path = args.processed_dir / "targets.csv"
    target_columns = ["design_id"] + [row["target_id"] for row in outputs] + ["qa_flags"]
    try:
        _headers, target_rows = read_csv_dicts(targets_path, target_columns)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}; run scripts/05_extract_targets.py first")
        return 1
    try:
        screening_rows, summary_rows, warnings = analyze_oat(design_rows, target_rows, parameters, outputs)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1

    screening_path = args.processed_dir / "oat_screening.csv"
    summary_path = args.processed_dir / "oat_screening_summary.csv"
    write_csv(screening_path, SCREENING_COLUMNS, format_screening_rows(screening_rows, SCREENING_COLUMNS))
    write_csv(summary_path, SUMMARY_COLUMNS, format_screening_rows(summary_rows, SUMMARY_COLUMNS))

    print("OAT screening summary (ranked by mean normalized swing over primary targets):")
    print("rank  symbol     mean_primary  max_primary  mean_all  n_primary_rank1")
    for row in summary_rows:
        def fmt(value: object) -> str:
            return "n/a" if value is None else f"{float(value):.3f}"

        print(
            f"{row['rank']:>4}  {row['symbol']:<9}  {fmt(row['mean_normalized_strength_primary']):>12}  "
            f"{fmt(row['max_normalized_strength_primary']):>11}  {fmt(row['mean_normalized_strength_all']):>8}  "
            f"{row['n_primary_rank1']:>15}"
        )
    for warning in sorted(set(warnings)):
        print(f"WARNING: {warning}")
    print(f"\nPer-target screening: {screening_path}")
    print(f"Factor summary:       {summary_path}")
    print(
        "NOTE: normalized strength is relative to the largest OAT swing within each target; "
        "final factor selection is a joint engineering decision for Hassan and Anwar."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
