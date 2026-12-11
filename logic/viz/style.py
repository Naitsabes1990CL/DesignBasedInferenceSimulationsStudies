"""Chart style: one palette, one set of rcParams, two helpers.

The palette is the light-mode column of the data-viz reference
instance, copied exactly (slots 1-5, the blue sequential ramp, the
light surface and text inks). Two rules ride on it and must survive any
edit here:

- **Hues are assigned in fixed order, never cycled.** A sixth series
  folds into "other" or becomes a small multiple; it never gets a
  generated hue.
- **Only the first three slots are safe for scatter and small
  multiples**, where every pair of series can be compared at once.
  Line and bar charts, where the eye compares neighbours, may use all
  five.

Slots 3-5 (aqua, yellow, magenta) sit below 3:1 contrast on the light
surface, so any chart using them ships direct labels rather than
relying on the legend swatch alone.
"""

from __future__ import annotations

import matplotlib as mpl
import matplotlib.pyplot as plt

CATEGORICAL: tuple[str, ...] = (
    "#257de0",   # 1 blue
    "#f47230",   # 2 orange
    "#00b894",   # 3 aqua
    "#f2a600",   # 4 yellow
    "#ee7fac",   # 5 magenta
)
"""Categorical slots, in validated order. Never reorder, never cycle."""

SEQUENTIAL: tuple[str, ...] = (
    "#cce3fd", "#9dc8f7", "#6aabf1", "#338ced", "#2370cd", "#1757ac",
)
"""One-hue ramp, light to dark, for continuous magnitude."""

SURFACE = "#ffffff"
PRIMARY_INK = "#191919"
SECONDARY_INK = "#666666"
MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"
NEUTRAL = "#efefef"
"""The diverging midpoint gray; used for "nothing" (e.g. control)."""

DESIGN_SLOTS: dict[str, int] = {
    "CR": 0, "CL": 1, "SB-N": 2, "SB-P": 3, "SB-R": 4,
}
"""Fixed hue per design family, in catalogue order.

Color follows the design, never its rank: a chart showing only two
designs keeps their usual hues. Zone variants (``CL(g2)``) share their
family's hue and are told apart by line style or facet.
"""

ZONE_STYLES: dict[int, str] = {1: ":", 2: "-", 5: "--"}
"""Line style per zone size ``g``: dotted unaware, solid / dashed aware."""


def use_workshop_style() -> None:
    """Apply the workshop chart style to matplotlib globally.

    Recessive chrome, thin marks, no top or right spine, a hairline
    y-grid only. Call once per notebook.
    """
    mpl.rcParams.update({
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "savefig.facecolor": SURFACE,
        "axes.edgecolor": BASELINE,
        "axes.labelcolor": SECONDARY_INK,
        "axes.titlecolor": PRIMARY_INK,
        "axes.titlesize": 11,
        "axes.titleweight": "bold",
        "axes.titlelocation": "left",
        "axes.titlepad": 10,
        "axes.labelsize": 9,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "axes.axisbelow": True,
        "grid.color": GRID,
        "grid.linewidth": 0.8,
        "xtick.color": MUTED,
        "ytick.color": MUTED,
        "xtick.labelsize": 8,
        "ytick.labelsize": 8,
        "legend.frameon": False,
        "legend.fontsize": 8,
        "lines.linewidth": 2.0,
        "lines.markersize": 5.0,
        "figure.dpi": 110,
        "font.size": 9,
    })


def figure(
    n_cols: int = 1, n_rows: int = 1, width: float = 9.0,
    height: float = 3.4, **kw,
):
    """Create a figure with the workshop's default proportions.

    Args:
        n_cols: Number of columns of axes.
        n_rows: Number of rows of axes.
        width: Figure width in inches.
        height: Height of a single row, in inches.
        **kw: Passed through to ``plt.subplots``.

    Returns:
        The ``(fig, axes)`` pair from ``plt.subplots``.
    """
    return plt.subplots(
        n_rows, n_cols, figsize=(width, height * n_rows), **kw
    )


def series_color(slot: int) -> str:
    """Return a categorical hue by slot.

    Args:
        slot: Zero-based series index.

    Returns:
        The hex for that slot.

    Raises:
        IndexError: Past the fifth slot -- a sixth series must fold
            into "other" or become a small multiple, never a new hue.
    """
    if not 0 <= slot < len(CATEGORICAL):
        raise IndexError(
            f"slot {slot} is past the palette; fold into 'other' or "
            "use small multiples rather than inventing a hue"
        )
    return CATEGORICAL[slot]


def design_family(name: str) -> str:
    """``"CL(g2)"`` -> ``"CL"``; family codes pass through."""
    return name.split("(")[0]


def design_color(name: str) -> str:
    """The fixed hue of a design (or design variant) name."""
    return series_color(DESIGN_SLOTS[design_family(name)])


DESIGN_NAMES: dict[str, str] = {
    "CR": "Complete randomization",
    "CL": "Cluster randomization",
    "SB-N": "Whole-network switchback",
    "SB-P": "Pod switchback",
    "SB-R": "Regional switchback",
}
"""Spelled-out name per design family, for readers without the codes."""


def design_label(name: str, full: bool = False, wrap: bool = False,
                 default_g: int = 2) -> str:
    """How a figure names a design (or design variant).

    Args:
        name: Design name, e.g. ``"SB-P(g2)"``.
        full: Spell the family out; otherwise return ``name``.
        wrap: Break a spelled-out name over two lines.
        default_g: Cluster size left implicit in spelled-out names.

    Returns:
        ``"SB-P(g2)"`` -> ``"Pod switchback"`` and ``"SB-P(g5)"`` ->
        ``"Pod switchback (g = 5)"`` when ``full``.
    """
    if not full:
        return name
    label = DESIGN_NAMES[design_family(name)]
    if "(g" in name and not name.endswith(f"(g{default_g})"):
        label += f" (g = {name.split('(g')[1].rstrip(')')})"
    return label.replace(" ", "\n", 1) if wrap else label


def label_end(
    ax, x, y, text: str, color: str, dx: float = 0.0,
    side: str = "right",
) -> None:
    """Direct-label a line at one of its ends.

    Args:
        ax: The axes to draw on.
        x: X position of the point being labelled.
        y: Y position of the point being labelled.
        text: The label.
        color: The series hue; used for the marker, not the text.
        dx: Extra horizontal offset in data units.
        side: ``"right"`` to place the text after the point,
            ``"left"`` to place it before. Label whichever end spreads
            the series out -- a label pile-up is a worse failure than a
            legend.

    Raises:
        ValueError: If ``side`` is neither ``"left"`` nor ``"right"``.
    """
    if side not in ("left", "right"):
        raise ValueError(f"side must be 'left' or 'right'; got {side!r}")
    offset = 8 if side == "right" else -8
    ax.plot([x], [y], marker="o", color=color, markersize=5,
            markeredgecolor=SURFACE, markeredgewidth=1.5, zorder=5)
    ax.annotate(
        text, (x + dx, y), color=SECONDARY_INK, fontsize=8,
        xytext=(offset, 0), textcoords="offset points",
        va="center", ha="left" if side == "right" else "right",
        annotation_clip=False,
    )
