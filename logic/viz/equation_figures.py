"""Equations drawn as images, for outlets without LaTeX (Medium).

`model_lines` writes the outcome model of `references/Study_Spec.md`
§2 as mathtext, with every parameter read from the specs, and
`fig_equations` lays such lines out as a figure: the model on top, then
one row per symbol with its meaning on the left.
"""

from __future__ import annotations

from ..dgp.effects import FALLBACK_DECAY
from ..dgp.specs import EffectSpec, NoiseSpec
from ..dgp.worlds import SIGMA_ETA_H
from .profiles import Profile, finish, new_figure
from .style import BASELINE, PRIMARY_INK, SECONDARY_INK


def _normal(sd: float) -> str:
    """Mathtext for a centred normal with standard deviation ``sd``."""
    return rf"\mathcal{{N}}(0,\ {sd:g}^2)"


def model_lines() -> tuple[list[str], list[tuple[str, str]]]:
    """The outcome model and its symbols, with the study's values.

    Returns:
        ``(equation, rows)``: the model as mathtext lines, and
        ``(meaning, mathtext)`` pairs, one per symbol.
    """
    noise, effects = NoiseSpec(), EffectSpec()
    route, nbr, decay = effects.phi_route, effects.phi_nbr, FALLBACK_DECAY
    equation = [
        r"$Y_{it} = a_{r(i)} + b_i + \lambda_t + \varepsilon_{it}$",
        rf"$\qquad +\ \sum_{{k=0}}^{{m}} \omega_k \left[ (\theta + \eta_i)"
        rf"\, w_{{i,t-k}} + {route:g}\,\theta\, s_{{i,t-k}}"
        rf" + {nbr:g}\,\theta\, c_{{i,t-k}} \right]$",
    ]
    rows = [
        ("route level", rf"$a_r \sim {_normal(noise.sigma_route)}$"),
        ("flight level", rf"$b_i \sim {_normal(noise.sigma_flight)}$"),
        ("daily network shock",
         rf"$\lambda_t \sim {_normal(noise.sigma_period)}$"),
        ("flight-day noise",
         rf"$\varepsilon_{{it}} \sim {_normal(noise.sigma_eps)}$"),
        ("treatment", r"$w_{it} = 1$ if flight $i$ is treated on day $t$, "
         "else 0"),
        ("same-route share", r"$s_{it}$: share of the other flights on "
         "the route that are treated"),
        ("neighbour share", r"$c_{it}$: average treated share of the "
         "adjacent routes"),
        ("carryover weights", rf"$\omega_k \propto {decay:g}^k,\ "
         r"k = 0, \ldots, m,\ \sum_k \omega_k = 1$"),
        ("flight effects", r"world C: $\eta_i = 0$;  world H: "
         rf"$\eta_i \sim {_normal(SIGMA_ETA_H)}$, mean 0"),
        ("global effect", rf"$\tau = (1 + {route:g} + {nbr:g})\,\theta"
         rf" = {1 + route + nbr:g}\,\theta$"),
    ]
    return equation, rows


def fig_equations(equation: list[str], rows: list[tuple[str, str]],
                  profile: Profile, title: str, subtitle: str = "",
                  source: str = "", split: float = 0.38):
    """Display equations above a two-column list of symbols.

    Args:
        equation: Mathtext lines, drawn large on top.
        rows: ``(meaning, mathtext)`` pairs listed below a rule.
        profile: Output profile.
        title: Takeaway title (post profile only).
        subtitle: Line under the title.
        source: Note under the figure.
        split: Where the second column starts, as a figure fraction.
    """
    size = profile.font_size
    lines = len(equation) * 1.9 + len(rows) * 1.45 + 1.0
    # Reason: the same height rule as `fig_table`, so the title, the
    # subtitle and the body share the space as they do in the tables.
    fig, ax = new_figure(profile, height=1.4 + lines * size / 72 * 1.4)
    ax.axis("off")
    ax.set(xlim=(0, 1), ylim=(lines, 0))
    y = 0.8
    for line in equation:
        ax.text(0.02, y, line, fontsize=size + 2, color=PRIMARY_INK,
                va="center")
        y += 1.9
    # Reason: a sum's lower limit hangs below its line; leave it room.
    y += 0.6
    ax.axhline(y - 0.75, xmin=0.02, xmax=0.98, color=BASELINE, lw=0.8)
    for meaning, math in rows:
        y += 1.45
        ax.text(0.02, y - 0.9, meaning, fontsize=size - 1,
                color=SECONDARY_INK, va="center")
        ax.text(split, y - 0.9, math, fontsize=size - 1,
                color=PRIMARY_INK, va="center")
    finish(fig, profile, title, subtitle, source)
    return fig
