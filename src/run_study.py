"""Run the study grid and save per-cell summaries to ``data/results``.

Usage, from the repo root:

    python -m src.run_study                    # full study, blocks A-C
    python -m src.run_study --blocks A --jobs 8
    python -m src.run_study --pilot            # R = 50, I = 199, quick

Each block is written as ``summary_<block>.csv`` (``pilot_summary_<block>``
with ``--pilot``). Replication-level rows are reduced per cell inside
the workers, so memory stays flat however large the grid.
"""

from __future__ import annotations

import argparse
import sys
import time

from logic.analysis import summarize
from logic.data_io import save
from logic.experiments import BLOCKS, RunSettings, run_grid

PILOT = {"n_reps": 50, "n_bank": 199, "n_ci": 20}
"""Budget of ``--pilot``: enough to check cost and the theta grid."""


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
    return parser.parse_args(argv)


def settings_from(args: argparse.Namespace) -> RunSettings:
    """The Monte Carlo budget implied by the options."""
    if args.pilot:
        return RunSettings(**PILOT)
    return RunSettings(n_reps=args.reps, n_bank=args.bank, n_ci=args.ci)


def main(argv: list[str] | None = None) -> int:
    """Run the requested blocks and save their summaries."""
    args = parse_args(argv)
    settings = settings_from(args)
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
