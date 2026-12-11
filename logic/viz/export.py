"""Save publication figures under ``figures/``.

``figures/post/<name>.png`` for the article and
``figures/paper/<name>.pdf`` for the manuscript. Both are committed, so
a published text always points at fixed files. Metadata that changes
on every run (creation dates) is stripped, so regenerating unchanged
figures leaves git clean.
"""

from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt

from .profiles import Profile

ROOT = Path(__file__).resolve().parents[2]
FIGURES_DIR = ROOT / "figures"
"""Default output folder."""


def save_figure(fig, name: str, profile: Profile,
                folder: Path | None = None) -> Path:
    """Write one figure for one profile and close it.

    Args:
        fig: The figure.
        name: File stem, e.g. ``"03_effect_decomposition"``.
        profile: Decides format and subfolder.
        folder: Override of `FIGURES_DIR`.

    Returns:
        The path written.
    """
    target = (folder or FIGURES_DIR) / profile.name
    target.mkdir(parents=True, exist_ok=True)
    if profile.name == "paper":
        path = target / f"{name}.pdf"
        fig.savefig(path, metadata={"CreationDate": None, "Creator": None,
                                    "Producer": None})
    else:
        path = target / f"{name}.png"
        fig.savefig(path, dpi=profile.dpi, metadata={"Software": None})
    plt.close(fig)
    return path
