"""Test helpers: make scripts importable and provide synthetic response data."""
from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"
TESTS_DIR = Path(__file__).resolve().parent
for _path in (str(SCRIPTS), str(TESTS_DIR)):
    if _path not in sys.path:
        sys.path.insert(0, _path)

# Synthetic curve with known resonances, threshold crossings and band margins.
SYNTHETIC_CURVE = [
    (1.0, -1.0),
    (2.0, -1.0),
    (2.2, -6.0),
    (2.3, -12.0),
    (2.4, -20.0),
    (2.5, -6.0),
    (2.6, -2.0),
    (3.0, -1.0),
    (3.2, -1.0),
    (4.0, -1.0),
    (5.4, -1.0),
    (5.6, -6.0),
    (5.7, -12.0),
    (5.8, -30.0),
    (5.85, -14.0),
    (5.9, -6.0),
    (6.0, -2.0),
    (6.2, -1.0),
    (7.0, -1.0),
]


def synthetic_rows(freq_s11=None, include_complex=False, reverse=False):
    """Rows with gain = 1 + 0.1*f and efficiency = 100 - 2*f."""
    points = list(freq_s11 if freq_s11 is not None else SYNTHETIC_CURVE)
    rows = []
    for freq, s11 in points:
        row = {
            "freq_GHz": freq,
            "S11_dB": s11,
            "realized_gain_dBi": 1.0 + 0.1 * freq,
            "radiation_efficiency_pct": 100.0 - 2.0 * freq,
        }
        if include_complex:
            row["S11_real"] = s11 / 100.0
            row["S11_imag"] = -0.1
        rows.append(row)
    if reverse:
        rows = list(reversed(rows))
    return rows


def write_response_csv(path, rows, columns=None, extra_columns=None):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if columns is None:
        columns = ["freq_GHz", "S11_dB", "realized_gain_dBi", "radiation_efficiency_pct"]
        if rows:
            for key in rows[0].keys():
                if key not in columns:
                    columns.append(key)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle, fieldnames=list(columns), extrasaction="ignore", lineterminator="\n"
        )
        writer.writeheader()
        for row in rows:
            out = dict(row)
            if extra_columns:
                out.update(extra_columns)
            writer.writerow(out)


def make_temp_metadata(tmp_dir, root=ROOT):
    """Copy the repository metadata into tmp_dir/metadata and return its path."""
    import shutil

    target = Path(tmp_dir) / "metadata"
    shutil.copytree(Path(root) / "data" / "metadata", target)
    return target


def replace_csv_rows(path, transform):
    """Read a CSV, apply transform(list_of_dicts) -> list_of_dicts, write back."""
    path = Path(path)
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    rows = transform(rows)
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
