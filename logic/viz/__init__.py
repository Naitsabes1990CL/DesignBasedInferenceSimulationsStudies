"""Presentation layer: chart style and plotting functions.

Nothing here computes a result. `logic.dgp`, `logic.designs`,
`logic.estimators`, `logic.experiments` and `logic.analysis` produce the
numbers; this package only decides how they look on a page.

- `style`: palette (the reference instance's light column), rcParams,
  fixed design hues.
- `dgp_plots`: network, flights per route, noise ACF, series, carryover.
- `design_plots`: assignment grids and window probabilities.
- `benchmark_plots`: power curves, bias vs crossing share, Type I error,
  required horizon, MDE.
"""

from .benchmark_plots import (
    plot_bias_vs_crossing,
    plot_mde_by_horizon,
    plot_power_curves,
    plot_required_horizon,
    plot_type_one_error,
)
from .design_plots import (
    assignment_legend,
    plot_assignment,
    plot_window_probability,
)
from .dgp_plots import (
    plot_autocorrelation,
    plot_carryover,
    plot_flights_per_route,
    plot_network,
    plot_series,
)
from .style import (
    CATEGORICAL,
    DESIGN_SLOTS,
    GRID,
    MUTED,
    NEUTRAL,
    PRIMARY_INK,
    SECONDARY_INK,
    SEQUENTIAL,
    SURFACE,
    ZONE_STYLES,
    design_color,
    design_family,
    figure,
    label_end,
    series_color,
    use_workshop_style,
)

__all__ = [
    "CATEGORICAL",
    "DESIGN_SLOTS",
    "GRID",
    "MUTED",
    "NEUTRAL",
    "PRIMARY_INK",
    "SECONDARY_INK",
    "SEQUENTIAL",
    "SURFACE",
    "ZONE_STYLES",
    "assignment_legend",
    "design_color",
    "design_family",
    "figure",
    "label_end",
    "plot_assignment",
    "plot_autocorrelation",
    "plot_bias_vs_crossing",
    "plot_carryover",
    "plot_flights_per_route",
    "plot_mde_by_horizon",
    "plot_network",
    "plot_power_curves",
    "plot_required_horizon",
    "plot_series",
    "plot_type_one_error",
    "plot_window_probability",
    "series_color",
    "use_workshop_style",
]
