"""Latin hypercube design generation for the post-Gate-1 sampling phase."""
from __future__ import annotations

import json
import platform
import random
from datetime import datetime, timezone
from decimal import ROUND_CEILING, ROUND_FLOOR, ROUND_HALF_EVEN, Decimal
from pathlib import Path
from typing import Any

from common import write_csv
from designs import design_columns, derived_spacing_text, validate_design_rows
from metadata import active_parameters, load_fixed_parameters, load_parameters

DEFAULT_SEED = 42
DEFAULT_N = 200


def _rounding_digits(param: dict[str, str]) -> int:
    scale = max(abs(float(param["low"])), abs(float(param["high"])))
    return 4 if scale >= 0.1 else 6


def resolve_factors(parameters: list[dict[str, str]], factor_tokens: list[str]) -> list[dict[str, str]]:
    active = active_parameters(parameters)
    lookup: dict[str, dict[str, str]] = {}
    for param in active:
        lookup[param["symbol"]] = param
        lookup[param["param_id"]] = param
    selected: list[dict[str, str]] = []
    seen: set[str] = set()
    for token in factor_tokens:
        key = token.strip()
        if not key:
            continue
        if key not in lookup:
            available = ", ".join(f"{p['symbol']} ({p['param_id']})" for p in active)
            raise ValueError(f"unknown or inactive factor {key!r}; available active factors: {available}")
        param = lookup[key]
        if param["symbol"] in seen:
            raise ValueError(f"factor {param['symbol']!r} was listed more than once")
        seen.add(param["symbol"])
        selected.append(param)
    if not selected:
        raise ValueError("at least one factor is required")
    order = {param["symbol"]: index for index, param in enumerate(active)}
    selected.sort(key=lambda param: order[param["symbol"]])
    return selected


def _stratified_samples(param: dict[str, str], n: int, rng: random.Random) -> list[str]:
    """One grid-rounded sample per 1/n stratum, strictly inside each stratum.

    Keeping every rounded value strictly inside its stratum preserves the Latin
    hypercube property even after the CSV rounding to fixed decimals.
    """
    digits = _rounding_digits(param)
    low_d = Decimal(param["low"])
    high_d = Decimal(param["high"])
    width = high_d - low_d
    if not width > 0:
        raise ValueError(f"parameter {param['symbol']} must have high > low")
    grid = Decimal(10) ** digits
    strata = list(range(n))
    rng.shuffle(strata)
    values: list[str] = []
    for index in range(n):
        stratum = strata[index]
        lower = low_d + width * Decimal(stratum) / Decimal(n)
        upper = low_d + width * Decimal(stratum + 1) / Decimal(n)
        k_min = int((lower * grid).to_integral_value(rounding=ROUND_FLOOR)) + 1
        k_max = int((upper * grid).to_integral_value(rounding=ROUND_CEILING)) - 1
        if k_max < k_min:
            raise ValueError(
                f"parameter {param['symbol']}: rounding to {digits} decimals is too coarse "
                f"for {n} LHS strata"
            )
        unit_value = rng.random()
        raw_value = lower + (upper - lower) * Decimal(str(unit_value))
        k = int((raw_value * grid).to_integral_value(rounding=ROUND_HALF_EVEN))
        k = min(max(k, k_min), k_max)
        values.append(format(Decimal(k).scaleb(-digits), f".{digits}f"))
    return values


