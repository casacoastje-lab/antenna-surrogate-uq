#!/usr/bin/env python3
"""Step 01: validate the project metadata CSVs and mesh constraints."""
from __future__ import annotations

import argparse
from pathlib import Path

from common import METADATA_DIR
from metadata import validate_metadata


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validate parameters, fixed constants, outputs and simulation metadata.")
    parser.add_argument("--metadata-dir", type=Path, default=METADATA_DIR, help="Directory holding metadata CSVs.")
    args = parser.parse_args(argv)

    errors, warnings, summary = validate_metadata(args.metadata_dir)
    print("Metadata validation")
    print(f"  directory: {args.metadata_dir}")
    for key, value in summary.items():
        print(f"  {key}: {value}")
    for warning in warnings:
        print(f"WARNING: {warning}")
    for error in errors:
        print(f"ERROR: {error}")
    if errors:
        print(f"FAILED: {len(errors)} error(s), {len(warnings)} warning(s)")
        return 1
    print(f"PASSED: 0 errors, {len(warnings)} warning(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
