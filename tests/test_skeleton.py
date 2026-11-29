"""Basic checks that the E-group scaffold exists and imports."""
import importlib
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class SkeletonTests(unittest.TestCase):
    def test_skeleton_paths_exist(self) -> None:
        paths = [
            "integration/__init__.py", "integration/adapters.py", "integration/strategies.py",
            "evaluation/__init__.py", "evaluation/metrics.py", "evaluation/summary.py",
            "config/__init__.py", "config/settings.py",
            "data/scenarios", "data/results/timeseries", "data/results/summary", "data/results/plots",
            "demo/__init__.py", "demo/visualization.py", "main.py",
        ]
        for path in paths:
            with self.subTest(path=path):
                self.assertTrue((ROOT / path).exists())

    def test_skeleton_modules_import(self) -> None:
        modules = [
            "integration", "integration.adapters", "integration.strategies",
            "evaluation", "evaluation.metrics", "evaluation.summary",
            "config", "config.settings", "demo", "demo.visualization", "main",
        ]
        for module in modules:
            with self.subTest(module=module):
                self.assertIsNotNone(importlib.import_module(module))


if __name__ == "__main__":
    unittest.main()
