"""One-at-a-time (OAT) screening analysis on extracted targets."""
from __future__ import annotations

from typing import Any

from common import parse_optional_float


def _as_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip()
    if text == "":
        return None
    try:
        return float(text)
    except ValueError:
        return None


def analyze_oat(
    design_rows: list[dict[str, str]],
    target_rows: list[dict[str, str]],
    parameters: list[dict[str, str]],
    outputs: list[dict[str, str]],
) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[str]]:
    """Compute per-target OAT swings and normalized factor strengths.

    delta = target(high) - target(low).
    normalized_strength = |delta| / max_factor |delta| within the same target (0..1).
    Summary ranking uses the mean normalized strength over primary targets.
    """
    warnings: list[str] = []
    active = [row for row in parameters if row["active"].lower() == "yes"]
    targets_by_design = {row["design_id"]: row for row in target_rows}
    nominal_rows = [row for row in design_rows if row["level"] == "nominal" and row["stage"] == "oat"]
    if len(nominal_rows) != 1:
        raise ValueError(f"expected exactly one nominal OAT design row, found {len(nominal_rows)}")
    nominal_id = nominal_rows[0]["design_id"]
    if nominal_id not in targets_by_design:
        raise ValueError(f"nominal design {nominal_id!r} is missing from targets table")
    nominal_targets = targets_by_design[nominal_id]

    design_lookup: dict[tuple[str, str], dict[str, str]] = {}
    for row in design_rows:
        if row["level"] in {"low", "high"}:
            design_lookup[(row["varied_param"], row["level"])] = row

    screening_rows: list[dict[str, Any]] = []
    by_param: dict[str, list[dict[str, Any]]] = {param["symbol"]: [] for param in active}

    for target in outputs:
        tid = target["target_id"]
        records_this_target: list[dict[str, Any]] = []
        for param in active:
            symbol = param["symbol"]
            low_design = design_lookup.get((symbol, "low"))
            high_design = design_lookup.get((symbol, "high"))
            baseline = _as_float(nominal_targets.get(tid))
            low_value = _as_float(targets_by_design.get(low_design["design_id"], {}).get(tid)) if low_design else None
            high_value = _as_float(targets_by_design.get(high_design["design_id"], {}).get(tid)) if high_design else None
            notes: list[str] = []
            if low_design is None or high_design is None:
                notes.append("missing OAT low/high design row")
                warnings.append(f"OAT design rows missing for {symbol}")
            if baseline is None:
                notes.append("missing baseline value")
            if low_value is None:
                notes.append("missing low value")
            if high_value is None:
                notes.append("missing high value")
            if low_value is not None and high_value is not None:
                delta = high_value - low_value
                abs_delta = abs(delta)
            else:
                delta = None
                abs_delta = None
            record = {
                "param_id": param["param_id"],
                "symbol": symbol,
                "name": param["name"],
                "target_id": tid,
                "role": target["role"],
                "unit": target["unit"],
                "baseline_value": baseline,
                "low_value": low_value,
                "high_value": high_value,
                "delta_high_minus_low": delta,
                "abs_delta": abs_delta,
                "normalized_strength": None,
                "rank_in_target": None,
                "note": "; ".join(notes),
                "_target_order": len(records_this_target),
            }
            records_this_target.append(record)
        scored = [rec for rec in records_this_target if rec["abs_delta"] is not None]
        if not scored:
            for rec in records_this_target:
                by_param[rec["symbol"]].append(rec)
                screening_rows.append(rec)
            continue
        max_abs = max(rec["abs_delta"] for rec in scored)
        for rec in records_this_target:
            if rec["abs_delta"] is not None:
                rec["normalized_strength"] = (rec["abs_delta"] / max_abs) if max_abs > 0 else 0.0
                rec["rank_in_target"] = 1 + sum(
                    1 for other in scored if other["abs_delta"] > rec["abs_delta"] + 1e-15
                )
                if max_abs == 0:
                    rec["note"] = (rec["note"] + "; " if rec["note"] else "") + "no_variation_in_target_across_OAT"
            by_param[rec["symbol"]].append(rec)
            screening_rows.append(rec)

    summary_rows: list[dict[str, Any]] = []
    for param in active:
        symbol = param["symbol"]
        records = by_param[symbol]
        primary = [rec for rec in records if rec["role"] == "primary" and rec["normalized_strength"] is not None]
        all_scored = [rec for rec in records if rec["normalized_strength"] is not None]
        mean_primary = sum(rec["normalized_strength"] for rec in primary) / len(primary) if primary else None
        max_primary = max((rec["normalized_strength"] for rec in primary), default=None)
        mean_all = sum(rec["normalized_strength"] for rec in all_scored) / len(all_scored) if all_scored else None
        n_rank1 = sum(1 for rec in primary if rec["normalized_strength"] >= 1.0 - 1e-12 and rec["abs_delta"] > 0)
        notes: list[str] = []
        if not primary:
            notes.append("no scored primary targets")
        summary_rows.append(
            {
                "rank": None,
                "param_id": param["param_id"],
                "symbol": symbol,
                "name": param["name"],
                "mean_normalized_strength_primary": mean_primary,
                "max_normalized_strength_primary": max_primary,
                "mean_normalized_strength_all": mean_all,
                "n_primary_rank1": n_rank1,
                "n_primary_targets_scored": len(primary),
                "note": "; ".join(notes),
            }
        )

    def sort_key(row: dict[str, Any]) -> tuple[float, float, float, str]:
        mean_p = row["mean_normalized_strength_primary"]
        max_p = row["max_normalized_strength_primary"]
        mean_a = row["mean_normalized_strength_all"]
        return (
            -(mean_p if mean_p is not None else -1.0),
            -(max_p if max_p is not None else -1.0),
            -(mean_a if mean_a is not None else -1.0),
            row["symbol"],
        )

    summary_rows.sort(key=sort_key)
    for index, row in enumerate(summary_rows, start=1):
        row["rank"] = index
    for row in screening_rows:
        row.pop("_target_order", None)
    return screening_rows, summary_rows, warnings


SCREENING_COLUMNS = [
    "param_id",
    "symbol",
    "name",
    "target_id",
    "role",
    "unit",
    "baseline_value",
    "low_value",
    "high_value",
    "delta_high_minus_low",
    "abs_delta",
    "normalized_strength",
    "rank_in_target",
    "note",
]
SUMMARY_COLUMNS = [
    "rank",
    "param_id",
    "symbol",
    "name",
    "mean_normalized_strength_primary",
    "max_normalized_strength_primary",
    "mean_normalized_strength_all",
    "n_primary_rank1",
    "n_primary_targets_scored",
    "note",
]


def format_screening_value(value: Any) -> str:
    if value is None:
        return ""
    if isinstance(value, bool):
        return "yes" if value else "no"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        return f"{value:.8g}"
    return str(value)


def format_screening_rows(rows: list[dict[str, Any]], columns: list[str]) -> list[dict[str, str]]:
    return [{column: format_screening_value(row.get(column)) for column in columns} for row in rows]


def parse_target_value(value: str | None) -> float | None:
    return parse_optional_float(value, "target value")
