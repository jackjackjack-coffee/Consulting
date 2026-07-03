import pytest

from consulting_toolkit.market_sizing import MarketSize, bottom_up, project_growth, top_down


def test_top_down_funnel_math():
    market = top_down(
        population=1_000_000,
        target_share_of_population=0.5,
        annual_spend_per_customer=100.0,
        serviceable_fraction=0.4,
        obtainable_share=0.1,
    )
    assert market.tam == pytest.approx(50_000_000)
    assert market.sam == pytest.approx(20_000_000)
    assert market.som == pytest.approx(2_000_000)


def test_top_down_rejects_bad_fractions():
    with pytest.raises(ValueError):
        top_down(1000, 1.5, 100.0, 0.5, 0.1)


def test_market_size_enforces_funnel_ordering():
    with pytest.raises(ValueError):
        MarketSize(tam=1.0, sam=2.0, som=0.5)


def test_bottom_up_build():
    revenue = bottom_up(
        n_outlets=10,
        transactions_per_outlet_per_day=100,
        average_ticket=5.0,
        operating_days_per_year=300,
    )
    assert revenue == pytest.approx(1_500_000)


def test_project_growth():
    projection = project_growth(100.0, cagr=0.10, years=2)
    assert projection == pytest.approx([100.0, 110.0, 121.0])
