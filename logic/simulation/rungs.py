"""Working models: which GLM a competent analyst fits in which world.

Reference: `references/Implementation_Guide.md` §3.5, §3.6.2, §3.6.6,
§5.3.1.

A rung is a *choice of* ``mu_hat``, nothing more. Part I uses the GLM
rungs only; the random-forest rungs are Part II.

**The axis Part I varies is canonicity, not family.** Em and Ea are the
same family with the same dispersion and the same geometry, and they
differ only in link -- so a map keyed on `Family` cannot express what
is being studied. `CORRECT_RUNG` is therefore keyed on the world.

.. note::

   §3.6.6 and §5.3.1 disagree about Ea. §5.3.1 lists Ea's correct rung
   as ``L0`` and describes it as "canonical inverse"; §3.6.6, which is
   the section that introduces decision D3, gives the same model its
   own name, ``L4I``. They are the same working model -- a Gamma fitted
   through the canonical inverse link -- and this module follows
   §3.6.6, because a named rung can be registered, admissibility-
   checked and reported, while "L0, but with a different link in one
   world" cannot.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum

from .enums import Family, Link
from .glm import default_link


class Rung(str, Enum):
    """A working model for the outcome regression.

    Attributes:
        L0: The world's own family and link. Correct by construction
            wherever it is admissible.
        L3: Intercept-only. Its fitted means are the arm means, so it
            reproduces the difference in means exactly -- which is what
            makes fixed points F1 and F2 checkable.
        L4: Gamma with a log link. Correct in the mean for G and Em,
            non-canonical, so prediction unbiasedness fails.
        L4C: L4, calibrated. Prediction unbiasedness restored by hand.
        L4I: Gamma with the canonical inverse link. Correct *and*
            canonical in Ea, so prediction unbiasedness comes free.
    """

    L0 = "L0"
    L3 = "L3"
    L4 = "L4"
    L4C = "L4c"
    L4I = "L4i"


@dataclass(frozen=True)
class WorkingModel:
    """What a rung fits.

    Attributes:
        covariates: Columns of the design matrix beyond the intercept.
        calibrate: Whether fitted means are rescaled per arm to restore
            prediction unbiasedness.
        force_family: Family to fit regardless of the world's own.
        force_link: Link to fit regardless of the family's default.
        note: Why this rung exists.
    """

    covariates: tuple[str, ...]
    calibrate: bool = False
    force_family: Family | None = None
    force_link: Link | None = None
    note: str = ""


RUNG_SPEC: dict[Rung, WorkingModel] = {
    Rung.L0: WorkingModel(
        ("X_c",),
        note="the world's own family and link; correct by "
             "construction. In N it reduces to Lin exactly (F3), "
             "which is the harness self-test.",
    ),
    Rung.L3: WorkingModel(
        (),
        note="intercept-only, so mu_hat_w is the arm mean and the "
             "estimator is the difference in means. Not a modelling "
             "choice -- it exists so F1 and F2 can be asserted.",
    ),
    Rung.L4: WorkingModel(
        ("X_c",),
        force_family=Family.GAMMA,
        force_link=Link.LOG,
        note="Gamma-log: correct in the mean for G and Em, but "
             "non-canonical, so the score zeroes sum((y-mu)/mu) "
             "rather than sum(y-mu) and prediction unbiasedness "
             "fails. Wrong in the mean for Ea.",
    ),
    Rung.L4C: WorkingModel(
        ("X_c",),
        calibrate=True,
        force_family=Family.GAMMA,
        force_link=Link.LOG,
        note="L4 with per-arm calibration. Buys back prediction "
             "unbiasedness, and with it design consistency, without "
             "knowing the truth. The L4/L4C pair is the finding; "
             "neither point is one on its own.",
    ),
    Rung.L4I: WorkingModel(
        ("X_c",),
        force_family=Family.GAMMA,
        force_link=Link.INVERSE,
        note="canonical link for the Gamma, so sum(y-mu)=0 holds "
             "identically with an intercept. Correct AND canonical in "
             "Ea's affine-rate DGP (D3, §3.6.5).",
    ),
}

RUNG_ADMISSIBLE: dict[Rung, frozenset[Family]] = {
    Rung.L0: frozenset({Family.GAUSSIAN, Family.POISSON, Family.GAMMA,
                        Family.EXPONENTIAL}),
    Rung.L3: frozenset({Family.GAUSSIAN, Family.POISSON, Family.GAMMA,
                        Family.EXPONENTIAL}),
    Rung.L4: frozenset({Family.GAMMA, Family.EXPONENTIAL}),
    Rung.L4C: frozenset({Family.GAMMA, Family.EXPONENTIAL}),
    Rung.L4I: frozenset({Family.GAMMA, Family.EXPONENTIAL}),
}
"""Which world families each rung may be fitted in (C15, §5.3.1).

``EXPONENTIAL`` is present throughout. Its absence was a hard blocker:
with no admissible rung in Em or Ea, the GOB rows *silently did not
appear* in two of the five worlds -- not an error, just missing output,
which is exactly what decision D3 was taken to prevent.
"""

PART1_RUNG: dict[str, tuple[Rung, ...]] = {
    "N": (Rung.L0,),
    "P": (Rung.L0,),
    "G": (Rung.L4, Rung.L4C),
    "Em": (Rung.L4, Rung.L4C),
    "Ea": (Rung.L4I, Rung.L4, Rung.L4C),
}
"""The working models a correctly-motivated analyst brings to each world.

G and Em carry two rungs because L4 alone is not a result: the claim is
that one line of calibration separates a variance-reduction device from
a bias, and a single point cannot show a separation. Ea carries three --
correct-and-canonical, wrong-and-uncorrected, wrong-but-calibrated --
which is the only three-way contrast in Part I.
"""

CORRECT_RUNG: dict[str, Rung] = {
    "N": Rung.L0,
    "P": Rung.L0,
    "G": Rung.L4,
    "Em": Rung.L4,
    "Ea": Rung.L4I,
}
"""The correctly specified working model, per world (§5.3.1).

Three of the five are canonical (N, P, Ea) and two are not (G, Em).
That split *is* the finding §3 sets up: prediction unbiasedness comes
free in the first three and has to be bought in the other two.
"""


def is_admissible(rung: Rung, family: Family) -> bool:
    """Whether a rung can be fitted in a world of this family.

    Args:
        rung: The working model.
        family: The world's outcome family.

    Returns:
        ``True`` if the pair is admissible.
    """
    return family in RUNG_ADMISSIBLE[rung]


def working_family(world: Family, rung: Rung) -> Family:
    """The family the *analyst* fits, which need not be the truth.

    An Exponential is Gamma(1), and the IRLS weight is flat either way,
    so the Exponential worlds are fitted as Gamma. That translation
    belongs here rather than in `glm.glm_fit`: it is a distributional
    fact, not a numerical one (§3.6.1).

    Args:
        world: The family that generated the data.
        rung: The working model.

    Returns:
        The family to pass to the fitter.
    """
    forced = RUNG_SPEC[rung].force_family
    if forced is not None:
        return forced
    if world is Family.ZIP:
        return Family.POISSON
    if world is Family.EXPONENTIAL:
        return Family.GAMMA
    return world


def working_link(world: Family, rung: Rung) -> Link:
    """The link the analyst fits.

    Args:
        world: The family that generated the data.
        rung: The working model.

    Returns:
        The rung's forced link, or the working family's default.
    """
    forced = RUNG_SPEC[rung].force_link
    if forced is not None:
        return forced
    return default_link(working_family(world, rung))
