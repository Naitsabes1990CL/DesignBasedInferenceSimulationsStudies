"""Tables drawn as images, for outlets without tables (Medium).

`fig_table` wraps each cell to its column and grows each row with its
longest cell. The article's tables T1-T3 and the decision table (figure
7) all go through it.
"""

from __future__ import annotations

import textwrap

import numpy as np
import pandas as pd

from .profiles import Profile, finish, new_figure
from .style import BASELINE, PRIMARY_INK, SECONDARY_INK


def _wrap_cells(frame: pd.DataFrame, widths: tuple[float, ...],
                width_in: float, size: float) -> list[list[str]]:
    """Wrap every cell; ~0.62 em per glyph keeps text inside columns."""
    chars = [max(int(w * width_in * 72 / (0.62 * size)) - 2, 4)
             for w in widths]
    return [[textwrap.fill(str(text), n) for text, n in zip(row, chars)]
            for row in frame.itertuples(index=False)]


def fig_table(frame: pd.DataFrame, profile: Profile, title: str,
              subtitle: str = "", source: str = "",
              widths: tuple[float, ...] | None = None,
              strong: int = 0):
    """Draw a table of display strings as a figure.

    Args:
        frame: One row per table row; column names are the header.
        profile: Output profile.
        title: Takeaway title (post profile only).
        subtitle: What the table shows.
        source: Data note.
        widths: Column shares of the width; equal when ``None``.
        strong: Column drawn in primary ink (the row label).

    Returns:
        The figure.
    """
    n_cols = frame.shape[1]
    widths = widths or tuple([1.0 / n_cols] * n_cols)
    size = profile.font_size - 2
    header = _wrap_cells(pd.DataFrame([frame.columns]), widths,
                         profile.width, size)[0]
    cells = _wrap_cells(frame, widths, profile.width, size)
    # Reason: a wrapped line takes ~1.25 row units at this spacing.
    head_h = 1.25 * max(h.count("\n") + 1 for h in header) + 0.6
    heights = [1.25 * max(c.count("\n") + 1 for c in row) + 0.6
               for row in cells]
    total = head_h + sum(heights)
    fig, ax = new_figure(profile, height=1.0 + total * size / 72 * 1.3)
    ax.axis("off")
    ax.set(xlim=(0, 1), ylim=(total, 0))
    xs = np.concatenate([[0], np.cumsum(widths)[:-1]])
    for x, text in zip(xs, header):
        ax.text(x, 0, text, fontweight="bold", va="top", fontsize=size,
                color=PRIMARY_INK, linespacing=1.2)
    y = head_h
    for row, height in zip(cells, heights):
        ax.axhline(y - 0.4, color=BASELINE, lw=0.8)
        for col, (x, text) in enumerate(zip(xs, row)):
            ax.text(x, y, text, va="top", fontsize=size,
                    color=PRIMARY_INK if col == strong else SECONDARY_INK,
                    linespacing=1.25)
        y += height
    finish(fig, profile, title, subtitle, source)
    return fig
