"""Iteratively reweighted least squares, with an explicit link.

Reference: `references/Implementation_Guide.md` §3.6.5.

The link is an **argument**, not something inferred from the family.
That was fine while every family had exactly one link and stopped being
fine the moment decision D3 gave world Ea a canonical (inverse-link)
Gamma alongside the log-link one.

The four combinations Part I fits, in IRLS terms:

==================  =========  =========  ======  ==================
link                ``mu``     ``dmu/de`` ``V``   ``omega``
==================  =========  =========  ======  ==================
identity            ``eta``    ``1``      ``1``   ``1``
log (Poisson)       ``e^eta``  ``mu``     ``mu``  ``mu``
log (Gamma)         ``e^eta``  ``mu``     ``mu^2``  ``1``
inverse (Gamma)     ``1/eta``  ``-mu^2``  ``mu^2``  ``mu^2``
==================  =========  =========  ======  ==================

Two rows of that table carry the whole of §3's finding. The inverse
link is **canonical** for the Gamma, so its score equation reduces to
``sum(y - mu) = 0`` whenever the design matrix has an intercept --
prediction unbiasedness, for free and without calibration. The
Gamma-log row's flat ``omega`` gives ``sum((y - mu) / mu) = 0``
instead, which is not the same condition and is why L4 needs
calibrating.

Note ``glm_fit`` never reads a dispersion parameter. For the Gamma the
weight is ``k`` under the log link and ``k * mu^2`` under the inverse,
and a constant factor cancels out of weighted least squares -- so the
fitted coefficients are identical for every ``k``. An Exponential is
Gamma(1), which is why supporting it needs no branch here at all.
"""

from __future__ import annotations

import numpy as np

from .enums import Family, Link

_EPS = 1e-12
_ETA_MIN = 1e-8
"""Floor on the inverse link's linear predictor; ``eta > 0`` is a real
constraint there, unlike the log link's unbounded ``eta``."""

_ETA_CLIP = 30.0
"""Bound on the log link's ``eta``, so ``exp`` cannot overflow."""

_MAX_HALVINGS = 30

_DEFAULT_LINK: dict[Family, Link] = {
    Family.GAUSSIAN: Link.IDENTITY,
    Family.POISSON: Link.LOG,
    Family.ZIP: Link.LOG,
    Family.GAMMA: Link.LOG,
    Family.EXPONENTIAL: Link.LOG,
}


def default_link(family: Family) -> Link:
    """The link a family is fitted with unless told otherwise.

    Args:
        family: The working family.

    Returns:
        Its conventional link.

    Raises:
        KeyError: If the family has no default.
    """
    return _DEFAULT_LINK[family]


def glm_fit(
    x: np.ndarray,
    y: np.ndarray,
    family: Family,
    link: Link | None = None,
    max_iter: int = 60,
    tol: float = 1e-11,
) -> np.ndarray:
    """Fit a GLM by IRLS.

    Args:
        x: Design matrix, first column an intercept.
        y: Response.
        family: Working family.
        link: Working link; ``None`` uses the family's default.
        max_iter: Maximum IRLS iterations.
        tol: Convergence tolerance on the coefficient step.

    Returns:
        The fitted coefficient vector.

    Raises:
        RuntimeError: If the inverse link cannot keep ``eta`` positive
            even after step-halving.
    """
    link = link or default_link(family)
    if family is Family.GAUSSIAN and link is Link.IDENTITY:
        beta, *_ = np.linalg.lstsq(x, y, rcond=None)
        return beta

    beta = _initial_beta(y, x.shape[1], link)
    for _ in range(max_iter):
        omega, z = _working_response(x, beta, y, family, link)
        root_w = np.sqrt(omega)
        beta_new, *_ = np.linalg.lstsq(
            x * root_w[:, None], z * root_w, rcond=None
        )
        if link is Link.INVERSE:
            beta_new = _keep_eta_positive(x, beta_new, beta)
        if np.max(np.abs(beta_new - beta)) < tol:
            return beta_new
        beta = beta_new
    return beta


