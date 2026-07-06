"""Monte Carlo simulation of the business case.

Point scenarios (base / upside / downside) show three hand-picked outcomes;
simulation shows the whole distribution. Each uncertain driver gets a
probability distribution, thousands of cases are drawn, and the output is
the resulting NPV distribution -- including the number a decision committee
actually asks for: the probability the case creates value at the hurdle rate.
"""

from dataclasses import fields, replace

import numpy as np

from .scenario import BusinessCase, npv


def _draw(rng: np.random.Generator, spec: tuple, size: int) -> np.ndarray:
    """Draw `size` values from a distribution spec.

    Specs: ("triangular", low, mode, high), ("normal", mean, sd), or
    ("uniform", low, high). Triangular is the consulting workhorse: it takes
    exactly the low / most-likely / high estimates an expert interview yields.
    """
    kind, *params = spec
    if kind == "triangular":
        low, mode, high = params
        if not low <= mode <= high or low >= high:
            raise ValueError("triangular requires low <= mode <= high and low < high")
        return rng.triangular(low, mode, high, size)
    if kind == "normal":
        mean, sd = params
        if sd <= 0:
            raise ValueError("normal requires a positive standard deviation")
        return rng.normal(mean, sd, size)
    if kind == "uniform":
        low, high = params
        if low > high:
            raise ValueError("uniform requires low <= high")
        return rng.uniform(low, high, size)
    raise ValueError(f"unknown distribution {kind!r}; use triangular, normal, or uniform")


def simulate_npv(
    base_case: BusinessCase,
    discount_rate: float,
    drivers: dict[str, tuple],
    n_sims: int = 10_000,
    seed: int = 0,
) -> np.ndarray:
    """Simulate the NPV distribution under uncertain drivers.

    `drivers` maps BusinessCase fields to distribution specs (see `_draw`);
    fields not listed stay at their base value, and drivers are drawn
    independently. Returns the array of simulated NPVs.
    """
    if n_sims < 1:
        raise ValueError("n_sims must be positive")
    if not drivers:
        raise ValueError("provide at least one uncertain driver")
    flexible = {f.name for f in fields(BusinessCase)} - {"horizon_years"}
    unknown = set(drivers) - flexible
    if unknown:
        raise ValueError(f"not simulatable BusinessCase fields: {sorted(unknown)}")

    rng = np.random.default_rng(seed)
    draws = {name: _draw(rng, spec, n_sims) for name, spec in drivers.items()}
    npvs = np.empty(n_sims)
    for i in range(n_sims):
        case = replace(
            base_case, **{name: float(values[i]) for name, values in draws.items()}
        )
        npvs[i] = npv(discount_rate, case.cash_flows())
    return npvs


def summarize_npv(npvs, hurdle_npv: float = 0.0) -> dict:
    """Decision-ready summary of a simulated NPV distribution.

    `prob_value_creating` is the share of simulations with NPV above
    `hurdle_npv` (0 = clears the discount rate exactly).
    """
    npvs = np.asarray(npvs, dtype=float)
    if npvs.size == 0:
        raise ValueError("npvs is empty")
    p5, p25, p50, p75, p95 = np.percentile(npvs, [5, 25, 50, 75, 95])
    return {
        "n_sims": int(npvs.size),
        "mean": float(npvs.mean()),
        "p5": float(p5),
        "p25": float(p25),
        "p50": float(p50),
        "p75": float(p75),
        "p95": float(p95),
        "prob_value_creating": float((npvs > hurdle_npv).mean()),
    }
