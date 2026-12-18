"""Confirmed defaults for the A-to-E scenario data generation stage."""

from pathlib import Path


DEFAULT_RANDOM_SEED = 0
SCENARIO_NAMES = (
    "near_far",
    "same_depth_scan",
    "blink_loss",
    "threshold_jitter",
)
SCENARIO_OUTPUT_ROOT = Path("data/scenarios")

