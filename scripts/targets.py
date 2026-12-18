"""Target extraction from cleaned frequency-response curves.

All band definitions, search windows and thresholds are read from outputs.csv.
"""
from __future__ import annotations

from bisect import bisect_left
from pathlib import Path
from typing import Any

from common import parse_optional_float, read_csv_dicts, write_csv
from responses import load_clean_response


def _series(rows: list[dict[str, float]], column: str) -> tuple[list[float], list[float]]:
    xs = [row["freq_GHz"] for row in rows]
    try:
        ys = [row[column] for row in rows]
    except KeyError as exc:
        raise ValueError(f"response column {column!r} is missing from cleaned data") from exc
    return xs, ys


def interpolate(xs: list[float], ys: list[float], x: float) -> float | None:
    """Piecewise-linear interpolation; returns None outside the exported range."""
    if not xs:
        return None
    eps = 1e-12
    if x < xs[0] - eps or x > xs[-1] + eps:
        return None
    if abs(x - xs[0]) <= eps:
        return ys[0]
    if abs(x - xs[-1]) <= eps:
        return ys[-1]
    pos = bisect_left(xs, x)
    if pos < len(xs) and abs(xs[pos] - x) <= eps:
        return ys[pos]
    x0, x1 = xs[pos - 1], xs[pos]
    y0, y1 = ys[pos - 1], ys[pos]
    if x1 == x0:
        return y0
    return y0 + (y1 - y0) * (x - x0) / (x1 - x0)


def value_at_frequency(rows: list[dict[str, float]], column: str, freq: float) -> float | None:
    xs, ys = _series(rows, column)
    return interpolate(xs, ys, freq)


def _window_flag(rows: list[dict[str, float]], low: float, high: float) -> str | None:
    if rows[0]["freq_GHz"] > low + 1e-12 or rows[-1]["freq_GHz"] < high - 1e-12:
        return "search_window_partially_outside_export"
    return None


def find_resonance(
    rows: list[dict[str, float]], window_low: float, window_high: float
) -> tuple[int | None, float | None, float | None, str | None]:
    """Return (index, frequency, S11 value, flag) at minimum S11 inside the window."""
    indices = [
        index
        for index, row in enumerate(rows)
        if window_low - 1e-12 <= row["freq_GHz"] <= window_high + 1e-12
    ]
    if not indices:
        return None, None, None, "no_data_points_in_search_window"
    best = min(indices, key=lambda index: (rows[index]["S11_dB"], rows[index]["freq_GHz"]))
    return best, rows[best]["freq_GHz"], rows[best]["S11_dB"], _window_flag(rows, window_low, window_high)


def max_s11_in_band(
    rows: list[dict[str, float]], band_low: float, band_high: float
) -> tuple[float | None, str | None]:
    """Exact maximum of the piecewise-linear S11 curve over [band_low, band_high]."""
    xs, ys = _series(rows, "S11_dB")
    if band_low < xs[0] - 1e-12 or band_high > xs[-1] + 1e-12:
        return None, "band_partially_outside_export"
    values: list[float] = []
    low_value = interpolate(xs, ys, band_low)
    high_value = interpolate(xs, ys, band_high)
    if low_value is not None:
        values.append(low_value)
    if high_value is not None:
        values.append(high_value)
    values.extend(
        row["S11_dB"] for row in rows if band_low < row["freq_GHz"] < band_high
    )
    if not values:
        return None, "no_data_points_in_band"
    return max(values), None


def threshold_crossing_down(
    rows: list[dict[str, float]],
    resonance_index: int,
    window_low: float,
    window_high: float,
    threshold_db: float,
) -> tuple[float | None, list[str]]:
    """First downward S11 = threshold crossing below the resonance (contiguous passband)."""
    xs, ys = _series(rows, "S11_dB")
    if not (window_low - 1e-12 <= xs[resonance_index] <= window_high + 1e-12):
        return None, ["resonance_index_outside_search_window"]
    if ys[resonance_index] > threshold_db:
        return None, ["resonance_S11_above_threshold"]
    j = resonance_index
    while j > 0 and xs[j - 1] >= window_low - 1e-12:
        if ys[j] <= threshold_db and ys[j - 1] > threshold_db:
            x0, x1 = xs[j - 1], xs[j]
            y0, y1 = ys[j - 1], ys[j]
            crossing = x0 + (threshold_db - y0) * (x1 - x0) / (y1 - y0)
            return crossing, []
        j -= 1
    return None, ["lower_crossing_not_found_in_search_window"]


def threshold_crossing_up(
    rows: list[dict[str, float]],
    resonance_index: int,
    window_low: float,
    window_high: float,
    threshold_db: float,
) -> tuple[float | None, list[str]]:
    """First upward S11 = threshold crossing above the resonance (contiguous passband)."""
    xs, ys = _series(rows, "S11_dB")
    if not (window_low - 1e-12 <= xs[resonance_index] <= window_high + 1e-12):
        return None, ["resonance_index_outside_search_window"]
    if ys[resonance_index] > threshold_db:
        return None, ["resonance_S11_above_threshold"]
    last = len(xs) - 1
    j = resonance_index
    while j < last and xs[j + 1] <= window_high + 1e-12:
        if ys[j] <= threshold_db and ys[j + 1] > threshold_db:
            x0, x1 = xs[j], xs[j + 1]
            y0, y1 = ys[j], ys[j + 1]
            crossing = x0 + (threshold_db - y0) * (x1 - x0) / (y1 - y0)
            return crossing, []
        j += 1
    return None, ["upper_crossing_not_found_in_search_window"]


def _spec_numeric(row: dict[str, str], field_name: str) -> float | None:
    return parse_optional_float(row.get(field_name, ""), field_name, f"outputs.csv ({row.get('target_id', '?')})")


