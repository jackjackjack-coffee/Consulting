"""Break-even and margin-of-safety analysis from unit economics.

The classic cost-volume-profit lens: how many units must the venture sell to
cover its fixed costs, and how much cushion does the plan have if volumes
disappoint?
"""


def contribution_margin(price: float, variable_cost: float) -> float:
    """Contribution per unit as a fraction of price."""
    if price <= 0:
        raise ValueError("price must be positive")
    if variable_cost < 0:
        raise ValueError("variable cost cannot be negative")
    return (price - variable_cost) / price


def breakeven_units(fixed_costs: float, price: float, variable_cost: float) -> float:
    """Units per period at which operating profit is exactly zero."""
    if fixed_costs < 0:
        raise ValueError("fixed costs cannot be negative")
    if price <= variable_cost:
        raise ValueError("price must exceed variable cost to ever break even")
    return fixed_costs / (price - variable_cost)


def breakeven_revenue(fixed_costs: float, price: float, variable_cost: float) -> float:
    """Revenue per period at the break-even volume."""
    return breakeven_units(fixed_costs, price, variable_cost) * price


def margin_of_safety(planned_revenue: float, breakeven_rev: float) -> float:
    """Fraction by which planned revenue can fall before losses begin.

    Negative values mean the plan is already below break-even.
    """
    if planned_revenue <= 0:
        raise ValueError("planned revenue must be positive")
    return (planned_revenue - breakeven_rev) / planned_revenue
