from __future__ import annotations

import shutil
import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT, make_temp_metadata, replace_csv_rows
import designs
import metadata


class MetadataValidationTests(unittest.TestCase):
    def test_repository_metadata_is_valid(self):
        errors, warnings, summary = metadata.validate_metadata(ROOT / "data" / "metadata")
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])
        self.assertEqual(summary["n_parameters"], 9)
        self.assertEqual(summary["n_active_parameters"], 9)
        self.assertEqual(summary["n_targets"], 14)
        self.assertEqual(summary["n_primary_targets"], 10)
        self.assertEqual(summary["n_secondary_targets"], 4)
        self.assertEqual(summary["n_baseline_metrics"], 10)

    def test_mesh_pitch_constraint_is_enforced(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = make_temp_metadata(tmp)
            replace_csv_rows(
                md / "fixed_parameters.csv",
                lambda rows: [
                    {**row, "value": "1.2"} if row["const_id"] == "mesh_pitch_mm" else row
                    for row in rows
                ],
            )
            errors, _warnings, _summary = metadata.validate_metadata(md)
            self.assertTrue(any("mesh aperture must satisfy" in error for error in errors), errors)

    def test_parameter_bounds_and_status_are_validated(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = make_temp_metadata(tmp)

            def mutate(rows):
                rows[0]["low"] = "19.0"  # low > baseline
                rows[1]["status"] = "maybe"
                rows[2]["active"] = "perhaps"
                return rows

            replace_csv_rows(md / "parameters.csv", mutate)
            errors, _warnings, _summary = metadata.validate_metadata(md)
            text = "\n".join(errors)
            self.assertIn("require low < baseline < high", text)
            self.assertIn("status 'maybe'", text)
            self.assertIn("active must be yes or no", text)

    def test_output_method_requirements_are_validated(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = make_temp_metadata(tmp)

            def mutate(rows):
                for row in rows:
                    if row["target_id"] == "f_5g_edge_lo":
                        row["threshold_dB"] = ""
                    if row["target_id"] == "gain_low":
                        row["source_column"] = "not_a_column"
                return rows

            replace_csv_rows(md / "outputs.csv", mutate)
            errors, _warnings, _summary = metadata.validate_metadata(md)
            text = "\n".join(errors)
            self.assertIn("threshold_dB", text)
            self.assertIn("source_column must be one of", text)

    def test_simulation_manifest_header_and_values(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = make_temp_metadata(tmp)
            replace_csv_rows(
                md / "simulations.csv",
                lambda rows: [
                    {
                        "design_id": "BASE-000-NOMINAL",
                        "stage": "oat",
                        "simulator": "HFSS",
                        "simulator_version": "2024 R1",
                        "solver": "FE",
                        "mesh_cells": "",
                        "air_domain_mm": "90x90x45",
                        "runtime_min": "-1",
                        "convergence_ok": "maybe",
                        "run_date": "",
                        "operator": "Anwar",
                        "raw_file": "BASE-000-NOMINAL.csv",
                        "notes": "",
                    }
                ],
            )
            errors, _warnings, _summary = metadata.validate_metadata(md)
            text = "\n".join(errors)
            self.assertIn("convergence_ok must be", text)
            self.assertIn("runtime_min must be non-negative", text)

    def test_malformed_csv_reports_error(self):
        with tempfile.TemporaryDirectory() as tmp:
            md = make_temp_metadata(tmp)
            (md / "parameters.csv").write_text("a,b\n1,2\n", encoding="utf-8")
            errors, _warnings, _summary = metadata.validate_metadata(md)
            self.assertTrue(any("missing required columns" in error for error in errors), errors)


class OATDesignTests(unittest.TestCase):
    def test_oat_table_has_expected_structure_and_spacing(self):
        with tempfile.TemporaryDirectory() as tmp:
            path, rows = designs.generate_oat_design(ROOT / "data" / "metadata", Path(tmp) / "oat.csv")
            self.assertTrue(path.exists())
            self.assertEqual(len(rows), 19)
            self.assertEqual(rows[0]["design_id"], "BASE-000-NOMINAL")
            self.assertEqual(rows[0]["varied_param"], "NONE")
            self.assertEqual(rows[0]["s_derived_mm"], "0.5")
            self.assertEqual(rows[0]["p_fixed_mm"], "2.0")
            by_pair = {(row["varied_param"], row["level"]): row for row in rows[1:]}
            self.assertEqual(len(by_pair), 18)
            self.assertEqual(by_pair[("a", "low")]["a_mm"], "1.45")
            self.assertEqual(by_pair[("a", "low")]["s_derived_mm"], "0.55")
            self.assertEqual(by_pair[("a", "high")]["a_mm"], "1.55")
            self.assertEqual(by_pair[("a", "high")]["s_derived_mm"], "0.45")
            # Every OAT row other than the varied factor stays at baseline.
            for row in rows[1:]:
                symbol = row["varied_param"]
                for param in metadata.active_parameters(metadata.load_parameters(ROOT / "data" / "metadata")):
                    if param["symbol"] == symbol:
                        continue
                    self.assertEqual(row[param["column"]], param["baseline"])
            self.assertEqual(sum(1 for row in rows if row["varied_param"] == "a" and row["level"] == "low"), 1)
            self.assertEqual(rows[-1]["design_id"], "OAT-009-tan_delta-HIGH")

    def test_validation_catches_wrong_derived_spacing_and_out_of_bounds(self):
        parameters = metadata.load_parameters(ROOT / "data" / "metadata")
        fixed_rows = metadata.load_fixed_parameters(ROOT / "data" / "metadata")
        rows = designs.build_oat_rows(parameters, fixed_rows)
        columns = designs.design_columns(parameters)
        errors, warnings = designs.validate_design_rows(rows, columns, parameters, fixed_rows, check_oat_structure=True)
        self.assertEqual(errors, [])
        self.assertEqual(warnings, [])

        bad_spacing = [dict(row) for row in rows]
        a_low = next(
            row for row in bad_spacing if row["varied_param"] == "a" and row["level"] == "low"
        )
        a_low["s_derived_mm"] = "0.50"
        errors, _ = designs.validate_design_rows(bad_spacing, columns, parameters, fixed_rows, True)
        self.assertTrue(any("inconsistent with p-a" in error for error in errors))

        bad_bounds = [dict(row) for row in rows]
        bad_bounds[1]["Ds_mm"] = "17.0"
        errors, _ = designs.validate_design_rows(bad_bounds, columns, parameters, fixed_rows, True)
        self.assertTrue(any("outside [17.9, 18.1]" in error for error in errors))

        missing_row = rows[:-1]
        errors, _ = designs.validate_design_rows(missing_row, columns, parameters, fixed_rows, True)
        self.assertTrue(any("exactly 19 rows" in error for error in errors))

    def test_validator_accepts_arbitrary_stage_lhs_bounds(self):
        parameters = metadata.load_parameters(ROOT / "data" / "metadata")
        fixed_rows = metadata.load_fixed_parameters(ROOT / "data" / "metadata")
        rows, _manifest = __import__("lhs").generate_lhs_designs(
            parameters, fixed_rows, ["Ds", "a"], n=10, seed=1
        )
        columns = designs.design_columns(parameters)
        errors, _warnings = designs.validate_design_rows(rows, columns, parameters, fixed_rows, False)
        self.assertEqual(errors, [])


if __name__ == "__main__":
    unittest.main()