def generate_lhs_designs(
    parameters: list[dict[str, str]],
    fixed_rows: list[dict[str, str]],
    factor_tokens: list[str],
    n: int = DEFAULT_N,
    seed: int = DEFAULT_SEED,
) -> tuple[list[dict[str, str]], list[dict[str, Any]]]:
    """Return (design_rows, factor_manifest) using a seeded Latin hypercube."""
    if n < 2:
        raise ValueError("n must be at least 2")
    active = active_parameters(parameters)
    selected = resolve_factors(parameters, factor_tokens)
    selected_symbols = {param["symbol"] for param in selected}
    a_param = next((param for param in active if param["symbol"] == "a"), None)
    if a_param is None:
        raise ValueError("an active mesh aperture parameter with symbol 'a' is required")
    pitch_row = next((row for row in fixed_rows if row["const_id"] == "mesh_pitch_mm"), None)
    if pitch_row is None:
        raise ValueError("fixed_parameters.csv: mesh_pitch_mm is required")
    pitch_value = pitch_row["value"]

    rng = random.Random(seed)
    samples: dict[str, list[str]] = {}
    for param in selected:
        samples[param["symbol"]] = _stratified_samples(param, n, rng)

    rows: list[dict[str, str]] = []
    selected_display = [param["symbol"] for param in selected]
    for index in range(n):
        row: dict[str, str] = {
            "design_id": f"LHS-{index + 1:04d}",
            "stage": "lhs",
            "sample_type": "lhs",
            "varied_param": "|".join(selected_display),
            "level": "lhs",
        }
        for param in active:
            symbol = param["symbol"]
            if symbol in selected_symbols:
                row[param["column"]] = samples[symbol][index]
            else:
                row[param["column"]] = param["baseline"]
        row["s_derived_mm"] = derived_spacing_text(row[a_param["column"]], pitch_value)
        row["p_fixed_mm"] = pitch_value
        rows.append(row)

    factor_manifest = [
        {
            "param_id": param["param_id"],
            "symbol": param["symbol"],
            "column": param["column"],
            "low": float(param["low"]),
            "high": float(param["high"]),
            "status": param["status"],
        }
        for param in selected
    ]
    return rows, factor_manifest


def write_lhs_design(
    metadata_dir: str | Path,
    output_path: str | Path,
    factor_tokens: list[str],
    n: int = DEFAULT_N,
    seed: int = DEFAULT_SEED,
    allow_provisional: bool = False,
) -> tuple[Path, Path, list[dict[str, str]], dict[str, Any]]:
    parameters = load_parameters(metadata_dir)
    fixed_rows = load_fixed_parameters(metadata_dir)
    selected = resolve_factors(parameters, factor_tokens)
    provisional = [param["symbol"] for param in selected if param["status"] != "confirmed"]
    if provisional and not allow_provisional:
        raise ValueError(
            "selected factors are not confirmed yet: "
            + ", ".join(provisional)
            + "; confirm tolerance ranges in data/metadata/parameters.csv (status=confirmed) "
            "or pass --allow-provisional for a dry run only"
        )
    rows, factor_manifest = generate_lhs_designs(parameters, fixed_rows, factor_tokens, n, seed)
    errors, warnings = validate_design_rows(
        rows, design_columns(parameters), parameters, fixed_rows, check_oat_structure=False
    )
    if errors:
        raise ValueError("Generated LHS table failed validation:\n- " + "\n- ".join(errors))
    out_path = Path(output_path)
    write_csv(out_path, design_columns(parameters), rows)
    pitch_row = next(row for row in fixed_rows if row["const_id"] == "mesh_pitch_mm")
    manifest: dict[str, Any] = {
        "design_type": "latin_hypercube",
        "n": int(n),
        "seed": int(seed),
        "factors": factor_manifest,
        "fixed_inputs": [
            {"symbol": param["symbol"], "column": param["column"], "value": param["baseline"]}
            for param in active_parameters(parameters)
            if param["symbol"] not in {item["symbol"] for item in factor_manifest}
        ],
        "mesh_constraint": {"pitch_mm": float(pitch_row["value"]), "spacing": "p - a"},
        "status": "dry_run_provisional_factors" if provisional else "confirmed_factors",
        "provisional_factors": provisional,
        "allowed_provisional_override": bool(allow_provisional),
        "python_version": platform.python_version(),
        "generated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "warnings": warnings,
    }
    manifest_path = out_path.with_suffix(".manifest.json")
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return out_path, manifest_path, rows, manifest
