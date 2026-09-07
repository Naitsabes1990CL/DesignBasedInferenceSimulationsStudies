"""GOB: arm-wise outcome regression, then impute both arms for all.

Reference: `references/Implementation_Guide.md` §3.1, §3.5, §3.6.6.

Fit ``mu_hat_w`` separately in each arm, then predict *both* arms for
*every* row and average the difference. The difference in means and Lin
are the same procedure with a constant and a line in place of the GLM,
which is why `EstimatorFit` needs no variant for this.

What GOB costs is the sandwich family: there is no hat matrix for a GLM
imputation, so ``design``, ``resid`` and ``leverage`` are ``None`` and
every sandwich-based standard error is unavailable. The influence
function is all that survives, which is why ``psi_se`` is the spine of
Part I (§3.8).
"""

from __future__ import annotations

import numpy as np
import pandas as pd

from .enums import Family
from .estimators import EstimatorFit, _finish
from .glm import glm_fit, predict
from .rungs import (
    RUNG_SPEC,
    Rung,
    is_admissible,
    working_family,
    working_link,
)


def gob(
    frame: pd.DataFrame, rung: Rung, world_family: Family
) -> EstimatorFit:
    """Fit an arm-wise working model and impute both arms.

    Args:
        frame: A trial frame with ``W``, ``Y_obs`` and the rung's
            covariates.
        rung: The working model.
        world_family: The family that generated the data. Used only to
            resolve what the analyst fits -- the truth is never
            otherwise consulted.

    Returns:
        The fit, with no OLS payload.

    Raises:
        ValueError: If the rung is inadmissible for this world, or an
            arm is empty.
    """
    if not is_admissible(rung, world_family):
        raise ValueError(
            f"rung {rung.value} is not admissible for a "
            f"{world_family.value} world"
        )
    spec = RUNG_SPEC[rung]
    family = working_family(world_family, rung)
    link = working_link(world_family, rung)

    y = frame["Y_obs"].to_numpy(dtype=float)
    w = frame["W"].to_numpy(dtype=float)
    design = _design_matrix(frame, spec.covariates)
    _require_both_arms(w)

    mu0 = _arm_prediction(design, y, w, 0, family, link)
    mu1 = _arm_prediction(design, y, w, 1, family, link)
    if spec.calibrate:
        mu0 = _calibrate(y, mu0, w, 0)
        mu1 = _calibrate(y, mu1, w, 1)

    return _finish(
        f"gob[{rung.value}]", y, w, mu0, mu1,
        meta={"rung": rung.value, "family": family.value,
              "link": link.value, "calibrated": spec.calibrate},
    )


def _design_matrix(
    frame: pd.DataFrame, covariates: tuple[str, ...]
) -> np.ndarray:
    """Intercept plus the rung's covariates.

    Args:
        frame: The trial frame.
        covariates: Column names beyond the intercept.

    Returns:
        The design matrix.

    Raises:
        KeyError: If a covariate is missing from the frame.
    """
    columns = [np.ones(len(frame))]
    for name in covariates:
        if name not in frame:
            raise KeyError(f"rung needs column {name!r}")
        columns.append(frame[name].to_numpy(dtype=float))
    return np.column_stack(columns)


def _arm_prediction(
    design: np.ndarray,
    y: np.ndarray,
    w: np.ndarray,
    arm: int,
    family: Family,
    link,
) -> np.ndarray:
    """Fit on one arm's rows, predict for every row.

    The prediction is full length by design. Filling only the arm's
    own rows and averaging over ``n_w`` is a different estimator with a
    worse variance (§3.1).

    Args:
        design: Design matrix for all rows.
        y: Observed outcomes.
        w: Treatment vector.
        arm: Which arm to fit on.
        family: Working family.
        link: Working link.

    Returns:
        ``mu_hat_arm(X_i)`` for all ``i``.
    """
    rows = w == arm
    beta = glm_fit(design[rows], y[rows], family, link=link)
    return predict(design, beta, family, link=link)


def _calibrate(
    y: np.ndarray, mu: np.ndarray, w: np.ndarray, arm: int
) -> np.ndarray:
    """Rescale an arm's predictions to restore prediction unbiasedness.

    Multiplicative, so the scaled means stay positive -- which matters
    in the heavy-tailed worlds, where an additive shift can push a
    fitted mean below zero. Under a log link this is exactly a shift of
    ``log(c)`` in the intercept, which is why the guide calls
    calibration one line.

    The constant is computed on the arm's own rows, because that is
    where prediction unbiasedness is defined, and then applied to
    **every** row, because the imputation is full length.

    Args:
        y: Observed outcomes.
        mu: The arm's predictions for all rows.
        w: Treatment vector.
        arm: Which arm.

    Returns:
        The calibrated predictions.
    """
    rows = w == arm
    fitted_mean = float(np.mean(mu[rows]))
    if abs(fitted_mean) < 1e-12:
        return mu
    return mu * (float(np.mean(y[rows])) / fitted_mean)


def _require_both_arms(w: np.ndarray) -> None:
    """An arm-wise fit needs two arms.

    Args:
        w: Treatment vector.

    Raises:
        ValueError: If either arm is empty.
    """
    if not (w == 1).any() or not (w == 0).any():
        raise ValueError("gob needs both arms non-empty")
