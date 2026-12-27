from __future__ import annotations

import csv
import json
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from _helpers import ROOT, make_temp_metadata, replace_csv_rows
import designs
import lhs
import metadata
import screening

META = ROOT / "data" / "metadata"


def _build_synthetic_oat():
    parameters = metadata.load_parameters(META)
    fixed_rows = metadata.load_fixed_parameters(META)
    outputs = metadata.load_outputs(META)
    design_rows = designs.build_oat_rows(parameters, fixed_rows)

    base_values = {
        "f_res_low": 2.35,
        "S11_min_low": -15.0,
        "S11_worst_2g": -5.0,
        "f_res_high": 5.80,
        "S11_min_high": -20.0,
        "S11_worst_5g": -8.0,
        "f_5g_edge_lo": 5.70,
        "f_5g_edge_hi": 5.90,
        "margin_5g_lo_MHz": 25.0,
        "margin_5g_hi_MHz": 25.0,
        "gain_low": 1.2,
        "gain_high": 1.5,
        "eff_low": 90.0,
        "eff_high": 80.0,
    }
    target_rows = []
    for design in design_rows:
        values = dict(base_values)
        symbol = design["varied_param"]
        level = design["level"]
        if symbol == "Ds" and level in {"low", "high"}:
            if level == "low":
                values["f_res_low"] = 2.30
                values["S11_min_low"] = -12.0
                values["gain_low"] = 1.0
            else:
                values["f_res_low"] = 2.40
                values["S11_min_low"] = -18.0
                values["gain_low"] = 1.5
        elif symbol == "a" and level in {"low", "high"}:
            if level == "low":
                values["f_res_low"] = 2.34
                values["S11_min_low"] = -15.4
            else:
                values["f_res_low"] = 2.36
                values["S11_min_low"] = -15.0
        row = {"design_id": design["design_id"], "qa_flags": ""}
        row.update({key: str(value) for key, value in values.items()})
        target_rows.append(row)
    return parameters, fixed_rows, outputs, design_rows, target_rows


