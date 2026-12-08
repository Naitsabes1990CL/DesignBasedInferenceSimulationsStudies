"""Run cells of the grid: replications x effect sizes, all inference.

Reference: `references/Study_Spec.md` §6-7.

For one cell the runner builds the world and the design, draws one
randomization bank for the FRT, then processes assignments in batches.
Each batch is injected once (`injection`) and evaluated at every effect
size: HT estimate, conservative variance, z-test, FRT p-value, and for
the first ``n_ci`` replications the inverted FRT interval.

Seeds come from the cell's `Cell.assignment_key`, which leaves out the
world: worlds C and H see identical assignments, and their untreated
outcomes are identical too, so any C-versus-H difference is the effect
heterogeneity alone.
"""

from __future__ import annotations

import zlib
from dataclasses import dataclass
from functools import lru_cache

import numpy as np
import pandas as pd
from joblib import Parallel, delayed

from ..designs import make_design
from ..designs.base import Design
from ..dgp.builder import Population, build_population
from ..dgp.specs import CarryoverRegime
from ..dgp.worlds import WORLDS
from ..estimators.ht import ht_estimate
from ..estimators.inference import (
    RandomizationBank,
    frt_interval,
    frt_pvalue,
    own_exposure_sums,
    z_test,
)
from ..estimators.variance import variance_bound
from .grid import AUTOCORRELATION, HORIZONS, SPILLOVER, Cell
from .injection import InjectedBatch, inject
from .oracle import crossing_share, predicted_bias, truth


@dataclass(frozen=True)
class RunSettings:
    """How much Monte Carlo to spend per cell.

    Attributes:
        thetas: Effect sizes injected into every assignment. The pilot
            set the range: switchbacks reach high power by 0.3, while
            the cluster designs need up to about 1.
        n_reps: Assignments drawn per cell (``R``).
        n_bank: Redraws in the FRT bank (``I``).
        n_ci: Replications that also get the inverted FRT interval.
        batch_size: Assignments processed at once (memory bound).
        ci_points: Grid points per inverted interval.
        seed: Root seed of the whole study.
    """

    thetas: tuple[float, ...] = (0.0, 0.05, 0.1, 0.15, 0.2, 0.3, 0.45,
                                 0.6, 0.8, 1.0, 1.25)
    n_reps: int = 1000
    n_bank: int = 999
    n_ci: int = 200
    batch_size: int = 100
    ci_points: int = 121
    seed: int = 20261208


@lru_cache(maxsize=64)
def _population(world: str, m: int, spillover: str, autocorrelation: str,
                regime: str) -> Population:
    """Build (once per process) a world at the longest horizon."""
    phi_route, phi_nbr = SPILLOVER[spillover]
    rho_eps, rho_period = AUTOCORRELATION[autocorrelation]
    spec = (WORLDS[world]
            .with_network(n_periods=max(HORIZONS))
            .with_noise(rho_eps=rho_eps, rho_period=rho_period)
            .with_effects(m=m, phi_route=phi_route, phi_nbr=phi_nbr,
                          regime=CarryoverRegime(regime)))
    return build_population(spec)


def cell_population(cell: Cell) -> Population:
    """The frozen world of a cell, truncated to its horizon."""
    return _population(cell.world, cell.m, cell.spillover,
                       cell.autocorrelation, cell.regime
                       ).truncate(cell.n_periods)


def cell_design(cell: Cell, population: Population) -> Design:
    """The design of a cell."""
    return make_design(cell.design, population.network, cell.m,
                       cell.n_periods, cell.g)


def _rngs(cell: Cell, seed: int) -> tuple[np.random.Generator, ...]:
    """Independent generators for assignments and the FRT bank."""
    key = zlib.crc32(cell.assignment_key.encode())
    children = np.random.SeedSequence([seed, key]).spawn(2)
    return tuple(np.random.default_rng(child) for child in children)


def _ci_grid(estimate: np.ndarray, spread: np.ndarray, points: int
             ) -> np.ndarray:
    """Candidate ``τ₀`` grids centred on each estimate."""
    offsets = np.linspace(-5.0, 5.0, points)
    return estimate[:, None] + spread[:, None] * offsets[None, :]


def _frt_ci(batch: InjectedBatch, bank: RandomizationBank,
            estimate: np.ndarray, redrawn: np.ndarray, points: int
            ) -> tuple[np.ndarray, np.ndarray]:
    """Inverted FRT intervals for every assignment of a batch."""
    exposure = own_exposure_sums(bank.design, batch.paths, bank.decay)
    shift = bank.self_exposure[None, :] - bank.redrawn_estimates(exposure)
    spread = np.maximum(redrawn.std(axis=1), 1e-9)
    grid = _ci_grid(estimate, spread, points)
    return frt_interval(estimate, redrawn, shift, grid)


