"""Tests for the builder and the world catalogue.

Covers T1 and T3-T7 of `references/Implementation_Guide.md` §2.6, plus
T2' -- the analytic anchor of §0/D2, which replaces the parity test the
guide wrote against a `make_population` this repository never had.
"""

import json
from pathlib import Path

import numpy as np
import pytest
from conftest import build_by_hand
from scipy.stats import spearmanr

from logic.simulation import (
    Population,
    build_index,
    center_covariate,
    draw_covariate,
    draw_outcomes,
    linear_predictor,
    mean_surfaces,
    oracle_stats,
)
from logic.simulation.world_builder import (
    WorldBuilder,
    population_fingerprint,
)
from logic.simulation.worlds import PART1_KEYS, WORLDS, build_world

GOLDEN = json.loads(
    (Path(__file__).parent / "golden_fingerprints.json")
    .read_text(encoding="utf-8")
)
RHO_GRID = (0.0, 0.25, 0.5, 0.75, 1.0)


@pytest.mark.parametrize("key", PART1_KEYS)
def test_golden_fingerprint(key):
    """T1. The realized population is the one we committed to.

    This is the refactor's safety net. A cache key hashes declared
    parameters, so a reordered RNG draw changes ``Y(0)`` while leaving
    the key untouched -- every cached result silently becomes a stale
    hit. If this fails after an environment upgrade rather than a code
    change, compare the versions recorded in the golden file first.
    """
    built = WorldBuilder(WORLDS[key]).fingerprint()
    assert built == GOLDEN["fingerprints"][key], (
        f"world {key} moved; recorded under python "
        f"{GOLDEN['versions']['python']}, numpy "
        f"{GOLDEN['versions']['numpy']}, scipy "
        f"{GOLDEN['versions']['scipy']}"
    )


@pytest.mark.parametrize("key", PART1_KEYS)
def test_all_worlds_build(key):
    """Every catalogued world survives its own invariants."""
    pop = build_world(key)
    assert isinstance(pop, Population)
    assert pop.n_obs == 1440
    assert pop.spec.key == key


@pytest.mark.parametrize("key", PART1_KEYS)
def test_determinism(key):
    """T3. Same seed, same population, twice."""
    first = WorldBuilder(WORLDS[key]).build(seed=7)
    second = WorldBuilder(WORLDS[key]).build(seed=7)
    assert np.array_equal(first.y0, second.y0)
    assert np.array_equal(first.y1, second.y1)
    assert population_fingerprint(first) == population_fingerprint(
        second
    )


@pytest.mark.parametrize("key", PART1_KEYS)
def test_seed_sensitivity(key):
    """T4. A new seed redraws the world but not its geometry."""
    builder = WorldBuilder(WORLDS[key])
    seven, eight = builder.build(seed=7), builder.build(seed=8)
    assert not np.array_equal(seven.y0, eight.y0)
    assert not np.array_equal(seven.x, eight.x)
    for column in ("market", "route", "unit", "period"):
        assert np.array_equal(getattr(seven.index, column),
                              getattr(eight.index, column))


@pytest.mark.parametrize("key", PART1_KEYS)
def test_builder_matches_a_hand_composition(key):
    """The builder adds no draw of its own to the §1.1 pipeline.

    Weaker than the guide's T2 -- both paths call the same stage
    functions -- but it does pin the composition: an extra draw, a
    different seeding rule or a different centring would show up here.
    """
    built = WorldBuilder(WORLDS[key]).build(seed=11)
    by_hand = build_by_hand(WORLDS[key], seed=11)
    for name in ("x", "x_c", "eta", "mu0", "mu1", "u0", "y0", "y1"):
        assert np.array_equal(getattr(built, name),
                              getattr(by_hand, name))


@pytest.mark.parametrize("key", PART1_KEYS)
def test_zero_knob_consumes_no_rng(key):
    """T5. sigma_tau_market = 0 must not move the stream.

    Composed here *without* `draw_effects` at all, which is the
    "branch removed" comparison §2.6 asks for: if the zero branch ever
    consumed a draw, ``y0`` would diverge from this pipeline.
    """
    spec = WORLDS[key]
    assert spec.outcome.sigma_tau_market == 0.0
    rng = np.random.default_rng(3)
    index = build_index(spec.geometry)
    x = draw_covariate(rng, spec.geometry, spec.covariate, index)
    x_c, _ = center_covariate(x)
    eta = linear_predictor(x_c, spec.outcome)
    theta_i = np.full(spec.geometry.n_obs, spec.outcome.theta)
    mu0, mu1 = mean_surfaces(eta, theta_i, spec.outcome.action)
    outcomes = draw_outcomes(rng, mu0, mu1, spec)

    built = WorldBuilder(spec).build(seed=3)
    assert np.array_equal(built.y0, outcomes.y0)
    assert np.array_equal(built.y1, outcomes.y1)


@pytest.mark.parametrize("key", PART1_KEYS)
def test_s2_tau_is_monotone_in_rho_c(key):
    """T7. The dial is monotone in every world, not just world N."""
    variances = [
        WorldBuilder(WORLDS[key].with_(coupling__rho_c=rho))
        .build().attrs["S2_tau"]
        for rho in RHO_GRID
    ]
    assert np.all(np.diff(variances) < 0.0)


