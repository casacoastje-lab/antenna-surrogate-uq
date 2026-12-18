from __future__ import annotations

import csv
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from _helpers import ROOT, synthetic_rows, write_response_csv
from test_baseline_qa import _prepare_project
from test_oat_and_lhs import _build_synthetic_oat
import common


def _run(script_name: str, *args: object) -> subprocess.CompletedProcess[str]:
    command = [sys.executable, str(ROOT / "scripts" / script_name), *[str(arg) for arg in args]]
    return subprocess.run(
        command,
        cwd=str(ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=60,
    )


class ScriptCLITests(unittest.TestCase):
    def test_01_and_02_cli(self):
        result = _run("01_validate_parameters.py")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("PASSED", result.stdout)

        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "oat.csv"
            result = _run("02_generate_oat.py", "--output", out)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("19 OAT runs", result.stdout)
            with out.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 19)
            self.assertIn("provisional", result.stdout.lower())

    def test_03_and_05_cli_on_registered_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw_dir = root / "raw"
            processed_dir = root / "processed"
            design_dir = root / "design"
            raw_dir.mkdir()
            design_dir.mkdir()
            shutil.copy(ROOT / "design" / "oat_requests.csv", design_dir / "oat_requests.csv")
            write_response_csv(raw_dir / "BASE-000-NOMINAL.csv", synthetic_rows())
            rows = synthetic_rows()
            for row in rows:
                row["realized_gain_dBi"] = row["realized_gain_dBi"] + 0.5
            write_response_csv(raw_dir / "OAT-006-a-LOW.csv", rows)
            write_response_csv(raw_dir / "UNREGISTERED.csv", synthetic_rows())

            result = _run(
                "03_parse_exports.py",
                "--raw-dir", raw_dir,
                "--processed-dir", processed_dir,
                "--design-dir", design_dir,
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("UNREGISTERED.csv: design_id 'UNREGISTERED' is not registered", result.stdout)
            self.assertIn("Cleaned 2 export(s)", result.stdout)
            self.assertTrue((processed_dir / "export_index.csv").exists())
            self.assertTrue((processed_dir / "clean" / "BASE-000-NOMINAL.csv").exists())

            (raw_dir / "UNREGISTERED.csv").unlink()
            result = _run(
                "03_parse_exports.py",
                "--raw-dir", raw_dir,
                "--processed-dir", processed_dir,
                "--design-dir", design_dir,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Cleaned 2 export(s); 0 error(s).", result.stdout)

            result = _run("05_extract_targets.py", "--processed-dir", processed_dir)
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Extracted 14 targets for 2 design(s)", result.stdout)
            with (processed_dir / "targets.csv").open("r", encoding="utf-8", newline="") as handle:
                target_rows = {row["design_id"]: row for row in csv.DictReader(handle)}
            self.assertEqual(set(target_rows), {"BASE-000-NOMINAL", "OAT-006-a-LOW"})
            self.assertAlmostEqual(float(target_rows["BASE-000-NOMINAL"]["S11_worst_2g"]), -8.31)
            self.assertEqual(target_rows["BASE-000-NOMINAL"]["qa_flags"], "")

    def test_05_cli_errors_without_cleaned_exports(self):
        with tempfile.TemporaryDirectory() as tmp:
            result = _run("05_extract_targets.py", "--processed-dir", Path(tmp) / "processed")
            self.assertEqual(result.returncode, 1)
            self.assertIn("no cleaned response files", result.stdout)

    def test_04_cli_writes_baseline_reports(self):
        with tempfile.TemporaryDirectory() as tmp:
            md, processed = _prepare_project(tmp)
            result = _run(
                "04_qa_baseline.py",
                "--metadata-dir", md,
                "--processed-dir", processed,
                "--design-id", "BASE-000-NOMINAL",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("Baseline QA report", result.stdout)
            report = processed / "baseline_qa.csv"
            summary = processed / "baseline_qa_summary.txt"
            self.assertTrue(report.exists())
            self.assertTrue(summary.exists())
            with report.open("r", encoding="utf-8", newline="") as handle:
                rows = list(csv.DictReader(handle))
            self.assertEqual(len(rows), 10)
            self.assertEqual(rows[0]["metric_id"], "s11_at_2g4_dB")
            self.assertIn("NOTE: these tolerances are provisional", summary.read_text(encoding="utf-8"))

    def test_06_cli_on_synthetic_oat_targets(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            parameters, fixed_rows, outputs, design_rows, target_rows = _build_synthetic_oat()
            design_file = root / "oat.csv"
            common.write_csv(design_file, ["design_id"] + ["stage", "sample_type", "varied_param", "level"] + [p["column"] for p in parameters if p["active"] == "yes"] + ["s_derived_mm", "p_fixed_mm"], design_rows)
            processed = root / "processed"
            target_columns = ["design_id"] + [row["target_id"] for row in outputs] + ["qa_flags"]
            common.write_csv(processed / "targets.csv", target_columns, target_rows)
            result = _run(
                "06_analyze_oat.py",
                "--processed-dir", processed,
                "--design-file", design_file,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("OAT screening summary", result.stdout)
            with (processed / "oat_screening_summary.csv").open("r", encoding="utf-8", newline="") as handle:
                summary_rows = list(csv.DictReader(handle))
            self.assertEqual(len(summary_rows), 9)
            self.assertEqual(summary_rows[0]["symbol"], "Ds")
            self.assertAlmostEqual(float(summary_rows[0]["mean_normalized_strength_primary"]), 0.2)
            with (processed / "oat_screening.csv").open("r", encoding="utf-8", newline="") as handle:
                screening_rows = list(csv.DictReader(handle))
            self.assertEqual(len(screening_rows), 14 * 9)

    def test_07_cli_requires_confirmation_and_supports_dry_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "lhs.csv"
            result = _run(
                "07_generate_lhs.py",
                "--output", out,
                "--factors", "Ds", "a", "eps_r",
                "--n", "10",
                "--seed", "5",
            )
            self.assertEqual(result.returncode, 1)
            self.assertIn("not confirmed yet", result.stdout)
            self.assertFalse(out.exists())

            result = _run(
                "07_generate_lhs.py",
                "--output", out,
                "--factors", "Ds", "a", "eps_r",
                "--n", "10",
                "--seed", "5",
                "--allow-provisional",
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn("dry run with provisional factors", result.stdout)
            self.assertTrue(out.exists())
            manifest_path = out.with_suffix(".manifest.json")
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            self.assertEqual(manifest["n"], 10)
            self.assertEqual(manifest["seed"], 5)
            self.assertEqual(manifest["status"], "dry_run_provisional_factors")


if __name__ == "__main__":
    unittest.main()
