"""Analysis: summaries, Type I error, power and sample size.

Reference: `references/Study_Spec.md` §7.

`summarize` reduces the runner's replications to one row per cell and
effect size; `type_one_error`, `power_curves`, `required_horizon` and
`minimum_detectable_effect` read that summary.
"""

from .metrics import (
    ALPHA,
    CELL_KEYS,
    SCENARIO_KEYS,
    binomial_band,
    relative_bias,
    summarize,
)
from .power import TESTS, power_curves, size_adjusted, type_one_error
from .sample_size import (
    TARGET_POWER,
    minimum_detectable_effect,
    required_horizon,
)

__all__ = [
    "ALPHA",
    "CELL_KEYS",
    "SCENARIO_KEYS",
    "TARGET_POWER",
    "TESTS",
    "binomial_band",
    "minimum_detectable_effect",
    "power_curves",
    "relative_bias",
    "required_horizon",
    "size_adjusted",
    "summarize",
    "type_one_error",
]