@pytest.mark.parametrize("key", PART1_KEYS)
def test_pathwise_floor_is_met_at_rho_one(key):
    """T6. At the comonotonic end, S2_tau sits exactly on its floor."""
    pop = build_world(key)
    assert pop.spec.coupling.rho_c == 1.0
    assert pop.attrs["S2_tau"] == pytest.approx(
        pop.attrs["S2_tau_min"], rel=1e-9, abs=1e-30
    )


def test_world_n_hits_the_closed_form():
    """T2'. §0/D2's anchor, at both ends of the dial.

    Under TRANSLATION ``Y_i(w) = mu_iw + sigma_eps z_iw``, so at
    ``rho_c = 1`` the latent draws coincide and ``tau_i = theta``
    exactly, giving ``S2_tau = 0``; at ``rho_c = 0`` the arms are
    independent and ``S2_tau = 2 sigma_eps^2``. This is the check the
    guide's parity test cannot do -- it compares against algebra rather
    than against another implementation.
    """
    spec = WORLDS["N"]
    sigma_eps = spec.outcome.sigma_eps
    comonotonic = WorldBuilder(spec).build()
    independent = WorldBuilder(
        spec.with_(coupling__rho_c=0.0)
    ).build()

    assert comonotonic.attrs["S2_tau"] < 1e-25
    assert comonotonic.attrs["tau_fp"] == pytest.approx(
        spec.outcome.theta
    )
    assert independent.attrs["S2_tau"] == pytest.approx(
        2.0 * sigma_eps ** 2, rel=0.06
    )


def test_fingerprint_moves_with_the_population():
    """A fingerprint that ignored the draws would be worthless."""
    builder = WorldBuilder(WORLDS["G"])
    assert builder.fingerprint(seed=1) != builder.fingerprint(seed=2)
    shifted = WorldBuilder(
        WORLDS["G"].with_(outcome__b2=0.36)
    ).fingerprint()
    assert shifted != builder.fingerprint()


def test_fingerprint_ignores_labels():
    """It hashes the population, not the paperwork.

    A relabelled world is the same population; the *cache key* is what
    must also carry the label, and that is §5's job.
    """
    relabelled = WORLDS["G"].with_(label="renamed", note="")
    assert (WorldBuilder(relabelled).fingerprint()
            == WorldBuilder(WORLDS["G"]).fingerprint())


def test_builder_validates_before_drawing():
    """§2.5: a contradictory world fails at construction."""
    broken = WORLDS["Ea"].with_(outcome__b2=-0.35)
    with pytest.raises(ValueError, match=r"RATE_SHIFT needs \|b2\|"):
        WorldBuilder(broken)


def test_catalogue_is_complete_and_ordered():
    """The five worlds, in the order figures expect them."""
    assert tuple(WORLDS) == PART1_KEYS
    assert all(WORLDS[k].key == k for k in PART1_KEYS)
    assert all(WORLDS[k].note for k in PART1_KEYS)


def test_catalogue_keeps_part_one_knobs_off():
    """§1.9: b_quad and sigma_tau_market are zero in all five."""
    for key in PART1_KEYS:
        outcome = WORLDS[key].outcome
        assert outcome.b_quad == 0.0
        assert outcome.sigma_tau_market == 0.0
        assert WORLDS[key].coupling.rho_c == 1.0


def test_gamma_and_exponential_worlds_share_a_mean_surface():
    """G and Em differ only in dispersion, by construction."""
    gamma, exponential = WORLDS["G"].outcome, WORLDS["Em"].outcome
    assert (gamma.b0, gamma.b2, gamma.theta) == (
        exponential.b0, exponential.b2, exponential.theta
    )
    assert gamma.dispersion != exponential.dispersion


def test_rate_world_mean_matches_the_log_worlds():
    """§1.9: b0 = 0.125 was chosen so mu_bar = 8, matching G and Em."""
    rate = build_world("Ea")
    assert 1.0 / WORLDS["Ea"].outcome.b0 == pytest.approx(8.0)
    assert float(rate.mu0.mean()) == pytest.approx(8.0, rel=0.1)
    assert float(rate.eta.min()) > 0.0


def test_rate_world_keeps_x_positively_related_to_the_mean():
    """b2 < 0 on the rate scale is what keeps Ea comparable (§1.9).

    The association is perfectly monotone but not linear: mu =
    1/(b0 + b2 X_c) is a Mobius map, so Spearman is exactly 1 while
    Pearson sits near 0.95. Ea is the one world where "X is positively
    associated with the mean" has to be read as a rank statement.
    """
    rate = build_world("Ea")
    assert WORLDS["Ea"].outcome.b2 < 0.0
    assert spearmanr(rate.x, rate.mu0).statistic == pytest.approx(1.0)
    assert np.corrcoef(rate.x, rate.mu0)[0, 1] > 0.9


def test_unknown_world_key_is_rejected():
    """A typo names the five worlds it could have meant."""
    with pytest.raises(KeyError, match="not a Part I world"):
        build_world("Ex")


def test_oracle_table_is_attached_to_every_world():
    """The builder fills attrs; nothing downstream recomputes them."""
    for key in PART1_KEYS:
        pop = build_world(key)
        recomputed = oracle_stats(pop)
        assert set(recomputed) == set(pop.attrs)
        for name, value in recomputed.items():
            stored = pop.attrs[name]
            if isinstance(value, float) and np.isnan(value):
                assert np.isnan(stored), name
            else:
                assert value == stored, name
