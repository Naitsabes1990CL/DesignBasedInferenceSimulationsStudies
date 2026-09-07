"""Design-based simulation: worlds, populations, and the builder.

Reference: `references/Implementation_Guide.md` §1-2.

A world is built in five stages, each a pure function of ``(rng, spec)``
consuming randomness in a fixed, contractual order (§1.1). This package
exposes the specs that describe a world and, once later stages land, the
`WorldBuilder` that composes them.
"""

from .assignment import (
    MATCHED,
    AssignmentSpec,
    Mechanism,
    assign,
    n_blocks,
    validate_assignment,
)
from .coupling import (
    Outcomes,
    comonotonic_tau_variance,
    draw_latent_pair,
    draw_outcomes,
    inverse_marginal_cdf,
    to_uniform,
)
from .enums import ActionGroup, Family, Link
from .estimators import EstimatorFit, dim, influence, lin
from .fixed_points import all_ok, check_fixed_points, neyman_se
from .glm import glm_fit, predict
from .gob import gob
from .index import LEVELS, ROUTE_PERIOD_MULTIPLIER, Index, build_index
from .oracle import (
    arm_r2_true,
    rate_margin,
    design_variance,
    link_noise_variance,
    link_r2,
    oracle_stats,
)
from .population import (
    Population,
    to_covariate_frame,
    to_frame,
    to_oracle_frame,
)
from .specs import (
    CouplingSpec,
    CovariateSpec,
    Geometry,
    OutcomeSpec,
    WorldSpec,
)
from .rungs import (
    CORRECT_RUNG,
    PART1_RUNG,
    RUNG_SPEC,
    Rung,
    is_admissible,
    working_family,
    working_link,
)
from .stages import (
    center_covariate,
    draw_covariate,
    draw_effects,
    linear_predictor,
    mean_surfaces,
    period_trend,
)
from .trial import (
    DrawSummary,
    replicate,
    to_trial_frame,
    assignment_draws,
    difference_in_means,
    observe,
    run_trial,
)
from .validation import check_invariants, validate_spec
from .variance import psi_se, sandwich_se
from .world_builder import WorldBuilder, population_fingerprint
from .worlds import PART1_KEYS, WORLDS, build_world

__all__ = [
    "ActionGroup",
    "AssignmentSpec",
    "CORRECT_RUNG",
    "CouplingSpec",
    "CovariateSpec",
    "DrawSummary",
    "EstimatorFit",
    "Family",
    "Geometry",
    "Index",
    "LEVELS",
    "Link",
    "MATCHED",
    "Mechanism",
    "OutcomeSpec",
    "Outcomes",
    "PART1_KEYS",
    "PART1_RUNG",
    "Population",
    "ROUTE_PERIOD_MULTIPLIER",
    "RUNG_SPEC",
    "Rung",
    "WORLDS",
    "WorldBuilder",
    "WorldSpec",
    "all_ok",
    "arm_r2_true",
    "assign",
    "assignment_draws",
    "build_index",
    "build_world",
    "center_covariate",
    "check_fixed_points",
    "check_invariants",
    "comonotonic_tau_variance",
    "design_variance",
    "difference_in_means",
    "dim",
    "draw_covariate",
    "draw_effects",
    "draw_latent_pair",
    "draw_outcomes",
    "glm_fit",
    "gob",
    "influence",
    "inverse_marginal_cdf",
    "is_admissible",
    "lin",
    "linear_predictor",
    "link_noise_variance",
    "link_r2",
    "mean_surfaces",
    "n_blocks",
    "neyman_se",
    "observe",
    "oracle_stats",
    "period_trend",
    "population_fingerprint",
    "predict",
    "psi_se",
    "rate_margin",
    "replicate",
    "run_trial",
    "sandwich_se",
    "to_covariate_frame",
    "to_frame",
    "to_oracle_frame",
    "to_trial_frame",
    "to_uniform",
    "validate_assignment",
    "validate_spec",
    "working_family",
    "working_link",
]
