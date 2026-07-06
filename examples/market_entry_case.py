"""End-to-end market-entry case study.

Fictional engagement: a specialty coffee chain evaluating entry into a
metro market of 2.4M people. The script sizes the market, benchmarks
incumbents, segments the chain's existing customer base, models the entry
business case under three scenarios, and writes a client-style markdown
report to examples/market_entry_report.md.

Run from the repository root:
    python examples/market_entry_case.py
"""

from pathlib import Path

import pandas as pd

from consulting_toolkit.benchmarking import weighted_ranking
from consulting_toolkit.breakeven import breakeven_revenue, breakeven_units, margin_of_safety
from consulting_toolkit.data import simulate_transactions
from consulting_toolkit.market_sizing import bottom_up, top_down
from consulting_toolkit.report import build_report, money
from consulting_toolkit.scenario import BusinessCase, run_scenarios, sensitivity
from consulting_toolkit.segmentation import rfm_table, score_rfm, segment_summary
from consulting_toolkit.simulation import simulate_npv, summarize_npv


def main():
    # 1. Market sizing: top-down funnel with a bottom-up cross-check.
    market = top_down(
        population=2_400_000,
        target_share_of_population=0.38,   # regular coffee-shop visitors
        annual_spend_per_customer=310.0,   # category spend per visitor
        serviceable_fraction=0.55,         # dense urban districts we can reach
        obtainable_share=0.06,             # realistic share vs. incumbents
    )
    bottom_up_estimate = bottom_up(
        n_outlets=12,
        transactions_per_outlet_per_day=340,
        average_ticket=6.80,
    )

    # 2. Competitor benchmarking (illustrative public-domain style KPIs).
    kpis = pd.DataFrame(
        {
            "outlets": [85, 40, 22, 15],
            "avg_ticket": [6.1, 7.4, 8.2, 5.2],
            "review_score": [3.9, 4.3, 4.6, 3.6],
            "price_index": [100, 115, 130, 85],  # lower = more affordable
        },
        index=["BrewCo (national)", "Harbor Roasters", "Indie Third-Wave", "QuickCup Kiosks"],
    )
    benchmark = weighted_ranking(
        kpis,
        higher_is_better={
            "outlets": True,
            "avg_ticket": True,
            "review_score": True,
            "price_index": False,
        },
        weights={"outlets": 0.3, "avg_ticket": 0.2, "review_score": 0.35, "price_index": 0.15},
    )

    # 3. Customer segmentation of the existing (home-market) base.
    transactions = simulate_transactions()
    segments = segment_summary(score_rfm(rfm_table(transactions)))

    # 4. Business case: 12 outlets, 5-year horizon, 10% discount rate.
    base_case = BusinessCase(
        initial_investment=6_500_000,
        year1_revenue=6_000_000,
        growth=0.12,
        operating_margin=0.34,
        fixed_costs=650_000,
        horizon_years=5,
    )
    scenarios = run_scenarios(
        base_case,
        discount_rate=0.10,
        scenarios={
            "upside": {"growth": 0.18, "operating_margin": 0.37},
            "downside": {"growth": 0.05, "operating_margin": 0.30, "year1_revenue": 5_000_000},
        },
    )
    sensitivities = sensitivity(
        base_case,
        discount_rate=0.10,
        swings={
            "year1_revenue": 0.15,
            "operating_margin": 0.15,
            "growth": 0.50,
            "initial_investment": 0.15,
            "fixed_costs": 0.25,
        },
    )

    # 5. Monte Carlo risk simulation: low / most-likely / high estimates for
    # each driver (triangular), independent draws, 10,000 cases.
    npvs = simulate_npv(
        base_case,
        discount_rate=0.10,
        drivers={
            "year1_revenue": ("triangular", 4_800_000, 6_000_000, 6_900_000),
            "growth": ("triangular", 0.03, 0.12, 0.20),
            "operating_margin": ("triangular", 0.28, 0.34, 0.38),
            "initial_investment": ("triangular", 5_800_000, 6_500_000, 7_800_000),
            "fixed_costs": ("normal", 650_000, 60_000),
        },
        n_sims=10_000,
        seed=42,
    )
    simulation = summarize_npv(npvs)

    # 6. Break-even for a mature outlet's unit economics.
    ticket, variable_cost, outlet_fixed = 6.80, 2.60, 380_000
    be_units = breakeven_units(outlet_fixed, ticket, variable_cost)
    be_revenue = breakeven_revenue(outlet_fixed, ticket, variable_cost)
    planned_revenue = 340 * ticket * 360  # plan: 340 transactions/day
    safety = margin_of_safety(planned_revenue, be_revenue)
    breakeven = {
        "Break-even transactions / day": f"{be_units / 360:,.0f}",
        "Break-even annual revenue": money(be_revenue),
        "Planned annual revenue (340 tx/day)": money(planned_revenue),
        "Margin of safety": f"{safety:.0%}",
    }

    recommendation = (
        "Enter the market with a 12-outlet footprint concentrated in dense urban "
        "districts, but stage the rollout. The top-down SOM (~$9M) is corroborated "
        "by the bottom-up build (~$10M), and the base case delivers positive NPV at "
        "a 10% discount rate with payback inside the 5-year horizon. The case is "
        "not robust to the downside scenario (negative NPV), and sensitivity "
        "analysis shows value hinges on revenue drivers (year-1 revenue and "
        "operating margin). Monte Carlo simulation across 10,000 cases puts "
        f"the probability of value creation at {simulation['prob_value_creating']:.0%}. "
        "De-risk with a phased rollout: 4 pilot outlets in year 1, expanding "
        "only if unit economics match plan."
    )

    report = build_report(
        title="Market Entry Assessment: Specialty Coffee Chain",
        recommendation=recommendation,
        market=market,
        bottom_up_estimate=bottom_up_estimate,
        benchmark=benchmark,
        segments=segments,
        scenarios=scenarios,
        sensitivities=sensitivities,
        simulation=simulation,
        breakeven=breakeven,
    )

    out_path = Path(__file__).parent / "market_entry_report.md"
    out_path.write_text(report)
    print(report)
    print(f"\nReport written to {out_path}")


if __name__ == "__main__":
    main()
