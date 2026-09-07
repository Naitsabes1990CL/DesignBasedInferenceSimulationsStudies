"""The three estimators, as one object with three mean models.

Reference: `references/Implementation_Guide.md` §3.1-3.4, §3.7.

All three estimators compute the same thing::

    tau_hat = mean_i [ mu_hat_1(X_i) - mu_hat_0(X_i) ]

and differ only in ``mu_hat_w``: a constant for the difference in
means, an arm-wise line for Lin, an arm-wise GLM for GOB. That is not
a presentational trick. It is why one `EstimatorFit` serves all three,
why one influence function linearizes all three, and why the fixed
points of §3.10 are identities rather than approximations.

**Imputation is over all ``i``, not over the arm.** ``mu0_hat`` and
``mu1_hat`` hold predictions for *every* row, including rows in the
other arm. Filling only the observed arm and averaging over ``n_w``
gives a different estimator with a worse variance -- a common and
quiet error.

``theta_hat`` is deliberately absent. Part I's estimand is ``tau_fp``
and nothing else; the log contrast is NaN in world N, where the
intercept is zero, and has no population-free meaning in Ea (§1.6). A
field that must never be read is better not to exist.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import numpy as np
import pandas as pd

_EPS = 1e-12


@dataclass(frozen=True)
class EstimatorFit:
    """One estimator applied to one trial.

    Attributes:
        name: Estimator label.
        tau_hat: The point estimate.
        mu0_hat: ``mu_hat_0(X_i)`` for **all** ``i``.
        mu1_hat: ``mu_hat_1(X_i)`` for **all** ``i``.
        psi0: Influence contribution to the control-arm mean.
        psi1: Influence contribution to the treated-arm mean.
        w: The treatment vector this was fitted against.
        y: Observed outcomes.
        design: Design matrix, for OLS-representable estimators only.
        resid: Residuals, likewise.
        leverage: Hat-matrix diagonal, likewise.
        coef_index: Which coefficient is the effect, likewise.
        meta: Anything a rung wants to report.

    The four optional fields are the whole of §3.8. Every
    sandwich-family standard error reads them, and they are ``None``
    for GOB -- so every one of those methods is unavailable there. That
    is a substantive fact about the estimator, encoded in the type
    rather than documented beside it.
    """

    name: str
    tau_hat: float
    mu0_hat: np.ndarray
    mu1_hat: np.ndarray
    psi0: np.ndarray
    psi1: np.ndarray
    w: np.ndarray
    y: np.ndarray
    design: np.ndarray | None = None
    resid: np.ndarray | None = None
    leverage: np.ndarray | None = None
    coef_index: int | None = None
    meta: dict[str, Any] = field(default_factory=dict)

    @property
    def psi_tau(self) -> np.ndarray:
        """The influence function of ``tau_hat``."""
        return self.psi1 - self.psi0

    @property
    def is_ols(self) -> bool:
        """Whether the sandwich family of standard errors applies."""
        return self.design is not None and self.resid is not None

    @property
    def prediction_bias(self) -> tuple[float, float]:
        """Mean in-arm residual, per arm.

        Prediction unbiasedness is ``sum_{i in arm w} (y_i -
        mu_hat_w(X_i)) = 0``. It holds identically for a canonical link
        with an intercept, fails for a non-canonical one, and is what
        calibration restores.

        Returns:
            ``(control, treated)`` mean residuals.
        """
        return (_arm_residual_mean(self.y, self.mu0_hat, self.w, 0),
                _arm_residual_mean(self.y, self.mu1_hat, self.w, 1))

    @property
    def prediction_bias_gap(self) -> float:
        """Largest absolute per-arm prediction bias."""
        return float(max(abs(b) for b in self.prediction_bias))


def dim(frame: pd.DataFrame) -> EstimatorFit:
    """The difference in means.

    Fitted in closed form and never through a library, because the
    identity it certifies is exact: for ``Y ~ 1 + W`` the leverage of
    row ``i`` is ``h_i = 1 / n_{W_i}``, so the HC2 weight is
    ``n_w / (n_w - 1)`` -- the Bessel correction -- and the sandwich
    collapses to ``s1^2/n1 + s0^2/n0`` identically. That is the
    feasible Neyman variance (§3.3, fixed point F4).

    Args:
        frame: A trial frame with ``W`` and ``Y_obs``.

    Returns:
        The fit.

    Raises:
        ValueError: If either arm is empty.
    """
    y = frame["Y_obs"].to_numpy(dtype=float)
    w = frame["W"].to_numpy(dtype=float)
    treated = w == 1
    n_treated, n_control = int(treated.sum()), int((~treated).sum())
    if n_treated == 0 or n_control == 0:
        raise ValueError("dim needs both arms non-empty")

    mean_treated = float(y[treated].mean())
    mean_control = float(y[~treated].mean())
    mu0 = np.full(len(y), mean_control)
    mu1 = np.full(len(y), mean_treated)

    design = np.column_stack([np.ones(len(y)), w])
    resid = y - np.where(treated, mean_treated, mean_control)
    leverage = np.where(treated, 1.0 / n_treated, 1.0 / n_control)
    return _finish("dim", y, w, mu0, mu1, design=design, resid=resid,
                   leverage=leverage, coef_index=1)


def lin(frame: pd.DataFrame) -> EstimatorFit:
    """Lin's fully interacted regression.

    ``Y ~ 1 + W + X_c + W*X_c``, fitted pooled and then read as two
    arm-wise lines. The interaction is the point: Freedman's critique
    targets the *un*-interacted ``Y ~ 1 + W + X``, which can be worse
    than the difference in means. Dropping ``WX_c`` to simplify gives
    the estimator Freedman warned about, not the one Part I studies.

    Centring is load-bearing. Because ``X_c`` is centred over the
    pooled sample, the coefficient on ``W`` equals
    ``mean_i [mu_hat_1(X_i) - mu_hat_0(X_i)]`` exactly -- which is why
    Lin *is* GOB with arm-wise OLS (fixed point F3). Centre anywhere
    else and the identity breaks silently.

    Args:
        frame: A trial frame with ``W``, ``X_c``, ``WX_c``, ``Y_obs``.

    Returns:
        The fit.
    """
    y = frame["Y_obs"].to_numpy(dtype=float)
    w = frame["W"].to_numpy(dtype=float)
    x_c = frame["X_c"].to_numpy(dtype=float)
    design = np.column_stack([np.ones(len(y)), w, x_c, w * x_c])

    beta, resid, leverage = _ols(design, y)
    mu0 = beta[0] + beta[2] * x_c
    mu1 = beta[0] + beta[1] + (beta[2] + beta[3]) * x_c
    return _finish("lin", y, w, mu0, mu1, design=design, resid=resid,
                   leverage=leverage, coef_index=1,
                   meta={"beta": beta})


def influence(
    y: np.ndarray, w: np.ndarray, mu0: np.ndarray, mu1: np.ndarray
) -> tuple[np.ndarray, np.ndarray]:
    """The augmented influence contributions of §3.7.

    ``psi1_i = (W_i / p) (y_i - mu1_i) + mu1_i - mean(mu1)`` and its
    mirror for the control arm.

    Two structural properties, both worth knowing:

    - ``sum_i psi_tau_i`` is **not** zero in general and must not be.
      The imputation term sums to zero by construction, so the whole
      of the sum is the residual term -- which is exactly the
      randomness a standard error is meant to price.
    - This is a *linearization*, so ``mean(psi_tau)`` is only
      first-order equal to ``tau_hat - tau_fp``. Any test comparing
      them needs a tolerance scaled to the second-order term.

    ``p_hat`` is the realized pooled proportion. Under a mechanism whose
    design propensity is constant across rows that is the standard
    variance-reducing substitution. Under CLUSTER_PARTIAL the true
    propensity is route-specific and a single pooled scalar is nobody's
    -- see the T3.6 study, which settles empirically whether that
    matters.

    Args:
        y: Observed outcomes.
        w: Treatment vector.
        mu0: Control-arm predictions for all rows.
        mu1: Treated-arm predictions for all rows.

    Returns:
        ``(psi0, psi1)``.
    """
    p_hat = float(np.clip(np.mean(w), _EPS, 1.0 - _EPS))
    psi1 = (w / p_hat) * (y - mu1) + mu1 - float(np.mean(mu1))
    psi0 = ((1.0 - w) / (1.0 - p_hat)) * (y - mu0) + mu0 - float(
        np.mean(mu0)
    )
    return psi0, psi1


def _finish(
    name: str,
    y: np.ndarray,
    w: np.ndarray,
    mu0: np.ndarray,
    mu1: np.ndarray,
    **payload: Any,
) -> EstimatorFit:
    """Assemble a fit from its two mean surfaces."""
    psi0, psi1 = influence(y, w, mu0, mu1)
    return EstimatorFit(
        name=name,
        tau_hat=float(np.mean(mu1) - np.mean(mu0)),
        mu0_hat=mu0, mu1_hat=mu1, psi0=psi0, psi1=psi1, w=w, y=y,
        **payload,
    )


def _ols(
    design: np.ndarray, y: np.ndarray
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Least squares with leverages, via QR.

    Args:
        design: Design matrix.
        y: Response.

    Returns:
        ``(beta, resid, leverage)``. Leverage comes from the thin Q
        factor rather than an explicit ``(X'X)^-1``, which is both
        cheaper and better conditioned.
    """
    q, r = np.linalg.qr(design)
    beta = np.linalg.solve(r, q.T @ y)
    resid = y - design @ beta
    leverage = np.einsum("ij,ij->i", q, q)
    return beta, resid, leverage


def _arm_residual_mean(
    y: np.ndarray, mu: np.ndarray, w: np.ndarray, arm: int
) -> float:
    """Mean of ``y - mu`` over the rows actually in ``arm``."""
    rows = w == arm
    if not rows.any():
        return float("nan")
    return float(np.mean(y[rows] - mu[rows]))
