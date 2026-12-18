#!/usr/bin/env python3
"""Step 04: compare the reproduced baseline against the published simulated values."""
from __future__ import annotations

import argparse
from pathlib import Path

from baseline_qa import QA_COLUMNS, build_baseline_qa
from common import METADATA_DIR, PROCESSED_DIR, write_csv


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Baseline QA against Anwar 2026 dual-band simulated results.")
    parser.add_argument("--design-id", default="BASE-000-NOMINAL", help="Design ID of the nominal/baseline export.")
    parser.add_argument("--metadata-dir", type=Path, default=METADATA_DIR)
    parser.add_argument("--processed-dir", type=Path, default=PROCESSED_DIR)
    args = parser.parse_args(argv)

    try:
        result = build_baseline_qa(args.design_id, args.metadata_dir, args.processed_dir)
    except (FileNotFoundError, ValueError) as exc:
        print(f"ERROR: {exc}")
        return 1
    report_path = args.processed_dir / "baseline_qa.csv"
    summary_path = args.processed_dir / "baseline_qa_summary.txt"
    write_csv(report_path, QA_COLUMNS, result["report_rows"])
    summary_path.write_text(result["summary_text"], encoding="utf-8")
    print(result["summary_text"], end="")
    print(f"\nReport CSV: {report_path}")
    print(f"Summary txt: {summary_path}")
    counts = result["counts"]
    if counts["NO_DATA"] > 0 or counts["other"] > 0:
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
