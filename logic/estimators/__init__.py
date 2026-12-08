"""Estimation and inference: Horvitz-Thompson, variance bounds, tests.

Reference: `references/Study_Spec.md` §5-6.

One estimator (`ht_estimate`), one conservative variance per design
(`variance_bound`), and two kinds of inference: the z-test (`z_test`)
and the Fisher randomization test with its inverted interval
(`RandomizationBank`, `frt_pvalue`, `frt_interval`).
"""

from .ht import block_sums, ht_estimate, ht_weights, window_indicators
from .inference import (
    Z_95,
    RandomizationBank,
    frt_interval,
    frt_pvalue,
    own_exposure_sums,
    z_test,
)
from .variance import (
    bojinov_bound,
    neyman_block_bound,
    pod_bound,
    switchback_bound,
    variance_bound,
)

__all__ = [
    "Z_95",
    "RandomizationBank",
    "block_sums",
    "bojinov_bound",
    "frt_interval",
    "frt_pvalue",
    "ht_estimate",
    "ht_weights",
    "neyman_block_bound",
    "own_exposure_sums",
    "pod_bound",
    "switchback_bound",
    "variance_bound",
    "window_indicators",
    "z_test",
]