class OATScreeningTests(unittest.TestCase):
    def test_ranking_and_normalization(self):
        parameters, _fixed, outputs, design_rows, target_rows = _build_synthetic_oat()
        screening_rows, summary_rows, warnings = screening.analyze_oat(
            design_rows, target_rows, parameters, outputs
        )
        self.assertEqual(warnings, [])
        self.assertEqual(len(screening_rows), 14 * 9)
        self.assertEqual(len(summary_rows), 9)
        self.assertEqual(summary_rows[0]["symbol"], "Ds")
        self.assertEqual(summary_rows[1]["symbol"], "a")
        by_symbol = {row["symbol"]: row for row in summary_rows}
        self.assertAlmostEqual(by_symbol["Ds"]["mean_normalized_strength_primary"], 0.2)
        self.assertAlmostEqual(by_symbol["a"]["mean_normalized_strength_primary"], (0.2 + 0.4 / 6.0) / 10.0)
        self.assertAlmostEqual(by_symbol["Ds"]["max_normalized_strength_primary"], 1.0)
        self.assertEqual(by_symbol["Ds"]["n_primary_rank1"], 2)
        self.assertEqual(by_symbol["Ds"]["n_primary_targets_scored"], 10)
        self.assertAlmostEqual(by_symbol["Ds"]["mean_normalized_strength_all"], 3.0 / 14.0)
        self.assertTrue(all(row["rank"] is not None for row in summary_rows))

        lookup = {(row["symbol"], row["target_id"]): row for row in screening_rows}
        ds_low = lookup[("Ds", "f_res_low")]
        self.assertAlmostEqual(ds_low["delta_high_minus_low"], 0.1)
        self.assertAlmostEqual(ds_low["normalized_strength"], 1.0)
        self.assertEqual(ds_low["rank_in_target"], 1)
        a_low = lookup[("a", "f_res_low")]
        self.assertAlmostEqual(a_low["normalized_strength"], 0.2)
        self.assertEqual(a_low["rank_in_target"], 2)
        zero_row = lookup[("Hs", "f_res_low")]
        self.assertEqual(zero_row["normalized_strength"], 0.0)
        self.assertEqual(zero_row["note"], "")
        no_variation_row = lookup[("Ds", "S11_worst_2g")]
        self.assertEqual(no_variation_row["normalized_strength"], 0.0)
        self.assertIn("no_variation_in_target_across_OAT", no_variation_row["note"])
        # Negative delta keeps sign but ranking uses magnitude.
        s11_ds = lookup[("Ds", "S11_min_low")]
        self.assertAlmostEqual(s11_ds["delta_high_minus_low"], -6.0)
        self.assertAlmostEqual(s11_ds["normalized_strength"], 1.0)

    def test_missing_target_value_is_skipped_not_fatal(self):
        parameters, _fixed, outputs, design_rows, target_rows = _build_synthetic_oat()
        for row in target_rows:
            if row["design_id"] == "OAT-002-Hs-LOW":
                row["f_res_low"] = ""
        screening_rows, summary_rows, _warnings = screening.analyze_oat(
            design_rows, target_rows, parameters, outputs
        )
        rec = next(row for row in screening_rows if row["symbol"] == "Hs" and row["target_id"] == "f_res_low")
        self.assertIsNone(rec["delta_high_minus_low"])
        self.assertIsNone(rec["normalized_strength"])
        self.assertIn("missing low value", rec["note"])
        hs_summary = next(row for row in summary_rows if row["symbol"] == "Hs")
        self.assertEqual(hs_summary["n_primary_targets_scored"], 9)

    def test_missing_design_row_raises_or_warns(self):
        parameters, _fixed, outputs, design_rows, target_rows = _build_synthetic_oat()
        broken = design_rows[:-1]
        target_rows = [row for row in target_rows if row["design_id"] != "OAT-009-tan_delta-HIGH"]
        screening_rows, summary_rows, warnings = screening.analyze_oat(broken, target_rows, parameters, outputs)
        self.assertEqual(len(screening_rows), 14 * 9)
        self.assertTrue(any("OAT design rows missing" in warning for warning in warnings))
        self.assertTrue(any(row["symbol"] == "tan_delta" for row in summary_rows))
        self.assertTrue(any(row["symbol"] == "tan_delta" and row["abs_delta"] is None for row in screening_rows))


