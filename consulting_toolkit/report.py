"""Assemble analysis outputs into a client-style markdown report."""

import pandas as pd

from .market_sizing import MarketSize


def _money(value: float) -> str:
    if abs(value) >= 1e9:
        return f"${value / 1e9:,.2f}B"
    if abs(value) >= 1e6:
        return f"${value / 1e6:,.1f}M"
    return f"${value:,.0f}"


def build_report(
    title: str,
    recommendation: str,
    market: MarketSize,
    bottom_up_estimate: float,
    benchmark: pd.DataFrame,
    segments: pd.DataFrame,
    scenarios: dict[str, dict],
    sensitivities: dict[str, tuple[float, float]],
) -> str:
    """Render all analyses into a single markdown document."""
    lines = [f"# {title}", ""]

    lines += ["## Recommendation", "", recommendation, ""]

    lines += [
        "## Market opportunity",
        "",
        "| Funnel stage | Annual revenue |",
        "|---|---|",
        f"| TAM | {_money(market.tam)} |",
        f"| SAM | {_money(market.sam)} |",
        f"| SOM | {_money(market.som)} |",
        "",
        f"Bottom-up cross-check from unit economics: {_money(bottom_up_estimate)} "
        f"({bottom_up_estimate / market.som:.0%} of top-down SOM).",
        "",
    ]

    lines += [
        "## Competitive landscape",
        "",
        benchmark.round(2).to_markdown(),
        "",
    ]

    lines += [
        "## Customer segments (RFM)",
        "",
        segments.round(2).to_markdown(),
        "",
    ]

    lines += [
        "## Business case scenarios",
        "",
        "| Scenario | NPV | IRR | Payback (yrs) |",
        "|---|---|---|---|",
    ]
    for name, result in scenarios.items():
        payback = (
            f"{result['payback_years']:.1f}"
            if result["payback_years"] is not None
            else "beyond horizon"
        )
        lines.append(
            f"| {name} | {_money(result['npv'])} | {result['irr']:.1%} | {payback} |"
        )
    lines.append("")

    lines += [
        "## NPV sensitivity (tornado)",
        "",
        "| Driver | NPV at -swing | NPV at +swing | Spread |",
        "|---|---|---|---|",
    ]
    ordered = sorted(
        sensitivities.items(), key=lambda kv: abs(kv[1][1] - kv[1][0]), reverse=True
    )
    for driver, (low, high) in ordered:
        lines.append(
            f"| {driver} | {_money(low)} | {_money(high)} | {_money(abs(high - low))} |"
        )
    lines.append("")

    return "\n".join(lines)
