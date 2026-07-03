import pandas as pd
import pytest

from consulting_toolkit.benchmarking import normalize_kpis, weighted_ranking


@pytest.fixture
def kpis():
    return pd.DataFrame(
        {"share": [0.4, 0.2, 0.1], "price": [10.0, 8.0, 12.0]},
        index=["A", "B", "C"],
    )


DIRECTIONS = {"share": True, "price": False}


def test_normalize_bounds_and_direction(kpis):
    normalized = normalize_kpis(kpis, DIRECTIONS)
    assert ((normalized >= 0) & (normalized <= 1)).all().all()
    # A has the largest share -> 1.0 ; C has the highest price -> 0.0
    assert normalized.loc["A", "share"] == 1.0
    assert normalized.loc["C", "price"] == 0.0


def test_normalize_requires_direction_for_every_kpi(kpis):
    with pytest.raises(ValueError):
        normalize_kpis(kpis, {"share": True})


def test_weighted_ranking_orders_best_first(kpis):
    ranked = weighted_ranking(kpis, DIRECTIONS, weights={"share": 0.7, "price": 0.3})
    assert list(ranked["rank"]) == sorted(ranked["rank"])
    assert ranked.index[0] == "A"  # dominant share with only mid price
    assert ranked["composite_score"].between(0, 1).all()


def test_weighted_ranking_validates_weights(kpis):
    with pytest.raises(ValueError):
        weighted_ranking(kpis, DIRECTIONS, weights={"share": 1.0})
