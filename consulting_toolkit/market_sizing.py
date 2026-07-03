"""Market sizing: TAM / SAM / SOM with top-down and bottom-up cross-checks."""

from dataclasses import dataclass


@dataclass
class MarketSize:
    """Market funnel in annual revenue terms (same currency throughout)."""

    tam: float  # total addressable market
    sam: float  # serviceable addressable market
    som: float  # serviceable obtainable market

    def __post_init__(self):
        if not self.tam >= self.sam >= self.som >= 0:
            raise ValueError("expected TAM >= SAM >= SOM >= 0")

    def as_dict(self) -> dict:
        return {"TAM": self.tam, "SAM": self.sam, "SOM": self.som}


def top_down(
    population: int,
    target_share_of_population: float,
    annual_spend_per_customer: float,
    serviceable_fraction: float,
    obtainable_share: float,
) -> MarketSize:
    """Top-down funnel: population -> target customers -> spend -> TAM/SAM/SOM.

    Args:
        population: total population of the geography.
        target_share_of_population: fraction that fits the customer profile.
        annual_spend_per_customer: category spend per target customer per year.
        serviceable_fraction: share of TAM reachable with the planned
            footprint/channels (defines SAM).
        obtainable_share: realistic market share of SAM given competition
            (defines SOM).
    """
    for name, value in {
        "target_share_of_population": target_share_of_population,
        "serviceable_fraction": serviceable_fraction,
        "obtainable_share": obtainable_share,
    }.items():
        if not 0 <= value <= 1:
            raise ValueError(f"{name} must be between 0 and 1")

    tam = population * target_share_of_population * annual_spend_per_customer
    sam = tam * serviceable_fraction
    som = sam * obtainable_share
    return MarketSize(tam=tam, sam=sam, som=som)


def bottom_up(
    n_outlets: int,
    transactions_per_outlet_per_day: float,
    average_ticket: float,
    operating_days_per_year: int = 360,
) -> float:
    """Bottom-up revenue build from unit economics (annual revenue).

    Used as a sanity cross-check on the top-down SOM: the two approaches
    should land within the same order of magnitude.
    """
    if min(n_outlets, transactions_per_outlet_per_day, average_ticket) < 0:
        raise ValueError("inputs must be non-negative")
    return n_outlets * transactions_per_outlet_per_day * average_ticket * operating_days_per_year


def project_growth(base_value: float, cagr: float, years: int) -> list[float]:
    """Project a value forward at a constant annual growth rate.

    Returns a list of length years + 1, starting with the base year.
    """
    if years < 0:
        raise ValueError("years must be non-negative")
    return [base_value * (1 + cagr) ** t for t in range(years + 1)]
