#!/usr/bin/env python3
"""Step 03: validate raw simulator exports and write cleaned per-design response CSVs."""
from __future__ import annotations

import argparse
from pathlib import Path

from common import DESIGN_DIR, METADATA_DIR, PROCESSED_DIR, RAW_DIR, read_csv_dicts
from responses import clean_directory


def _registered_design_ids(design_dir: Path) -> set[str] | None:
    ids: set[str] = set()
    found_request_file = False
    for name in ("oat_requests.csv", "lhs_requests.csv"):
        path = design_dir / name
        if not path.exists():
            continue
        try:
            _headers, rows = read_csv_dicts(path, ["design_id"])
        except ValueError as exc:
            raise ValueError(f"{path}: {exc}") from exc
        found_request_file = True
        ids.update(row["design_id"] for row in rows if row["design_id"])
    return ids if found_request_file else None


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Clean raw per-design response exports.")
    parser.add_argument("--raw-dir", type=Path, default=RAW_DIR)
    parser.add_argument("--processed-dir", type=Path, default=PROCESSED_DIR)
    parser.add_argument("--design-dir", type=Path, default=DESIGN_DIR)
    args = parser.parse_args(argv)

    try:
        allowed = _registered_design_ids(args.design_dir)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1
    if allowed is None:
        print("WARNING: no design request tables found; design IDs will not be cross-checked.")
    records, errors = clean_directory(args.raw_dir, args.processed_dir, allowed_design_ids=allowed)
    for record in records:
        flag_text = f" flags={record['flags']}" if record["flags"] else ""
        print(
            f"OK {record['design_id']}: {record['n_rows']} points, "
            f"{record['freq_min_GHz']}-{record['freq_max_GHz']} GHz{flag_text}"
        )
    for error in errors:
        print(f"ERROR: {error}")
    print(f"Cleaned {len(records)} export(s); {len(errors)} error(s).")
    if errors:
        return 1
    if not records:
        print(f"No raw CSV exports found in {args.raw_dir}.")
        return 1
    print(f"Index written to {args.processed_dir / 'export_index.csv'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
