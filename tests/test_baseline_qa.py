from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT, make_temp_metadata, replace_csv_rows, synthetic_rows, write_response_csv
import baseline_qa
import metadata
import responses

META = ROOT / "data" / "metadata"


def _prepare_project(tmp: str, include_sim: bool = True):
    root = Path(tmp)
    md = make_temp_metadata(tmp)
    processed = root / "processed"
    clean_dir = processed / "clean"
    clean_dir.mkdir(parents=True)
    raw = root / "BASE-000-NOMINAL.csv"
    write_response_csv(raw, synthetic_rows())
    cleaned = responses.load_raw_response(raw)
    responses.write_clean_response(clean_dir / "BASE-000-NOMINAL.csv", cleaned)
    if include_sim:
        replace_csv_rows(
            md / "simulations.csv",
            lambda rows: [
                {
                    "design_id": "BASE-000-NOMINAL",
                    "stage": "oat",
                    "simulator": "HFSS",
                    "simulator_version": "test",
                    "solver": "FE",
                    "mesh_cells": "120000",
                    "air_domain_mm": "90x90x45",
                    "runtime_min": "12.5",
                    "convergence_ok": "yes",
                    "run_date": "2026-12-18",
                    "operator": "Anwar",
                    "raw_file": "BASE-000-NOMINAL.csv",
                    "notes": "synthetic test",
                }
            ],
        )
    return md, processed


class BaselineQATests(unittest.TestCase):
    def test_computed_metrics_and_status_counts(self):
        with tempfile.TemporaryDirectory() as tmp:
            md, processed = _prepare_project(tmp)
            result = baseline_qa.build_baseline_qa("BASE-000-NOMINAL", md, processed)
            rows = {row["metric_id"]: row for row in result["report_rows"]}
            expected = {
                "s11_at_2g4_dB": -20.0,
                "s11_at_5g8_dB": -30.0,
                "band_low_edge_lo_GHz": 2.0 + 0.2 + 4.0 / 6.0 * 0.1,
                "band_low_edge_hi_GHz": 2.4 + 10.0 / 14.0 * 0.1,
                "band_high_edge_lo_GHz": 5.6 + 4.0 / 6.0 * 0.1,
                "band_high_edge_hi_GHz": 5.875,
                "eff_2g4_pct": 95.2,
                "eff_5g8_pct": 88.4,
                "gain_2g4_dBi": 1.24,
                "gain_5g8_dBi": 1.58,
            }
            for metric_id, value in expected.items():
                self.assertAlmostEqual(float(rows[metric_id]["computed_value"]), value, msg=metric_id)
                self.assertEqual(rows[metric_id]["flags"], "", msg=metric_id)
            self.assertEqual(rows["band_low_edge_lo_GHz"]["status"], "OK (provisional tolerance)")
            self.assertEqual(rows["s11_at_2g4_dB"]["status"], "REVIEW")
            self.assertAlmostEqual(float(rows["s11_at_2g4_dB"]["delta"]), -20.0 - (-15.74))

            self.assertEqual(result["counts"]["OK (provisional tolerance)"], 3, result["counts"])
            self.assertEqual(result["counts"]["REVIEW"], 7, result["counts"])
            self.assertEqual(result["counts"]["NO_DATA"], 0, result["counts"])
            self.assertEqual(result["warnings"], [])
            text = result["summary_text"]
            self.assertIn("Baseline QA report", text)
            self.assertIn("simulator: HFSS", text)
            self.assertIn("mesh_cells: 120000", text)
            self.assertIn("convergence_ok: yes", text)
            self.assertIn("provisional", text.lower())
            # Extracted targets are included in the summary.
            self.assertIn("f_res_low: 2.4 GHz", text)
            self.assertIn("S11_worst_2g: -8.31 dB", text)

    def test_missing_simulation_metadata_warns_but_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            md, processed = _prepare_project(tmp, include_sim=False)
            result = baseline_qa.build_baseline_qa("BASE-000-NOMINAL", md, processed)
            self.assertTrue(any("simulations.csv" in warning for warning in result["warnings"]))
            self.assertIn("[MISSING]", result["summary_text"])
            self.assertEqual(result["counts"]["NO_DATA"], 0)

    def test_nonconverged_flag_and_tolerance_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            md, processed = _prepare_project(tmp)
            replace_csv_rows(
                md / "simulations.csv",
                lambda rows: [{**row, "convergence_ok": "no"} for row in rows],
            )
            replace_csv_rows(
                md / "baseline_reference_paper.csv",
                lambda rows: [
                    {**row, "provisional_abs_tolerance": "10.0"} if row["metric_id"] == "s11_at_2g4_dB" else row
                    for row in rows
                ],
            )
            result = baseline_qa.build_baseline_qa("BASE-000-NOMINAL", md, processed)
            self.assertTrue(any("convergence_ok" in warning for warning in result["warnings"]))
            self.assertEqual(result["counts"]["OK (provisional tolerance)"], 4, result["counts"])
            row = next(row for row in result["report_rows"] if row["metric_id"] == "s11_at_2g4_dB")
            self.assertEqual(row["status"], "OK (provisional tolerance)")

    def test_missing_clean_export_raises_helpful_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            md, processed = _prepare_project(tmp)
            with self.assertRaisesRegex(FileNotFoundError, "cleaned baseline export not found"):
                baseline_qa.build_baseline_qa("NO-SUCH-DESIGN", md, processed)

    def test_unsupported_computation_becomes_no_data_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            md, processed = _prepare_project(tmp)
            replace_csv_rows(
                md / "baseline_reference_paper.csv",
                lambda rows: [{**rows[0], "computation": "mystery:thing"}] + rows[1:],
            )
            result = baseline_qa.build_baseline_qa("BASE-000-NOMINAL", md, processed)
            row = result["report_rows"][0]
            self.assertEqual(row["status"], "NO_DATA")
            self.assertIn("computation_error", row["flags"])

    def test_outputs_only_are_enough_for_target_lookup(self):
        outputs = metadata.load_outputs(META)
        self.assertTrue(any(row["role"] == "primary" for row in outputs))
        self.assertTrue(any(row["method"] == "threshold_crossing_lower" for row in outputs))


if __name__ == "__main__":
    unittest.main()
