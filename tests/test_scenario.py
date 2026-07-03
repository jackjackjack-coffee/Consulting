import pytest

from consulting_toolkit.scenario import (
    BusinessCase,
    evaluate_case,
    irr,
    npv,
    payback_period,
    run_scenarios,
    sensitivity,
)


@pytest.fixture
def base_case():
    return BusinessCase(
        initial_investment=1_000_000,
        year1_revenue=1_000_000,
        growth=0.10,
        operating_margin=0.40,
        fixed_costs=100_000,
        horizon_years=5,
    )


def test_npv_known_value():
    # -100 today, +110 in one year at 10% -> NPV = 0
    assert npv(0.10, [-100.0, 110.0]) == pytest.approx(0.0)


def test_irr_recovers_known_rate():
    assert irr([-100.0, 110.0]) == pytest.approx(0.10, abs=1e-6)


def test_irr_requires_sign_change():
    with pytest.raises(ValueError):
        irr([100.0, 110.0])


def test_payback_interpolates():
    # Recover 1000 with 400/yr -> payback at 2.5 years
    assert payback_period([-1000.0, 400.0, 400.0, 400.0]) == pytest.approx(2.5)
    assert payback_period([-1000.0, 100.0]) is None


def test_cash_flows_shape_and_growth(base_case):
    flows = base_case.cash_flows()
    assert len(flows) == 6
    assert flows[0] == -1_000_000
    assert flows[1] == pytest.approx(1_000_000 * 0.40 - 100_000)
    assert flows[2] > flows[1]  # revenue growth flows through


def test_scenarios_move_npv_in_right_direction(base_case):
    results = run_scenarios(
        base_case,
        discount_rate=0.10,
        scenarios={
            "upside": {"growth": 0.20},
            "downside": {"operating_margin": 0.25},
        },
    )
    assert results["upside"]["npv"] > results["base"]["npv"]
    assert results["downside"]["npv"] < results["base"]["npv"]


def test_sensitivity_spread_orientation(base_case):
    result = sensitivity(base_case, discount_rate=0.10, swings={"operating_margin": 0.2})
    low, high = result["operating_margin"]
    assert low < high  # more margin -> more NPV
    base_npv = evaluate_case(base_case, 0.10)["npv"]
    assert low < base_npv < high
