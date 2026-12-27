#!/usr/bin/env python3
"""Step 02: generate the OAT request table (nominal + low/high for each active input)."""
from __future__ import annotations

import argparse
from pathlib import Path

from common import DESIGN_DIR, METADATA_DIR
from designs import generate_oat_design
from metadata import active_parameters, load_parameters, validate_metadata


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate design/oat_requests.csv from metadata.")
    parser.add_argument("--metadata-dir", type=Path, default=METADATA_DIR)
    parser.add_argument("--output", type=Path, default=DESIGN_DIR / "oat_requests.csv")
    args = parser.parse_args(argv)

    errors, warnings, _summary = validate_metadata(args.metadata_dir)
    if errors:
        for error in errors:
            print(f"ERROR: {error}")
        print("Metadata validation failed; fix metadata before generating the OAT table.")
        return 1
    parameters = load_parameters(args.metadata_dir)
    active = active_parameters(parameters)
    try:
        path, rows = generate_oat_design(args.metadata_dir, args.output)
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1
    provisional = [param["symbol"] for param in active if param["status"] != "confirmed"]
    print(f"Wrote {len(rows)} OAT runs to {path}")
    print(f"  nominal design_id: {rows[0]['design_id']}")
    print(f"  active inputs ({len(active)}): " + ", ".join(param["symbol"] for param in active))
    print("  mesh constraint: p = 2.0 mm fixed; s = p - a")
    if provisional:
        print(
            "NOTE: provisional ranges used for: "
            + ", ".join(provisional)
            + ". Update parameters.csv after Anwar confirms fabrication ranges, then rerun 01 and 02."
        )
    if warnings:
        for warning in warnings:
            print(f"WARNING: {warning}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
