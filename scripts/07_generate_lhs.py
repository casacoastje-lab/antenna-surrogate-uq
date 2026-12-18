#!/usr/bin/env python3
"""Step 07: generate a seeded Latin hypercube request table (locked until ranges are confirmed)."""
from __future__ import annotations

import argparse
from pathlib import Path

from common import DESIGN_DIR, METADATA_DIR
from lhs import DEFAULT_N, DEFAULT_SEED, write_lhs_design


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Generate Latin hypercube design request table.")
    parser.add_argument("--metadata-dir", type=Path, default=METADATA_DIR)
    parser.add_argument("--output", type=Path, default=DESIGN_DIR / "lhs_requests.csv")
    parser.add_argument(
        "--factors",
        nargs="+",
        required=True,
        help="Selected factor symbols or param_ids (comma- or space-separated), e.g. --factors Ds Hs a eps_r",
    )
    parser.add_argument("--n", type=int, default=DEFAULT_N, help=f"Number of LHS designs (default {DEFAULT_N}).")
    parser.add_argument("--seed", type=int, default=DEFAULT_SEED, help=f"Random seed (default {DEFAULT_SEED}).")
    parser.add_argument(
        "--allow-provisional",
        action="store_true",
        help="Dry-run only: allow factors whose parameters.csv status is not 'confirmed'.",
    )
    args = parser.parse_args(argv)

    tokens = [token for group in args.factors for token in group.split(",") if token.strip()]
    try:
        output_path, manifest_path, rows, manifest = write_lhs_design(
            args.metadata_dir,
            args.output,
            tokens,
            n=args.n,
            seed=args.seed,
            allow_provisional=args.allow_provisional,
        )
    except ValueError as exc:
        print(f"ERROR: {exc}")
        return 1
    print(f"Wrote {len(rows)} LHS designs to {output_path}")
    print(f"Manifest: {manifest_path}")
    print(f"Sampled factors ({len(manifest['factors'])}): " + ", ".join(f["symbol"] for f in manifest["factors"]))
    print("Fixed at baseline: " + ", ".join(f["symbol"] for f in manifest["fixed_inputs"]))
    if manifest["provisional_factors"]:
        print(
            "WARNING: dry run with provisional factors: "
            + ", ".join(manifest["provisional_factors"])
            + ". Do not send this table for production simulations until ranges are confirmed."
        )
    print("Reminder: generate LHS only after OAT screening and Gate 1 approval.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