def _batch_rows(batch: InjectedBatch, bank: RandomizationBank,
                settings: RunSettings, first_rep: int) -> list[dict]:
    """Every statistic of one batch at every effect size."""
    design = bank.design
    base_est = ht_estimate(design, batch.paths, batch.base_sums)
    unit_est = ht_estimate(design, batch.paths, batch.unit_sums)
    base_redrawn = bank.redrawn_estimates(batch.base_sums)
    unit_redrawn = bank.redrawn_estimates(batch.unit_sums)
    n_ci = int(np.clip(settings.n_ci - first_rep, 0, batch.size))
    rows = []
    for theta in settings.thetas:
        estimate = base_est + theta * unit_est
        variance = variance_bound(design, batch.paths, batch.sums(theta))
        p_z, lo_z, hi_z = z_test(estimate, variance)
        redrawn = base_redrawn + theta * unit_redrawn
        lo_f = np.full(batch.size, np.nan)
        hi_f = np.full(batch.size, np.nan)
        if n_ci:
            sub = InjectedBatch(batch.paths[:n_ci], batch.base_sums[:n_ci],
                                batch.unit_sums[:n_ci])
            lo_f[:n_ci], hi_f[:n_ci] = _frt_ci(
                sub, bank, estimate[:n_ci], redrawn[:n_ci],
                settings.ci_points)
        rows.append({
            "theta": theta, "rep": first_rep + np.arange(batch.size),
            "estimate": estimate, "variance": variance, "p_z": p_z,
            "ci_z_lo": lo_z, "ci_z_hi": hi_z,
            "p_frt": frt_pvalue(estimate, redrawn),
            "ci_frt_lo": lo_f, "ci_frt_hi": hi_f,
        })
    return rows


def _cell_metadata(cell: Cell, population: Population, design: Design
                   ) -> dict:
    """Columns that are constant within a cell."""
    effects = population.world.effects
    return {
        **cell.as_row(), "design_name": design.name,
        "phi_route": effects.phi_route, "phi_nbr": effects.phi_nbr,
        "n_flights": design.network.n_flights,
        "n_blocks": design.n_blocks,
        "n_rows": design.network.n_flights * (cell.n_periods - cell.m),
        "independent_draws": design.independent_draws,
        "crossing_share": crossing_share(design),
    }


def run_cell(cell: Cell, settings: RunSettings = RunSettings()
             ) -> pd.DataFrame:
    """All replications and effect sizes of one cell, one row each.

    Args:
        cell: The configuration.
        settings: Monte Carlo budget.

    Returns:
        Long table: one row per ``(rep, theta)`` with the estimate, its
        variance, both p-values, both intervals, the truth, the
        predicted bias and the cell's metadata.
    """
    population = cell_population(cell)
    design = cell_design(cell, population)
    rng_draws, rng_bank = _rngs(cell, settings.seed)
    bank = RandomizationBank.draw(design, rng_bank, settings.n_bank,
                                  population.decay)
    rows = []
    for first in range(0, settings.n_reps, settings.batch_size):
        size = min(settings.batch_size, settings.n_reps - first)
        batch = inject(population, design,
                       design.draw_blocks(rng_draws, size))
        rows += _batch_rows(batch, bank, settings, first)
    frame = pd.concat([pd.DataFrame(row) for row in rows],
                      ignore_index=True)
    return _attach_truth(frame, cell, population, design)


def _attach_truth(frame: pd.DataFrame, cell: Cell, population: Population,
                  design: Design) -> pd.DataFrame:
    """Add the truth, the predicted bias and the cell metadata."""
    thetas = frame["theta"].unique()
    oracle = pd.DataFrame([
        {"theta": theta, **truth(population, theta),
         "predicted_bias": predicted_bias(population, design, theta)}
        for theta in thetas])
    frame = frame.merge(oracle, on="theta", how="left")
    for column, value in _cell_metadata(cell, population, design).items():
        frame[column] = value
    return frame


def run_grid(cells: list[Cell], settings: RunSettings = RunSettings(),
             reduce=None, n_jobs: int = 1, verbose: int = 0
             ) -> pd.DataFrame:
    """Run many cells, optionally in parallel, optionally reduced.

    Args:
        cells: The cells to run.
        settings: Monte Carlo budget, shared by all cells.
        reduce: Optional ``f(frame) -> frame`` applied to each cell's
            long table before it is returned, e.g. a summary, so the
            replication-level rows never accumulate in memory.
        n_jobs: Worker processes (joblib); 1 runs in-process.
        verbose: joblib verbosity.

    Returns:
        The concatenated (possibly reduced) tables.
    """
    def job(cell: Cell) -> pd.DataFrame:
        frame = run_cell(cell, settings)
        return frame if reduce is None else reduce(frame)

    frames = Parallel(n_jobs=n_jobs, verbose=verbose)(
        delayed(job)(cell) for cell in cells)
    return pd.concat(frames, ignore_index=True)
