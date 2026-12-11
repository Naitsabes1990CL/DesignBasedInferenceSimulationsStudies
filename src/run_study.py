"""Run the study grid and save per-cell summaries to ``data/results``.

Usage, from the repo root:

    python -m src.run_study                    # full study, blocks A-C
    python -m src.run_study --blocks A --jobs 8
    python -m src.run_study --pilot            # R = 50, I = 199, quick
    python -m src.run_study --showcase         # replication-level, 5 cells

Each block is written as ``summary_<block>.csv`` (``pilot_summary_<block>``
with ``--pilot``). Replication-level rows are reduced per cell inside
the workers, so memory stays flat however large the grid. ``--showcase``
instead keeps every replication of five cells (`showcase_cells`), for
figures that show whole sampling distributions.
"""

from __future__ import annotations

import argparse
import sys
import time

from logic.analysis import summarize
from logic.data_io import save
from logic.experiments import (
    BLOCKS,
    RunSettings,
    run_grid,
    showcase_cells,
)

PILOT = {"n_reps": 50, "n_bank": 199, "n_ci": 20}
"""Budget of ``--pilot``: enough to check cost and the theta grid."""

SHOWCASE_THETAS = (0.0, 0.3)
"""Effects kept in the showcase table: the null and the reference."""

SHOWCASE_COLUMNS = ("design_name", "world", "m", "n_periods", "theta",
                    "rep", "estimate", "tau", "p_z", "p_frt")
"""Columns kept in the showcase table."""


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """Command-line options."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--blocks", nargs="+", default=list(BLOCKS),
                        choices=list(BLOCKS))
    parser.add_argument("--reps", type=int, default=RunSettings.n_reps)
    parser.add_argument("--bank", type=int, default=RunSettings.n_bank)
    parser.add_argument("--ci", type=int, default=RunSettings.n_ci)
    parser.add_argument("--jobs", type=int, default=-1,
                        help="worker processes; -1 uses every core")
    parser.add_argument("--pilot", action="store_true")
    parser.add_argument("--showcase", action="store_true",
                        help="save replication-level rows of 5 cells")
    return parser.parse_args(argv)


def settings_from(args: argparse.Namespace) -> RunSettings:
    """The Monte Carlo budget implied by the options."""
    if args.pilot:
        return RunSettings(**PILOT)
    return RunSettings(n_reps=args.reps, n_bank=args.bank, n_ci=args.ci)


def run_showcase(settings: RunSettings, n_jobs: int) -> None:
    """Save every replication of the showcase cells."""
    settings = RunSettings(thetas=SHOWCASE_THETAS, n_reps=settings.n_reps,
                           n_bank=settings.n_bank, n_ci=settings.n_ci)
    frame = run_grid(showcase_cells(), settings, n_jobs=n_jobs)
    path = save(frame[list(SHOWCASE_COLUMNS)], "showcase")
    print(f"showcase: {len(frame)} rows -> {path}", flush=True)


def main(argv: list[str] | None = None) -> int:
    """Run the requested blocks and save their summaries."""
    args = parse_args(argv)
    settings = settings_from(args)
    if args.showcase:
        run_showcase(settings, args.jobs)
        return 0
    prefix = "pilot_summary" if args.pilot else "summary"
    for block in args.blocks:
        cells = BLOCKS[block]()
        start = time.perf_counter()
        summary = run_grid(cells, settings, reduce=summarize,
                           n_jobs=args.jobs)
        path = save(summary, f"{prefix}_{block}")
        minutes = (time.perf_counter() - start) / 60
        print(f"block {block}: {len(cells)} cells, {len(summary)} rows, "
              f"{minutes:.1f} min -> {path}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
