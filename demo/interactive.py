"""Export a standalone interactive view of the illustrative simulation."""

import argparse
import json
from pathlib import Path

import numpy as np

from config.settings import SCENARIO_NAMES
from demo.prototype import simulate_controls
from sim.generator import generate, make_config
from sim.scenarios import get_scenario


def export_dashboard(output_dir="data/results/interactive", seed=0):
    scenarios = {}
    for name in SCENARIO_NAMES:
        measured, truth = generate(get_scenario(name), make_config(seed=seed))
        commands, lens, states, valid = simulate_controls(measured)
        # Truth enters the display/evaluation data after control has finished.
        sample = slice(None, None, 5)
        scenarios[name] = {
            "time": np.round(truth["t_ms"][sample] / 1000, 3).tolist(),
            "target": np.round(truth["demand_true_D"][sample], 4).tolist(),
            "lens": np.round(lens[:, sample], 4).tolist(),
            "command": np.round(commands[:, sample], 4).tolist(),
            "state": states[:, sample].tolist(),
            "valid": valid[sample].tolist(),
        }
    template = Path(__file__).with_name("dashboard.html").read_text(encoding="utf-8")
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    path = output_dir / "index.html"
    path.write_text(template.replace("/* SCENARIO_DATA */", json.dumps(scenarios, separators=(",", ":"))), encoding="utf-8")
    return path


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export the interactive simulation dashboard")
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--output-dir", default="data/results/interactive")
    args = parser.parse_args()
    print(f"Open {export_dashboard(args.output_dir, args.seed)}")
