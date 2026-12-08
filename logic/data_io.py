"""Load and save study results under ``data/``.

Results are plain CSV: the environment has no parquet engine, and CSV
keeps the tables readable without Python. ``data/`` is not versioned
(only its ``.gitkeep`` is), so results are regenerated with
``python -m src.run_study`` rather than committed.
"""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RESULTS_DIR = ROOT / "data" / "results"
"""Default folder for Monte Carlo outputs."""


def results_path(name: str, folder: Path | None = None) -> Path:
    """Path of a named result table, e.g. ``"summary_A"``.

    Args:
        name: Table name without extension.
        folder: Override of `RESULTS_DIR`.

    Returns:
        ``<folder>/<name>.csv``.
    """
    return (folder or RESULTS_DIR) / f"{name}.csv"


def save(frame: pd.DataFrame, name: str, folder: Path | None = None
         ) -> Path:
    """Write a table as CSV, creating the folder if needed.

    Args:
        frame: The table.
        name: Table name without extension.
        folder: Override of `RESULTS_DIR`.

    Returns:
        The path written.
    """
    path = results_path(name, folder)
    path.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(path, index=False)
    return path


def load(name: str, folder: Path | None = None) -> pd.DataFrame:
    """Read a table written by `save`.

    Args:
        name: Table name without extension.
        folder: Override of `RESULTS_DIR`.

    Returns:
        The table.

    Raises:
        FileNotFoundError: If the table has not been generated yet; the
            message says how to generate it.
    """
    path = results_path(name, folder)
    if not path.exists():
        raise FileNotFoundError(
            f"{path} not found; generate it with `python -m src.run_study`"
        )
    return pd.read_csv(path)