class LHSTests(unittest.TestCase):
    def test_lhs_rows_reproducibility_bounds_and_stratification(self):
        parameters = metadata.load_parameters(META)
        fixed_rows = metadata.load_fixed_parameters(META)
        tokens = ["a", "Ds", "eps_r"]  # deliberately unsorted; canonical order expected
        rows, factor_manifest = lhs.generate_lhs_designs(parameters, fixed_rows, tokens, n=50, seed=42)
        self.assertEqual([item["symbol"] for item in factor_manifest], ["Ds", "a", "eps_r"])
        self.assertEqual(len(rows), 50)
        self.assertEqual(rows[0]["design_id"], "LHS-0001")
        self.assertEqual(rows[-1]["design_id"], "LHS-0050")
        self.assertTrue(all(row["stage"] == "lhs" and row["level"] == "lhs" for row in rows))
        self.assertEqual(rows[0]["varied_param"], "Ds|a|eps_r")

        columns = designs.design_columns(parameters)
        errors, _warnings = designs.validate_design_rows(rows, columns, parameters, fixed_rows, False)
        self.assertEqual(errors, [])

        active = {param["symbol"]: param for param in metadata.active_parameters(parameters)}
        for row in rows:
            self.assertEqual(row["Hs_mm"], active["Hs"]["baseline"])
            self.assertEqual(row["Wf_mm"], active["Wf"]["baseline"])
            self.assertEqual(row["h_sub_mm"], active["h_sub"]["baseline"])
            expected_s = designs.format_decimal(Decimal("2.0") - Decimal(row["a_mm"]))
            self.assertEqual(row["s_derived_mm"], expected_s)
            for symbol in ("Ds", "a", "eps_r"):
                param = active[symbol]
                value = float(row[param["column"]])
                self.assertGreaterEqual(value, float(param["low"]))
                self.assertLessEqual(value, float(param["high"]))

        # Each selected factor is stratified: exactly one sample per 1/n stratum.
        n = len(rows)
        for symbol in ("Ds", "a", "eps_r"):
            param = active[symbol]
            low, high = float(param["low"]), float(param["high"])
            strata = []
            for row in rows:
                value = float(row[param["column"]])
                index = int((value - low) / (high - low) * n)
                index = min(max(index, 0), n - 1)
                strata.append(index)
            self.assertEqual(sorted(strata), list(range(n)), f"stratification failed for {symbol}")

        rows_same, _ = lhs.generate_lhs_designs(parameters, fixed_rows, tokens, n=50, seed=42)
        self.assertEqual(rows_same, rows)
        rows_other, _ = lhs.generate_lhs_designs(parameters, fixed_rows, tokens, n=50, seed=43)
        self.assertNotEqual(rows_other, rows)

    def test_factor_resolution_and_validation(self):
        parameters = metadata.load_parameters(META)
        fixed_rows = metadata.load_fixed_parameters(META)
        self.assertEqual([p["symbol"] for p in lhs.resolve_factors(parameters, ["P08", "Ds"])], ["Ds", "eps_r"])
        with self.assertRaisesRegex(ValueError, "unknown or inactive factor"):
            lhs.resolve_factors(parameters, ["nope"])
        with self.assertRaisesRegex(ValueError, "listed more than once"):
            lhs.resolve_factors(parameters, ["Ds", "P01"])
        with self.assertRaisesRegex(ValueError, "at least 2"):
            lhs.generate_lhs_designs(parameters, fixed_rows, ["Ds"], n=1)

    def test_write_lhs_design_requires_confirmed_ranges_unless_override(self):
        parameters = metadata.load_parameters(META)
        with tempfile.TemporaryDirectory() as tmp:
            md = make_temp_metadata(tmp)
            output = Path(tmp) / "lhs_requests.csv"
            with self.assertRaisesRegex(ValueError, "not confirmed yet"):
                lhs.write_lhs_design(md, output, ["Ds", "a", "eps_r"], n=12, seed=7)
            self.assertFalse(output.exists())

            out, manifest_path, rows, manifest = lhs.write_lhs_design(
                md, output, ["Ds", "a", "eps_r"], n=12, seed=7, allow_provisional=True
            )
            self.assertEqual(out, output)
            self.assertEqual(len(rows), 12)
            self.assertTrue(output.exists())
            data = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(data["status"], "dry_run_provisional_factors")
            self.assertEqual([item["symbol"] for item in data["factors"]], ["Ds", "a", "eps_r"])
            self.assertEqual(len(data["fixed_inputs"]), 6)
            self.assertEqual(data["mesh_constraint"]["pitch_mm"], 2.0)
            self.assertEqual(manifest["seed"], 7)

            # Mark selected parameters as confirmed and write without override.
            replace_csv_rows(
                md / "parameters.csv",
                lambda all_rows: [
                    {**row, "status": "confirmed"} if row["symbol"] in {"Ds", "a", "eps_r"} else row
                    for row in all_rows
                ],
            )
            out2, manifest_path2, _rows2, _manifest2 = lhs.write_lhs_design(
                md, output, ["Ds", "a", "eps_r"], n=12, seed=7
            )
            data2 = json.loads(manifest_path2.read_text(encoding="utf-8"))
            self.assertEqual(data2["status"], "confirmed_factors")
            self.assertEqual(data2["provisional_factors"], [])
            with out2.open("r", encoding="utf-8", newline="") as handle:
                header = next(csv.reader(handle))
            self.assertEqual(header[0], "design_id")
            self.assertIn("s_derived_mm", header)

    def test_write_lhs_design_rejects_unconfirmed_factor_without_override(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = make_temp_metadata(tmp)
            replace_csv_rows(
                md / "parameters.csv",
                lambda all_rows: [
                    {**row, "status": "confirmed"} if row["symbol"] in {"Ds", "a"} else row
                    for row in all_rows
                ],
            )
            with self.assertRaisesRegex(ValueError, "eps_r"):
                lhs.write_lhs_design(md, Path(tmp) / "lhs.csv", ["Ds", "a", "eps_r"], n=8)


if __name__ == "__main__":
    unittest.main()
