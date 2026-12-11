"""Tests of the publication figures: decomposition, profiles, export."""

import matplotlib

matplotlib.use("Agg")

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import pytest  # noqa: E402

from logic.analysis import effect_decomposition  # noqa: E402
from logic.viz.export import save_figure  # noqa: E402
from logic.viz.profiles import (  # noqa: E402
    PROFILES,
    finish,
    new_figure,
    use_profile,
)
from logic.viz.result_figures import fig_decision_table  # noqa: E402


def _row(design: str, n_blocks: int, x: float) -> dict:
    """A minimal summary row for the decomposition."""
    return {"design_name": design, "design": design, "n_blocks": n_blocks,
            "crossing_share": x, "phi_route": 0.5, "phi_nbr": 0.05,
            "n_flights": 100}


def test_decomposition_matches_closed_form_bias():
    rows = pd.DataFrame([_row("SB-N", 1, 0.0), _row("CR", 100, 1.0),
                         _row("CL", 10, 0.45), _row("SB-R", 10, 0.45)])
    out = effect_decomposition(rows).set_index("design_name")
    assert out.loc["SB-N", "recovered"] == 1.0
    cr = 1 - (0.55 * 100 / 99) / 1.55
    assert out.loc["CR", "recovered"] == pytest.approx(cr)
    assert out.loc["CL", "lost_neighbour"] == pytest.approx(
        0.05 * 0.45 * 10 / 9)
    assert out.loc["SB-R", "lost_neighbour"] == pytest.approx(0.05 * 0.45)
    lost = out.filter(like="lost_").to_numpy()
    size = out.filter(like="size_").to_numpy()
    assert np.all(lost <= size + 1e-12)


@pytest.mark.parametrize("name", list(PROFILES))
def test_profiles_frame_and_export(name, tmp_path):
    profile = use_profile(name)
    fig, ax = new_figure(profile)
    ax.plot([0, 1], [0, 1])
    finish(fig, profile, "Title", r"A long subtitle with $\tau = 0.47$ "
           "that has to wrap " * 4, "Source note.")
    assert (len(fig.texts) > 0) == profile.framed
    path = save_figure(fig, "probe", profile, folder=tmp_path)
    suffix = ".pdf" if name == "paper" else ".png"
    assert path.suffix == suffix and path.stat().st_size > 0


def test_decision_table_draws_every_cell():
    profile = use_profile("post")
    rows = [("a situation", "SB-N", "what to expect")] * 3
    fig = fig_decision_table(rows, profile)
    texts = [t.get_text() for t in fig.axes[0].texts]
    assert texts.count("SB-N") == 3


def test_parameter_table_reads_the_specs():
    from logic.analysis.post_tables import parameter_table
    from logic.dgp import build_world

    table = parameter_table(build_world("C").network)
    settings = dict(zip(table["Component"], table["Setting"]))
    assert "τ = 1.55·θ" in settings["Global effect"]
    assert "100 daily flights" in settings["Network"]


def test_fig_table_wraps_long_cells():
    profile = use_profile("post")
    frame = pd.DataFrame({"a": ["short", "x " * 80], "b": ["1", "2"]})
    from logic.viz.table_figures import fig_table

    fig = fig_table(frame, profile, "T", widths=(0.8, 0.2))
    long_cell = [t.get_text() for t in fig.axes[0].texts
                 if t.get_text().startswith("x")][0]
    assert long_cell.count("\n") >= 2


def test_design_label_spells_out_codes_only_when_asked():
    from logic.viz.style import design_label

    assert design_label("SB-P(g2)") == "SB-P(g2)"
    assert design_label("SB-P(g2)", full=True) == "Pod switchback"
    assert design_label("CL(g5)", full=True) == ("Cluster randomization "
                                                 "(g = 5)")
    assert design_label("SB-N", full=True, wrap=True) == (
        "Whole-network\nswitchback")
    assert PROFILES["post"].full_names and not PROFILES["paper"].full_names


def test_network_graph_has_routes_and_neighbour_links():
    from logic.dgp import build_world, make_partition
    from logic.viz.network_figure import HUB, fan_layout, network_graph

    network = build_world("C").network
    graph = network_graph(network, make_partition(network, 2))
    kinds = [d["kind"] for _, _, d in graph.edges(data=True)]
    assert kinds.count("route") == network.n_routes
    assert kinds.count("neighbour") == network.n_routes - 1
    crossing = [d["crossing"] for _, _, d in graph.edges(data=True)
                if d["kind"] == "neighbour"]
    # Reason: 10 clusters of two on a line have 9 borders.
    assert sum(crossing) == 9
    assert graph.degree(HUB) == network.n_routes
    pos = fan_layout(network.n_routes)
    assert pos[0][1] > 0 > pos[network.n_routes - 1][1]  # north on top


def test_model_lines_read_the_specs():
    from logic.viz.equation_figures import fig_equations, model_lines

    equation, rows = model_lines()
    meaning = dict(rows)
    assert r"0.5^2" in meaning["flight level"]
    assert r"1.55\,\theta" in meaning["global effect"]
    assert "0.05" in equation[1]
    fig = fig_equations(equation, rows, use_profile("post"), "T")
    assert len(fig.axes[0].texts) == len(equation) + 2 * len(rows)
