"""Validated adapters for data produced by work package A."""

from collections.abc import Mapping

import numpy as np


_A_MEASURED_REQUIRED = (
    "t_ms",
    "theta_L_deg",
    "theta_R_deg",
    "valid_L",
    "valid_R",
    "confidence",
)


def adapt_a_measured(measured: Mapping[str, object]) -> dict[str, np.ndarray]:
    """Copy and validate A's measured mapping without inventing derived values.

    A's measured schema already provides left/right validity flags. The adapter
    preserves every supplied field and its name, and checks that each flag is
    binary. Consumers must use the corresponding validity flag before using an
    eye angle. No truth data is accepted by this function.
    """
    missing = [name for name in _A_MEASURED_REQUIRED if name not in measured]
    if missing:
        raise ValueError(f"A measured data is missing required fields: {', '.join(missing)}")

    adapted = {name: np.asarray(values).copy() for name, values in measured.items()}
    if any(values.ndim != 1 for values in adapted.values()):
        raise ValueError("A measured fields must be one-dimensional arrays")
    lengths = {name: len(values) for name, values in adapted.items()}
    if len(set(lengths.values())) > 1:
        raise ValueError("A measured fields must have matching lengths")

    for name in ("valid_L", "valid_R"):
        flags = adapted[name]
        if not np.isin(flags, (0, 1)).all():
            raise ValueError(f"{name} must contain only 0 or 1")
    return adapted
