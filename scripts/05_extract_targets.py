#!/usr/bin/env python3
"""Step 05: extract target metrics from all cleaned responses into data/processed/targets.csv."""
from __future__ import annotations

import argparse
from pathlib import Path

from common import METADATA_DIR, PROCESSED_DIR
from metadata import load_outputs
from targets import extract_from_clean_file, write_targets_table


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Extract resonance, matching, band-edge and secondary targets.")
    parser.add_argument("--metadata-dir", type=Path, default=METADATA_DIR)
    parser.add_argument("--processed-dir", type=Path, default=PROCESSED_DIR)
    args = parser.parse_args(argv)

    outputs = load_outputs(args.metadata_dir)
    clean_dir = args.processed_dir / "clean"
    files = sorted(clean_dir.glob("*.csv"))
    if not files:
        print(f"ERROR: no cleaned response files in {clean_dir}; run scripts/03_parse_exports.py first")
        return 1
    results = {}
    errors = []
    flag_count = 0
    for path in files:
        design_id = path.stem
        try:
            result = extract_from_clean_file(path, outputs)
        except ValueError as exc:
            errors.append(f"{path.name}: {exc}")
            continue
        results[design_id] = result
        if any(result["flags"].values()):
            flag_count += 1
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print("Target extraction aborted; fix the listed response files and rerun.")
        return 1
    output_path = args.processed_dir / "targets.csv"
    write_targets_table(output_path, outputs, results)
    print(f"Extracted {len(outputs)} targets for {len(results)} design(s) -> {output_path}")
    print(f"Designs with at least one QA flag: {flag_count}")
    for tid in [row["target_id"] for row in outputs]:
        missing = sum(1 for result in results.values() if result["values"].get(tid) is None)
        flagged = sum(1 for result in results.values() if result["flags"].get(tid))
        if missing or flagged:
            print(f"  {tid}: missing={missing}, flagged={flagged}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