def extract_all(
    rows: list[dict[str, float]], outputs: list[dict[str, str]]
) -> dict[str, Any]:
    """Extract every target defined in outputs.csv from one cleaned response curve."""
    if len(rows) < 2:
        raise ValueError("at least two response rows are required")
    frequencies = [row["freq_GHz"] for row in rows]
    if any(b <= a for a, b in zip(frequencies, frequencies[1:])):
        raise ValueError("cleaned response must be sorted with strictly increasing frequencies")

    specs = {row["target_id"]: row for row in outputs}
    if len(specs) != len(outputs):
        raise ValueError("duplicate target_id in outputs metadata")

    values: dict[str, float | None] = {}
    flags: dict[str, list[str]] = {tid: [] for tid in specs}
    resonance_index: dict[str, int] = {}
    visiting: set[str] = set()
    order = [row["target_id"] for row in outputs]

    def add_flag(tid: str, flag: str | None) -> None:
        if flag and flag not in flags[tid]:
            flags[tid].append(flag)

    def compute(tid: str) -> float | None:
        if tid in values:
            return values[tid]
        if tid in visiting:
            raise ValueError(f"dependency cycle in outputs metadata at {tid!r}")
        visiting.add(tid)
        row = specs[tid]
        method = row["method"]
        value: float | None = None

        if method == "min_s11_freq":
            idx, freq, _s11, flag = find_resonance(rows, _spec_numeric(row, "window_low_GHz"), _spec_numeric(row, "window_high_GHz"))
            add_flag(tid, flag)
            if idx is not None:
                resonance_index[tid] = idx
                value = freq
        elif method == "min_s11_value":
            _idx, _freq, s11, flag = find_resonance(rows, _spec_numeric(row, "window_low_GHz"), _spec_numeric(row, "window_high_GHz"))
            add_flag(tid, flag)
            value = s11
        elif method == "max_s11_in_band":
            value, flag = max_s11_in_band(rows, _spec_numeric(row, "window_low_GHz"), _spec_numeric(row, "window_high_GHz"))
            add_flag(tid, flag)
        elif method in {"threshold_crossing_lower", "threshold_crossing_upper"}:
            source = row["source_target"]
            if source not in specs:
                raise ValueError(f"outputs metadata ({tid}): unknown source_target {source!r}")
            source_value = compute(source)
            if source_value is None or source not in resonance_index:
                add_flag(tid, "source_target_unavailable")
            else:
                threshold = _spec_numeric(row, "threshold_dB")
                window_low = _spec_numeric(row, "window_low_GHz")
                window_high = _spec_numeric(row, "window_high_GHz")
                if threshold is None or window_low is None or window_high is None:
                    raise ValueError(f"outputs metadata ({tid}): incomplete window/threshold fields")
                fn = threshold_crossing_down if method == "threshold_crossing_lower" else threshold_crossing_up
                value, crossing_flags = fn(rows, resonance_index[source], window_low, window_high, threshold)
                for flag in crossing_flags:
                    add_flag(tid, flag)
        elif method == "interp_at_freq":
            column = row["source_column"]
            freq = _spec_numeric(row, "bound_freq_GHz")
            if freq is None:
                raise ValueError(f"outputs metadata ({tid}): bound_freq_GHz is required for interp_at_freq")
            value = value_at_frequency(rows, column, freq)
            if value is None:
                add_flag(tid, "evaluation_frequency_outside_export")
        elif method in {"margin_below_bound", "margin_above_bound"}:
            source = row["source_target"]
            if source not in specs:
                raise ValueError(f"outputs metadata ({tid}): unknown source_target {source!r}")
            source_value = compute(source)
            bound = _spec_numeric(row, "bound_freq_GHz")
            scale = _spec_numeric(row, "scale")
            if bound is None or scale is None:
                raise ValueError(f"outputs metadata ({tid}): bound_freq_GHz and scale are required")
            if source_value is None:
                add_flag(tid, "source_target_unavailable")
            elif method == "margin_below_bound":
                value = (bound - source_value) * scale
            else:
                value = (source_value - bound) * scale
        else:
            raise ValueError(f"outputs metadata ({tid}): unsupported method {method!r}")

        values[tid] = value
        visiting.remove(tid)
        return value

    for tid in order:
        compute(tid)
    return {"values": values, "flags": flags, "order": order, "resonance_index": resonance_index}


def format_target_value(value: float | None) -> str:
    if value is None:
        return ""
    return f"{value:.10g}"


def format_qa_flags(flags: dict[str, list[str]], order: list[str]) -> str:
    parts = [f"{tid}={'|'.join(flags[tid])}" for tid in order if flags.get(tid)]
    return "; ".join(parts)


def extract_from_clean_file(
    clean_path: str | Path, outputs: list[dict[str, str]]
) -> dict[str, Any]:
    _headers, rows = load_clean_response(clean_path)
    result = extract_all(rows, outputs)
    result["n_rows"] = len(rows)
    return result


def write_targets_table(
    path: str | Path,
    outputs: list[dict[str, str]],
    results_by_design: dict[str, dict[str, Any]],
) -> list[str]:
    order = [row["target_id"] for row in outputs]
    fieldnames = ["design_id"] + order + ["qa_flags"]
    out_rows: list[dict[str, str]] = []
    for design_id in sorted(results_by_design):
        result = results_by_design[design_id]
        record = {"design_id": design_id}
        for tid in order:
            record[tid] = format_target_value(result["values"].get(tid))
        record["qa_flags"] = format_qa_flags(result["flags"], order)
        out_rows.append(record)
    write_csv(path, fieldnames, out_rows)
    return fieldnames