def predict(
    x: np.ndarray,
    beta: np.ndarray,
    family: Family,
    link: Link | None = None,
) -> np.ndarray:
    """Fitted means from a coefficient vector.

    Args:
        x: Design matrix.
        beta: Coefficients.
        family: Working family, used only to resolve the link.
        link: Working link; ``None`` uses the family's default.

    Returns:
        ``mu`` at every row of ``x``.

    Raises:
        ValueError: If the link is not one of the three implemented.
    """
    link = link or default_link(family)
    eta = x @ beta
    if link is Link.IDENTITY:
        return eta
    if link is Link.LOG:
        return np.exp(np.clip(eta, -_ETA_CLIP, _ETA_CLIP))
    if link is Link.INVERSE:
        return 1.0 / np.maximum(eta, _ETA_MIN)
    raise ValueError(f"unsupported link {link}")


def _initial_beta(
    y: np.ndarray, n_params: int, link: Link
) -> np.ndarray:
    """Start IRLS at the intercept-only fit on the link scale."""
    y_bar = max(float(np.mean(y)), _EPS)
    beta = np.zeros(n_params)
    if link is Link.INVERSE:
        beta[0] = 1.0 / y_bar
    elif link is Link.LOG:
        beta[0] = np.log(y_bar)
    else:
        beta[0] = y_bar
    return beta


def _working_response(
    x: np.ndarray,
    beta: np.ndarray,
    y: np.ndarray,
    family: Family,
    link: Link,
) -> tuple[np.ndarray, np.ndarray]:
    """IRLS weights and working response for one iteration.

    Args:
        x: Design matrix.
        beta: Current coefficients.
        y: Response.
        family: Working family.
        link: Working link.

    Returns:
        ``(omega, z)``.

    Raises:
        ValueError: If the link is not implemented.
    """
    if link is Link.INVERSE:
        eta = np.maximum(x @ beta, _ETA_MIN)
        mu = 1.0 / eta
        # Reason: dmu/deta = -mu^2, so the working response SUBTRACTS.
        # Writing `+` here converges smoothly to a wrong answer and
        # passes every test but T3.13 (§3.6.5).
        return mu ** 2, eta - (y - mu) / mu ** 2
    if link is Link.LOG:
        eta = np.clip(x @ beta, -_ETA_CLIP, _ETA_CLIP)
        mu = np.maximum(np.exp(eta), _EPS)
        counting = family in (Family.POISSON, Family.ZIP)
        omega = mu if counting else np.ones(len(y))
        return omega, eta + (y - mu) / mu
    if link is Link.IDENTITY:
        eta = x @ beta
        return np.ones(len(y)), y
    raise ValueError(f"unsupported link {link}")


def _keep_eta_positive(
    x: np.ndarray, proposal: np.ndarray, current: np.ndarray
) -> np.ndarray:
    """Halve the IRLS step until ``eta`` stays positive.

    The inverse link has a bounded parameter space and an
    unconstrained IRLS step can leave it. Halving toward the last
    feasible coefficients is what R's ``glm()`` does; without it the
    fit diverges on roughly one replication in a thousand -- often
    enough to poison a Monte Carlo mean, rare enough to survive a
    smoke test.

    Args:
        x: Design matrix.
        proposal: The unconstrained IRLS step.
        current: The last feasible coefficients.

    Returns:
        A coefficient vector with ``x @ beta > _ETA_MIN`` everywhere.

    Raises:
        RuntimeError: If no halving of the step is feasible.
    """
    for _ in range(_MAX_HALVINGS):
        if np.all(x @ proposal > _ETA_MIN):
            return proposal
        proposal = 0.5 * (proposal + current)
    raise RuntimeError(
        "inverse-link IRLS could not keep eta > 0 after "
        f"{_MAX_HALVINGS} halvings"
    )
