"""Business-case financials: NPV, IRR, payback, scenarios, and sensitivity."""

from dataclasses import dataclass, replace


@dataclass
class BusinessCase:
    """Simple market-entry business case.

    Year 0 carries the upfront investment; years 1..horizon earn
    revenue * margin - fixed_costs, with revenue growing at `growth`.
    """

    initial_investment: float
    year1_revenue: float
    growth: float  # annual revenue growth rate
    operating_margin: float  # contribution margin on revenue
    fixed_costs: float  # annual overhead
    horizon_years: int = 5

    def cash_flows(self) -> list[float]:
        """Year-by-year cash flows, index 0 = investment year."""
        flows = [-self.initial_investment]
        for year in range(1, self.horizon_years + 1):
            revenue = self.year1_revenue * (1 + self.growth) ** (year - 1)
            flows.append(revenue * self.operating_margin - self.fixed_costs)
        return flows


def npv(rate: float, cash_flows: list[float]) -> float:
    """Net present value; cash_flows[0] occurs today (undiscounted)."""
    if rate <= -1:
        raise ValueError("rate must be greater than -100%")
    return sum(cf / (1 + rate) ** t for t, cf in enumerate(cash_flows))


def irr(cash_flows: list[float], lo: float = -0.99, hi: float = 10.0) -> float:
    """Internal rate of return via bisection on NPV(rate) = 0."""
    f_lo, f_hi = npv(lo, cash_flows), npv(hi, cash_flows)
    if f_lo * f_hi > 0:
        raise ValueError("IRR not bracketed: cash flows may not change sign")
    for _ in range(200):
        mid = (lo + hi) / 2
        f_mid = npv(mid, cash_flows)
        if abs(f_mid) < 1e-9:
            return mid
        if f_lo * f_mid < 0:
            hi = mid
        else:
            lo, f_lo = mid, f_mid
    return (lo + hi) / 2


def payback_period(cash_flows: list[float]) -> float | None:
    """Years until cumulative cash flow turns positive (linear interpolation
    within the crossover year); None if never recovered in the horizon."""
    cumulative = 0.0
    for t, cf in enumerate(cash_flows):
        previous = cumulative
        cumulative += cf
        if cumulative >= 0 and t > 0:
            return t - 1 + (-previous / cf if cf > 0 else 0)
    return None


def evaluate_case(case: BusinessCase, discount_rate: float) -> dict:
    flows = case.cash_flows()
    return {
        "npv": npv(discount_rate, flows),
        "irr": irr(flows),
        "payback_years": payback_period(flows),
        "cash_flows": flows,
    }


def run_scenarios(
    base_case: BusinessCase, discount_rate: float, scenarios: dict[str, dict]
) -> dict[str, dict]:
    """Evaluate the base case plus named variants.

    `scenarios` maps a scenario name to field overrides, e.g.
    {"downside": {"growth": 0.02, "year1_revenue": 800_000}}.
    """
    results = {"base": evaluate_case(base_case, discount_rate)}
    for name, overrides in scenarios.items():
        results[name] = evaluate_case(replace(base_case, **overrides), discount_rate)
    return results


def sensitivity(
    base_case: BusinessCase,
    discount_rate: float,
    swings: dict[str, float],
) -> dict[str, tuple[float, float]]:
    """One-way (tornado) sensitivity of NPV to each driver.

    For each field in `swings`, flex the base value by ±swing (relative) and
    return the (low, high) NPV pair.
    """
    results = {}
    for field_name, swing in swings.items():
        base_value = getattr(base_case, field_name)
        low = evaluate_case(
            replace(base_case, **{field_name: base_value * (1 - swing)}), discount_rate
        )["npv"]
        high = evaluate_case(
            replace(base_case, **{field_name: base_value * (1 + swing)}), discount_rate
        )["npv"]
        results[field_name] = (low, high)
    return results
