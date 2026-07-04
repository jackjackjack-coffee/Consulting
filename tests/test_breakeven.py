import pytest

from consulting_toolkit.breakeven import (
    breakeven_revenue,
    breakeven_units,
    contribution_margin,
    margin_of_safety,
)


def test_contribution_margin_known_value():
    assert contribution_margin(price=10.0, variable_cost=6.0) == pytest.approx(0.40)


def test_breakeven_units_known_value():
    # 100,000 fixed / (10 - 6) contribution per unit = 25,000 units
    assert breakeven_units(100_000, 10.0, 6.0) == pytest.approx(25_000)


def test_breakeven_revenue_is_units_times_price():
    assert breakeven_revenue(100_000, 10.0, 6.0) == pytest.approx(250_000)


def test_margin_of_safety_known_value():
    assert margin_of_safety(400_000, 250_000) == pytest.approx(0.375)


def test_margin_of_safety_negative_below_breakeven():
    assert margin_of_safety(200_000, 250_000) < 0


def test_validation_errors():
    with pytest.raises(ValueError):
        contribution_margin(0.0, 1.0)
    with pytest.raises(ValueError):
        contribution_margin(10.0, -1.0)
    with pytest.raises(ValueError):
        breakeven_units(-1.0, 10.0, 6.0)
    with pytest.raises(ValueError):
        breakeven_units(100_000, 6.0, 6.0)  # no contribution per unit
    with pytest.raises(ValueError):
        margin_of_safety(0.0, 250_000)
