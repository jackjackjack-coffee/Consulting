import pandas as pd
import pytest

from consulting_toolkit.market_sizing import MarketSize
from consulting_toolkit.report import build_report, money


@pytest.fixture
def report_inputs():
    return {
        "title": "Test Engagement",
        "recommendation": "Proceed with caution.",
        "market": MarketSize(tam=100e6, sam=50e6, som=5e6),
        "bottom_up_estimate": 6e6,
        "benchmark": pd.DataFrame(
            {"kpi": [1.0, 2.0], "composite_score": [0.4, 0.9], "rank": [2, 1]},
            index=["Rival A", "Rival B"],
        ),
        "segments": pd.DataFrame(
            {"customers": [10, 20], "total_revenue": [1000.0, 400.0]},
            index=["Champions", "Hibernating"],
        ),
        "scenarios": {
            "base": {"npv": 1e6, "irr": 0.15, "payback_years": 3.2},
            "downside": {"npv": -2e5, "irr": 0.02, "payback_years": None},
        },
        "sensitivities": {"margin": (-1e5, 2e6), "growth": (5e5, 1.5e6)},
    }


def test_money_formatting_tiers():
    assert money(1_234) == "$1,234"
    assert money(2_500_000) == "$2.5M"
    assert money(3_110_000_000) == "$3.11B"
    assert money(-2_500_000) == "$-2.5M"


def test_report_includes_all_core_sections(report_inputs):
    report = build_report(**report_inputs)
    for heading in (
        "# Test Engagement",
        "## Recommendation",
        "## Market opportunity",
        "## Competitive landscape",
        "## Customer segments (RFM)",
        "## Business case scenarios",
        "## NPV sensitivity (tornado)",
    ):
        assert heading in report
    assert "beyond horizon" in report  # None payback rendered gracefully


def test_optional_sections_omitted_by_default(report_inputs):
    report = build_report(**report_inputs)
    assert "Risk simulation" not in report
    assert "break-even" not in report


def test_optional_sections_rendered_when_supplied(report_inputs):
    report = build_report(
        **report_inputs,
        simulation={
            "n_sims": 10_000,
            "mean": 5e5,
            "p5": -1e6,
            "p25": -2e5,
            "p50": 4e5,
            "p75": 1.1e6,
            "p95": 2.2e6,
            "prob_value_creating": 0.63,
        },
        breakeven={"Break-even units": "25,000", "Margin of safety": "38%"},
    )
    assert "## Risk simulation (Monte Carlo)" in report
    assert "**63%**" in report
    assert "10,000 simulated cases" in report
    assert "## Outlet break-even" in report
    assert "| Break-even units | 25,000 |" in report


def test_sensitivity_rows_sorted_by_spread(report_inputs):
    report = build_report(**report_inputs)
    # margin has the wider spread, so it must appear before growth.
    assert report.index("| margin |") < report.index("| growth |")
