"""Tests for the first A-to-E data generation integration stage."""

import csv
import tempfile
import unittest
from pathlib import Path

import numpy as np

from integration.adapters import adapt_a_measured
from config.settings import SCENARIO_NAMES
from main import run_a_generation
from sim import interface


class AToEGenerationTests(unittest.TestCase):
    def test_all_scenarios_generate_aligned_separate_csvs(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            output_root = Path(temporary_directory) / "scenarios"
            outputs = run_a_generation(seed=0, output_root=output_root)

            self.assertEqual(len(outputs), 4)
            self.assertEqual([m.stem.removesuffix("_s0") for m, _ in outputs], list(SCENARIO_NAMES))
            for measured_path, truth_path in outputs:
                self.assertEqual(measured_path.parent, output_root / "measured")
                self.assertEqual(truth_path.parent, output_root / "truth")
                self.assertTrue(measured_path.is_file())
                self.assertTrue(truth_path.is_file())
                self.assertIn("_s0", measured_path.name)
                self.assertIn("_s0", truth_path.name)

                with measured_path.open(newline="", encoding="utf-8") as file:
                    measured_header = next(csv.reader(file))
                with truth_path.open(newline="", encoding="utf-8") as file:
                    truth_header = next(csv.reader(file))
                self.assertEqual(measured_header, interface.MEASURED_NAMES)
                self.assertEqual(truth_header, interface.TRUTH_NAMES)
                self.assertEqual(set(measured_header) & set(truth_header), {"t_ms"})

                measured = interface.read_csv(measured_path)
                truth = interface.read_csv(truth_path)
                self.assertEqual(len(measured["t_ms"]), len(truth["t_ms"]))
                np.testing.assert_array_equal(measured["t_ms"], truth["t_ms"])

    def test_fixed_seed_is_reproducible(self):
        with tempfile.TemporaryDirectory() as temporary_directory:
            first_root = Path(temporary_directory) / "first"
            second_root = Path(temporary_directory) / "second"
            first_outputs = run_a_generation(seed=27, output_root=first_root)
            second_outputs = run_a_generation(seed=27, output_root=second_root)

            for first_pair, second_pair in zip(first_outputs, second_outputs):
                for first_path, second_path in zip(first_pair, second_pair):
                    self.assertEqual(first_path.read_bytes(), second_path.read_bytes())

    def test_adapter_preserves_fields_and_validity_flags(self):
        measured = {
            "t_ms": np.array([0.0, 10.0]),
            "theta_L_deg": np.array([1.0, np.nan]),
            "theta_R_deg": np.array([-1.0, np.nan]),
            "valid_L": np.array([1, 0]),
            "valid_R": np.array([1, 0]),
            "confidence": np.array([0.9, 0.0]),
        }
        adapted = adapt_a_measured(measured)

        self.assertEqual(set(adapted), set(measured))
        for name in measured:
            np.testing.assert_equal(adapted[name], measured[name])
            self.assertIsNot(adapted[name], measured[name])

    def test_adapter_rejects_non_binary_validity_flags(self):
        measured = {
            "t_ms": np.array([0.0]),
            "theta_L_deg": np.array([1.0]),
            "theta_R_deg": np.array([-1.0]),
            "valid_L": np.array([2]),
            "valid_R": np.array([1]),
            "confidence": np.array([0.9]),
        }
        with self.assertRaisesRegex(ValueError, "valid_L"):
            adapt_a_measured(measured)


if __name__ == "__main__":
    unittest.main()
