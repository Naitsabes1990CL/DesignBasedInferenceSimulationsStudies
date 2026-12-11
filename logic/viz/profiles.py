"""Two output profiles for the publication figures: post and paper.

The same figure function draws both. Only size, type and framing
change:

- **post** (a Medium article): sans-serif type sized for a phone, the
  takeaway as a title inside the image, a subtitle and a source line.
  Exported as PNG at 2x for a 700 px column.
- **paper**: Computer Modern (matplotlib's ``cmr10``, the LaTeX face)
  at 9 pt, no title in the image, because the caption lives in the
  manuscript. Exported as vector PDF.

``cmr10`` has no Greek or arrow glyphs, so figure text writes symbols
as mathtext (``r"$\\tau$"``); mathtext uses the matching ``cm`` set.
"""

from __future__ import annotations

import textwrap
from dataclasses import dataclass

import matplotlib as mpl
import matplotlib.pyplot as plt

from .style import MUTED, SECONDARY_INK, use_workshop_style


@dataclass(frozen=True)
class Profile:
    """Sizes and framing of one output.

    Attributes:
        name: ``"post"`` or ``"paper"``.
        width: Full figure width in inches.
        column: Single-column width in inches (paper only).
        font_size: Base font size in points.
        framed: Whether the figure carries its own title and notes.
        dpi: Raster resolution on export.
        full_names: Spell design names out instead of their codes.
    """

    name: str
    width: float
    column: float
    font_size: float
    framed: bool
    dpi: int
    full_names: bool = False


PROFILES: dict[str, Profile] = {
    "post": Profile("post", 7.0, 7.0, 12.0, True, 200, True),
    "paper": Profile("paper", 6.5, 3.3, 9.0, False, 300),
}
"""Post: 7 in at 200 dpi is 1,400 px, a 2x image for Medium."""


def use_profile(name: str) -> Profile:
    """Apply a profile's type and sizes on top of the workshop style.

    Args:
        name: ``"post"`` or ``"paper"``.

    Returns:
        The profile.
    """
    profile = PROFILES[name]
    use_workshop_style()
    size = profile.font_size
    mpl.rcParams.update({
        "font.size": size,
        "axes.titlesize": size + 1,
        "axes.labelsize": size,
        "xtick.labelsize": size - 1,
        "ytick.labelsize": size - 1,
        "legend.fontsize": size - 1,
        "axes.formatter.use_mathtext": True,
        "mathtext.fontset": "cm" if name == "paper" else "dejavusans",
        "font.family": "serif" if name == "paper" else "sans-serif",
        "font.serif": ["cmr10", "DejaVu Serif"],
        "axes.unicode_minus": name != "paper",
        "axes.titleweight": "bold" if name == "post" else "normal",
        "pdf.fonttype": 42,
        "lines.linewidth": 2.0 if name == "post" else 1.4,
    })
    return profile


def new_figure(profile: Profile, n_cols: int = 1, n_rows: int = 1,
               height: float = 4.0, width: str = "full", **kw):
    """A figure sized for the profile.

    Args:
        profile: The output profile.
        n_cols: Columns of axes.
        n_rows: Rows of axes.
        height: Total height in inches.
        width: ``"full"`` or ``"column"`` (paper single column).
        **kw: Passed to ``plt.subplots``.

    Returns:
        ``(fig, axes)``.
    """
    inches = profile.column if width == "column" else profile.width
    return plt.subplots(n_rows, n_cols, figsize=(inches, height), **kw)


def _wrap(text: str, fig, size: float) -> str:
    """Wrap text to the figure width at a given font size.

    Reason: an average sans or serif glyph is about 0.55 em wide, so a
    line holds roughly ``width / (0.55 * size)`` characters.
    """
    if not text:
        return text
    chars = int(fig.get_figwidth() * 72 / (0.55 * size)) - 2
    # Reason: a line break inside $...$ would break the mathtext.
    parts = text.split("$")
    parts[1::2] = [p.replace(" ", "\x00") for p in parts[1::2]]
    wrapped = textwrap.fill("$".join(parts), chars)
    return wrapped.replace("\x00", " ")


def finish(fig, profile: Profile, title: str, subtitle: str = "",
           source: str = "") -> None:
    """Lay out the figure; in the post profile, add title and notes.

    Args:
        fig: The figure.
        profile: The output profile.
        title: The takeaway, as a sentence.
        subtitle: What is plotted.
        source: Data and method note.
    """
    if not profile.framed:
        fig.tight_layout(pad=0.4)
        return
    height = fig.get_figheight()
    subtitle = _wrap(subtitle, fig, profile.font_size - 1)
    source = _wrap(source, fig, profile.font_size - 3)
    sub_lines = subtitle.count("\n") + 1 if subtitle else 0
    src_lines = source.count("\n") + 1 if source else 0
    line = profile.font_size * 1.35 / 72
    top = 1 - (0.5 + sub_lines * line) / height
    bottom = (0.12 + src_lines * line * 0.8) / height
    fig.suptitle(title, x=0.015, y=1 - 0.12 / height, ha="left",
                 va="top", fontsize=profile.font_size + 3,
                 fontweight="bold")
    if subtitle:
        fig.text(0.015, 1 - 0.5 / height, subtitle, ha="left", va="top",
                 fontsize=profile.font_size - 1, color=SECONDARY_INK)
    if source:
        fig.text(0.015, 0.1 / height, source, ha="left", va="bottom",
                 fontsize=profile.font_size - 3, color=MUTED)
    fig.tight_layout(rect=(0, bottom, 1, top), pad=0.4)


def panel_label(ax, letter: str, profile: Profile) -> None:
    """Mark a panel ``(a)``, ``(b)``... in the paper profile only."""
    if profile.framed:
        return
    ax.text(-0.02, 1.02, f"({letter})", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=profile.font_size + 1)
