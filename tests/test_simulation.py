import numpy as np
import pytest

from consulting_toolkit.scenario import BusinessCase, evaluate_case
from consulting_toolkit.simulation import simulate_npv, summarize_npv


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


def test_degenerate_distribution_recovers_point_npv(base_case):
    # A zero-width uniform pins the driver at its base value, so every
    # simulated NPV must equal the deterministic one.
    npvs = simulate_npv(
        base_case,
        discount_rate=0.10,
        drivers={"growth": ("uniform", 0.10, 0.10)},
        n_sims=50,
    )
    point = evaluate_case(base_case, 0.10)["npv"]
    assert np.allclose(npvs, point)


def test_seed_reproducibility(base_case):
    drivers = {"operating_margin": ("triangular", 0.30, 0.40, 0.45)}
    first = simulate_npv(base_case, 0.10, drivers, n_sims=200, seed=1)
    second = simulate_npv(base_case, 0.10, drivers, n_sims=200, seed=1)
    other = simulate_npv(base_case, 0.10, drivers, n_sims=200, seed=2)
    assert np.array_equal(first, second)
    assert not np.array_equal(first, other)


def test_optimistic_drivers_shift_the_distribution_up(base_case):
    pessimistic = simulate_npv(
        base_case, 0.10, {"growth": ("uniform", 0.00, 0.05)}, n_sims=500, seed=0
    )
    optimistic = simulate_npv(
        base_case, 0.10, {"growth": ("uniform", 0.15, 0.20)}, n_sims=500, seed=0
    )
    assert optimistic.mean() > pessimistic.mean()


def test_driver_and_distribution_validation(base_case):
    with pytest.raises(ValueError):
        simulate_npv(base_case, 0.10, {"horizon_years": ("uniform", 3, 7)})
    with pytest.raises(ValueError):
        simulate_npv(base_case, 0.10, {"revenue_typo": ("uniform", 0, 1)})
    with pytest.raises(ValueError):
        simulate_npv(base_case, 0.10, {})
    with pytest.raises(ValueError):
        simulate_npv(base_case, 0.10, {"growth": ("lognormal", 0.1, 0.2)})
    with pytest.raises(ValueError):
        simulate_npv(base_case, 0.10, {"growth": ("triangular", 0.2, 0.1, 0.3)})
    with pytest.raises(ValueError):
        simulate_npv(base_case, 0.10, {"growth": ("normal", 0.1, -0.5)})


def test_summary_statistics_are_coherent(base_case):
    npvs = simulate_npv(
        base_case,
        0.10,
        {"year1_revenue": ("triangular", 600_000, 1_000_000, 1_200_000)},
        n_sims=2_000,
        seed=3,
    )
    summary = summarize_npv(npvs)
    assert summary["n_sims"] == 2_000
    assert summary["p5"] <= summary["p25"] <= summary["p50"]
    assert summary["p50"] <= summary["p75"] <= summary["p95"]
    assert 0.0 <= summary["prob_value_creating"] <= 1.0
    # A higher hurdle can only lower the probability of clearing it.
    tougher = summarize_npv(npvs, hurdle_npv=500_000)
    assert tougher["prob_value_creating"] <= summary["prob_value_creating"]


def test_summary_rejects_empty_input():
    with pytest.raises(ValueError):
        summarize_npv([])
