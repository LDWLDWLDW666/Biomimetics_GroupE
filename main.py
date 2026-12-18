"""Generate A-group scenario data for the E-group integration pipeline."""

import argparse
from pathlib import Path

from sim import interface
from sim.generator import generate, make_config
from sim.scenarios import get_scenario

from integration.adapters import adapt_a_measured
from config.settings import DEFAULT_RANDOM_SEED, SCENARIO_NAMES, SCENARIO_OUTPUT_ROOT


def run_a_generation(
    seed: int = DEFAULT_RANDOM_SEED,
    output_root: str | Path = SCENARIO_OUTPUT_ROOT,
) -> list[tuple[Path, Path]]:
    """Generate and save four A scenarios into separate measured/truth folders."""
    output_root = Path(output_root)
    measured_dir = output_root / "measured"
    truth_dir = output_root / "truth"
    measured_dir.mkdir(parents=True, exist_ok=True)
    truth_dir.mkdir(parents=True, exist_ok=True)

    # Keep A's current preset and sampling defaults; only set the requested seed.
    cfg = make_config(seed=seed)
    outputs = []
    for scenario_name in SCENARIO_NAMES:
        scenario = get_scenario(scenario_name)
        measured, truth = generate(scenario, cfg)
        measured = adapt_a_measured(measured)

        measured_path = measured_dir / f"{scenario_name}_s{seed}.csv"
        truth_path = truth_dir / f"{scenario_name}_s{seed}_truth.csv"
        interface.write_csv(measured_path, measured, interface.MEASURED_NAMES)
        # Truth is only passed to the evaluation data output, never to adapters.
        interface.write_csv(truth_path, truth, interface.TRUTH_NAMES)
        outputs.append((measured_path, truth_path))
    return outputs


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(description="Generate A-group data for E-group integration")
    parser.add_argument(
        "--seed", type=int, default=DEFAULT_RANDOM_SEED,
        help=f"fixed random seed (default: {DEFAULT_RANDOM_SEED})",
    )
    parser.add_argument(
        "--output-root",
        default=str(SCENARIO_OUTPUT_ROOT),
        help="root directory for measured/ and truth/ CSV files",
    )
    args = parser.parse_args(argv)

    for measured_path, truth_path in run_a_generation(args.seed, args.output_root):
        print(f"Wrote measured: {measured_path}")
        print(f"Wrote truth:    {truth_path}")


if __name__ == "__main__":
    main()
