from __future__ import annotations

import csv
import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT, SYNTHETIC_CURVE, synthetic_rows, write_response_csv
import metadata
import responses
import targets


def _outputs():
    return metadata.load_outputs(ROOT / "data" / "metadata")


class ResponseCleaningTests(unittest.TestCase):
    def test_clean_export_sorts_and_keeps_complete_complex_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw" / "BASE-000-NOMINAL.csv"
            write_response_csv(raw, synthetic_rows(include_complex=True, reverse=True))
            records, errors = responses.clean_directory(Path(tmp) / "raw", Path(tmp) / "processed")
            self.assertEqual(errors, [])
            self.assertEqual(len(records), 1)
            record = records[0]
            self.assertEqual(record["design_id"], "BASE-000-NOMINAL")
            self.assertEqual(record["n_rows"], len(SYNTHETIC_CURVE))
            self.assertIn("unsorted_input_sorted_during_cleaning", record["flags"])
            clean_path = Path(tmp) / "processed" / "clean" / "BASE-000-NOMINAL.csv"
            headers, rows = responses.load_clean_response(clean_path)
            self.assertIn("S11_real", headers)
            self.assertIn("S11_imag", headers)
            self.assertEqual([row["freq_GHz"] for row in rows], sorted(row["freq_GHz"] for row in rows))

    def test_incomplete_optional_complex_columns_are_dropped_with_flag(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw = Path(tmp) / "raw" / "BASE-000-NOMINAL.csv"
            write_response_csv(raw, synthetic_rows(include_complex=True))
            # Blank one complex value in every row.
            with raw.open("r", encoding="utf-8", newline="") as handle:
                reader = csv.DictReader(handle)
                fields = list(reader.fieldnames or [])
                rows = list(reader)
            for row in rows:
                row["S11_imag"] = ""
            with raw.open("w", encoding="utf-8", newline="") as handle:
                writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
                writer.writeheader()
                writer.writerows(rows)
            records, errors = responses.clean_directory(Path(tmp) / "raw", Path(tmp) / "processed")
            self.assertEqual(errors, [])
            self.assertIn("optional_complex_column_incomplete_or_non_numeric", records[0]["flags"])
            headers, _rows = responses.load_clean_response(Path(tmp) / "processed" / "clean" / "BASE-000-NOMINAL.csv")
            self.assertNotIn("S11_imag", headers)

    def test_invalid_exports_are_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            raw_dir = Path(tmp) / "raw"
            raw_dir.mkdir()

            # Missing required column.
            write_response_csv(
                raw_dir / "MISSING.csv",
                synthetic_rows(),
                columns=["freq_GHz", "S11_dB", "realized_gain_dBi"],
            )
            # Duplicate frequency.
            rows = synthetic_rows()
            rows[2]["freq_GHz"] = rows[1]["freq_GHz"]
            write_response_csv(raw_dir / "DUP.csv", rows)
            # Non-numeric value.
            rows = synthetic_rows()
            rows[0]["S11_dB"] = "not-a-number"
            write_response_csv(raw_dir / "TEXT.csv", rows)
            # Single point.
            write_response_csv(raw_dir / "ONE.csv", synthetic_rows()[:1])

            _records, errors = responses.clean_directory(raw_dir, Path(tmp) / "processed")
            text = "\n".join(errors)
            self.assertIn("MISSING.csv: missing required response columns", text)
            self.assertIn("DUP.csv: duplicate frequency", text)
            self.assertIn("TEXT.csv: data row 2: S11_dB is not numeric", text)
            self.assertIn("ONE.csv: at least two frequency points", text)

    def test_unregistered_design_id_is_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            write_response_csv(Path(tmp) / "raw" / "UNKNOWN.csv", synthetic_rows())
            records, errors = responses.clean_directory(
                Path(tmp) / "raw", Path(tmp) / "processed", allowed_design_ids={"BASE-000-NOMINAL"}
            )
            self.assertEqual(records, [])
            self.assertEqual(len(errors), 1)
            self.assertIn("not registered", errors[0])

    def test_out_of_range_efficiency_is_flagged_not_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            rows = synthetic_rows()
            rows[0]["radiation_efficiency_pct"] = 105.0
            raw = Path(tmp) / "raw" / "BASE-000-NOMINAL.csv"
            write_response_csv(raw, rows)
            records, errors = responses.clean_directory(Path(tmp) / "raw", Path(tmp) / "processed")
            self.assertEqual(errors, [])
            self.assertIn("efficiency_outside_0_100_pct_range", records[0]["flags"])


class TargetExtractionTests(unittest.TestCase):
    def test_reference_curve_target_values(self):
        outputs = _outputs()
        result = targets.extract_all(synthetic_rows(), outputs)
        values = result["values"]
        self.assertAlmostEqual(values["f_res_low"], 2.4)
        self.assertAlmostEqual(values["S11_min_low"], -20.0)
        self.assertAlmostEqual(values["f_res_high"], 5.8)
        self.assertAlmostEqual(values["S11_min_high"], -30.0)
        self.assertAlmostEqual(values["S11_worst_2g"], -8.31)
        self.assertAlmostEqual(values["S11_worst_5g"], -10.0)
        self.assertAlmostEqual(values["f_5g_edge_lo"], 5.666666666666667)
        self.assertAlmostEqual(values["f_5g_edge_hi"], 5.875)
        self.assertAlmostEqual(values["margin_5g_lo_MHz"], (5.725 - 5.666666666666667) * 1000)
        self.assertAlmostEqual(values["margin_5g_hi_MHz"], 0.0)
        self.assertAlmostEqual(values["gain_low"], 1.24)
        self.assertAlmostEqual(values["gain_high"], 1.58)
        self.assertAlmostEqual(values["eff_low"], 95.2)
        self.assertAlmostEqual(values["eff_high"], 88.4)
        self.assertTrue(all(not flags for flags in result["flags"].values()), result["flags"])

    def test_missing_window_coverage_adds_flag(self):
        outputs = _outputs()
        rows = [row for row in synthetic_rows() if row["freq_GHz"] >= 2.1]
        result = targets.extract_all(rows, outputs)
        self.assertIn("search_window_partially_outside_export", result["flags"]["f_res_low"])
        self.assertIn("search_window_partially_outside_export", result["flags"]["S11_min_low"])
        self.assertIsNotNone(result["values"]["f_res_low"])

    def test_band_outside_export_returns_none(self):
        outputs = _outputs()
        rows = [row for row in synthetic_rows() if 2.45 <= row["freq_GHz"] <= 5.7]
        result = targets.extract_all(rows, outputs)
        self.assertIsNone(result["values"]["S11_worst_2g"])
        self.assertIn("band_partially_outside_export", result["flags"]["S11_worst_2g"])
        self.assertIsNone(result["values"]["S11_worst_5g"])
        self.assertIn("band_partially_outside_export", result["flags"]["S11_worst_5g"])
        self.assertIsNone(result["values"]["gain_high"])
        self.assertIn("evaluation_frequency_outside_export", result["flags"]["gain_high"])

    def test_resonance_not_above_threshold_blocks_edges(self):
        rows_relaxed = []
        for row in synthetic_rows():
            new_row = dict(row)
            if 5.6 <= new_row["freq_GHz"] <= 5.9:
                new_row["S11_dB"] = -8.0  # every upper-band point stays above the -10 dB threshold
            rows_relaxed.append(new_row)
        outputs = _outputs()
        result = targets.extract_all(rows_relaxed, outputs)
        self.assertAlmostEqual(result["values"]["f_res_high"], 5.6)
        self.assertIsNone(result["values"]["f_5g_edge_lo"])
        self.assertIsNone(result["values"]["f_5g_edge_hi"])
        self.assertIn("resonance_S11_above_threshold", result["flags"]["f_5g_edge_lo"])
        self.assertIn("resonance_S11_above_threshold", result["flags"]["f_5g_edge_hi"])
        self.assertIsNone(result["values"]["margin_5g_lo_MHz"])
        self.assertIn("source_target_unavailable", result["flags"]["margin_5g_lo_MHz"])

    def test_crossing_not_found_inside_search_window(self):
        rows = synthetic_rows()
        result = targets.extract_all(rows, _outputs())
        index = result["resonance_index"]["f_res_high"]
        value, flags = targets.threshold_crossing_up(rows, index, 5.4, 5.86, -10.0)
        self.assertIsNone(value)
        self.assertIn("upper_crossing_not_found_in_search_window", flags)
        value, flags = targets.threshold_crossing_down(rows, index, 5.75, 6.2, -10.0)
        self.assertIsNone(value)
        self.assertIn("lower_crossing_not_found_in_search_window", flags)

    def test_minimum_is_computed_at_piecewise_linear_band_endpoint(self):
        # Band endpoint interpolation can be higher than every sampled in-band point.
        rows = [
            {"freq_GHz": 2.3, "S11_dB": -20.0, "realized_gain_dBi": 1.0, "radiation_efficiency_pct": 90.0},
            {"freq_GHz": 2.4, "S11_dB": -20.0, "realized_gain_dBi": 1.0, "radiation_efficiency_pct": 90.0},
            {"freq_GHz": 2.5, "S11_dB": -6.0, "realized_gain_dBi": 1.0, "radiation_efficiency_pct": 90.0},
        ]
        result = targets.extract_all(rows, _outputs())
        self.assertAlmostEqual(result["values"]["S11_worst_2g"], -8.31)

    def test_write_targets_table_has_expected_columns(self):
        outputs = _outputs()
        results = {
            "B": targets.extract_all(synthetic_rows(), outputs),
            "A": targets.extract_all([row for row in synthetic_rows() if row["freq_GHz"] >= 2.1], outputs),
        }
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "targets.csv"
            columns = targets.write_targets_table(path, outputs, results)
            self.assertEqual(columns[0], "design_id")
            self.assertEqual(columns[-1], "qa_flags")
            with path.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual([row["design_id"] for row in rows], ["A", "B"])
            self.assertIn("f_res_low=search_window_partially_outside_export", rows[0]["qa_flags"])
            self.assertEqual(rows[1]["qa_flags"], "")
            self.assertAlmostEqual(float(rows[1]["S11_worst_2g"]), -8.31)

    def test_extraction_is_independent_of_output_row_order(self):
        outputs = _outputs()
        forward = targets.extract_all(synthetic_rows(), outputs)
        backward = targets.extract_all(synthetic_rows(), list(reversed(outputs)))
        for key, value in forward["values"].items():
            other = backward["values"][key]
            if value is None:
                self.assertIsNone(other)
            else:
                self.assertAlmostEqual(value, other)


if __name__ == "__main__":
    unittest.main()
