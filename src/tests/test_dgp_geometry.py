"""Network geometry and zone partitions."""

import numpy as np
import pytest

from logic.dgp import (
    NetworkSpec,
    build_network,
    make_partition,
    neighbour_matrix,
)


@pytest.fixture(scope="module")
def network():
    return build_network(NetworkSpec())


def test_default_network_has_twenty_routes_and_even_flights(network):
    assert network.n_routes == 20
    assert network.n_flights == 100
    assert network.incidence.sum(axis=1).tolist() == list(
        network.flights_per_route)


def test_neighbour_weights_are_row_normalized_and_on_a_line(network):
    weights = network.neighbour_weights
    np.testing.assert_allclose(weights.sum(axis=1), 1.0)
    assert np.count_nonzero(weights[0]) == 1      # northern end
    assert np.count_nonzero(weights[-1]) == 1     # southern end
    assert np.count_nonzero(weights[5]) == 2
    assert np.all(np.diag(weights) == 0)


def test_radius_zero_has_no_neighbours():
    assert not neighbour_matrix(5, 0).any()


def test_route_needs_two_flights():
    with pytest.raises(ValueError, match="2 flights"):
        NetworkSpec(flights_per_route=(3, 1, 4))


@pytest.mark.parametrize("g, zones", [(1, 20), (2, 10), (5, 4), (20, 1)])
def test_partition_block_counts(network, g, zones):
    partition = make_partition(network, g)
    assert partition.n_zones == zones
    assert partition.flights_per_zone.sum() == network.n_flights


def test_crossing_share_falls_with_coarser_contiguous_blocks(network):
    shares = [make_partition(network, g).crossing_share
              for g in (1, 2, 5, 20)]
    assert shares[0] == pytest.approx(1.0)
    assert shares[-1] == pytest.approx(0.0)
    assert shares[0] > shares[1] > shares[2] > shares[3]


def test_scrambled_blocks_cross_more_than_contiguous(network):
    rng = np.random.default_rng(0)
    aware = make_partition(network, 5).crossing_share
    scrambled = make_partition(network, 5, rng=rng)
    assert not scrambled.contiguous
    assert scrambled.crossing_share > aware


def test_partition_must_divide_routes(network):
    with pytest.raises(ValueError, match="divide"):
        make_partition(network, 3)
