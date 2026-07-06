"""Assemble analysis outputs into a client-style markdown report."""

import pandas as pd

from .market_sizing import MarketSize


def money(value: float) -> str:
    """Compact currency formatting used throughout the report."""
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
    simulation: dict | None = None,
    breakeven: dict[str, str] | None = None,
) -> str:
    """Render all analyses into a single markdown document.

    `simulation` is an NPV summary from `simulation.summarize_npv`;
    `breakeven` maps row labels to pre-formatted values. Both sections are
    omitted when not supplied.
    """
    lines = [f"# {title}", ""]

    lines += ["## Recommendation", "", recommendation, ""]

    lines += [
        "## Market opportunity",
        "",
        "| Funnel stage | Annual revenue |",
        "|---|---|",
        f"| TAM | {money(market.tam)} |",
        f"| SAM | {money(market.sam)} |",
        f"| SOM | {money(market.som)} |",
        "",
        f"Bottom-up cross-check from unit economics: {money(bottom_up_estimate)} "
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
            f"| {name} | {money(result['npv'])} | {result['irr']:.1%} | {payback} |"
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
            f"| {driver} | {money(low)} | {money(high)} | {money(abs(high - low))} |"
        )
    lines.append("")

    if simulation is not None:
        lines += [
            "## Risk simulation (Monte Carlo)",
            "",
            f"Across {simulation['n_sims']:,} simulated cases, the probability of "
            f"creating value at the hurdle rate is "
            f"**{simulation['prob_value_creating']:.0%}**.",
            "",
            "| NPV distribution | Value |",
            "|---|---|",
            f"| Mean | {money(simulation['mean'])} |",
            f"| 5th percentile | {money(simulation['p5'])} |",
            f"| 25th percentile | {money(simulation['p25'])} |",
            f"| Median | {money(simulation['p50'])} |",
            f"| 75th percentile | {money(simulation['p75'])} |",
            f"| 95th percentile | {money(simulation['p95'])} |",
            "",
        ]

    if breakeven is not None:
        lines += [
            "## Outlet break-even",
            "",
            "| Measure | Value |",
            "|---|---|",
        ]
        lines += [f"| {label} | {value} |" for label, value in breakeven.items()]
        lines.append("")

    return "\n".join(lines)
