"""Family, link, and action-group enumerations for the simulation.

Reference: `references/Implementation_Guide.md` §1.6, §2.2.

`ActionGroup` is the primitive. It names *how treatment acts* on the base
scale, and therefore which contrast is stable in a given world. `Link`
names only the transform. Post-decision D3 the base map is the identity
in all three groups, so every world is an ordinary GLM
``mu_w = m(eta + w * theta)`` and `Link` is derivable from `ActionGroup`
by a total one-to-one map.
"""

from __future__ import annotations

from enum import Enum

import numpy as np


class Family(Enum):
    """Outcome marginal. Every family is mean-matched to ``mu``."""

    GAUSSIAN = "gaussian"
    POISSON = "poisson"
    GAMMA = "gamma"
    EXPONENTIAL = "exponential"
    ZIP = "zip"                     # Part II only


class Link(Enum):
    """The transform ``g`` with ``mu = g^{-1}(eta)``.

    Kept as a separate enum because the GLM fitters of §3 dispatch on it.
    It is never the source of truth for a world: `ActionGroup` is.
    """

    IDENTITY = "identity"
    LOG = "log"
    INVERSE = "inverse"


class ActionGroup(Enum):
    """How treatment acts on the base scale (§1.6).

    Three groups, and only three. Each fixes the mean map ``m`` and,
    with it, the contrast that carries a population-free meaning:

    - TRANSLATION: ``m(b) = b``; ``mu1 = mu0 + theta``; the stable
      contrast is the mean difference, and ``tau_i = theta`` for every
      unit.
    - SCALING: ``m(b) = exp(b)``; ``mu1 = mu0 * exp(theta)``; the log
      contrast is stable while ``tau_i = mu_i0 * (e^theta - 1)`` drifts
      with the composition of the population.
    - RATE_SHIFT: ``m(b) = 1/b``; ``mu1 = mu0 / (1 + Delta * mu0)``;
      *neither* the mean nor the log contrast is stable -- only the
      shift ``Delta`` on the rate scale is (Battey & Edgar §4.3 ex. 4).
    """

    TRANSLATION = "translation"
    SCALING = "scaling"
    RATE_SHIFT = "rate_shift"

    @property
    def link(self) -> Link:
        """The transform this action group implies (D3, §1.6)."""
        return _LINK_OF[self]

    @property
    def stable_contrast(self) -> str:
        """Scale on which the treatment contrast is population-free.

        One of ``"mean"``, ``"log"``, ``"rate"``.
        """
        return _SCALE_OF[self]

    @property
    def theta_scale(self) -> str:
        """Unit ``theta`` is measured in; gates plotting.

        Coincides with `stable_contrast`: treatment adds ``theta`` on
        exactly the scale where the contrast is stable. Kept separate
        because plotting code asks a different question of it -- ``theta
        = 0.03`` in world Ea is a rate shift and must never share an
        axis with the log-scale ``0.20`` of P, G and Em (§1.9).
        """
        return _SCALE_OF[self]

    def act(self, beta: np.ndarray, theta: np.ndarray) -> np.ndarray:
        """Apply treatment: always addition, always on the base scale.

        Args:
            beta: Base-scale values for the control arm.
            theta: Per-unit effect on the base scale.

        Returns:
            Base-scale values for the treated arm.
        """
        return np.asarray(beta) + np.asarray(theta)

    def to_mean(self, beta: np.ndarray) -> np.ndarray:
        """Map base scale to mean: ``m(beta)``.

        Args:
            beta: Base-scale values. Under RATE_SHIFT these are rates
                and must be strictly positive.

        Returns:
            Mean values, same shape as ``beta``.

        Raises:
            ValueError: If RATE_SHIFT meets a non-positive rate. This is
                the D3 positivity constraint (§3.6.4): the affine rate
                cannot *promise* positivity, so it is checked.
        """
        beta = np.asarray(beta, dtype=float)
        if self is ActionGroup.TRANSLATION:
            return beta
        if self is ActionGroup.SCALING:
            return np.exp(beta)
        if np.any(beta <= 0.0):
            raise ValueError(
                "RATE_SHIFT requires a strictly positive rate; got "
                f"min(beta) = {float(beta.min()):.6g}. Lower |b2| "
                "(D3 positivity constraint, §3.6.4)."
            )
        return 1.0 / beta


_LINK_OF: dict[ActionGroup, Link] = {
    ActionGroup.TRANSLATION: Link.IDENTITY,
    ActionGroup.SCALING: Link.LOG,
    ActionGroup.RATE_SHIFT: Link.INVERSE,
}

_SCALE_OF: dict[ActionGroup, str] = {
    ActionGroup.TRANSLATION: "mean",
    ActionGroup.SCALING: "log",
    ActionGroup.RATE_SHIFT: "rate",
}
