"""Presentation layer: chart style and small plotting helpers.

Nothing here computes a result. Modules under `logic.simulation` produce
the numbers; this package only decides how they look on a page.
"""

from .style import (
    CATEGORICAL,
    GRID,
    MUTED,
    PRIMARY_INK,
    SECONDARY_INK,
    SEQUENTIAL,
    SURFACE,
    figure,
    label_end,
    series_color,
    use_workshop_style,
)

__all__ = [
    "CATEGORICAL",
    "GRID",
    "MUTED",
    "PRIMARY_INK",
    "SECONDARY_INK",
    "SEQUENTIAL",
    "SURFACE",
    "figure",
    "label_end",
    "series_color",
    "use_workshop_style",
]
