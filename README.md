# Consulting Analytics Toolkit

[![CI](https://github.com/jackjackjack-coffee/Consulting/actions/workflows/ci.yml/badge.svg)](https://github.com/jackjackjack-coffee/Consulting/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.10%2B-blue.svg)

A Python toolkit that reproduces the quantitative core of a strategy-consulting engagement — the analyses behind a market-entry recommendation — and assembles them into a client-style report:

- **Market sizing:** top-down TAM / SAM / SOM funnel with a bottom-up unit-economics cross-check and CAGR projections.
- **Competitor benchmarking:** KPI normalization (handling both "higher is better" and "lower is better" metrics) and weighted composite ranking.
- **Customer segmentation:** RFM (recency / frequency / monetary) scoring with named strategic segments and a revenue-share summary.
- **Business case modeling:** NPV, IRR, and payback period; base / upside / downside scenarios; one-way (tornado) sensitivity analysis of NPV drivers.
- **Risk simulation:** Monte Carlo over the whole business case — triangular low/likely/high estimates per driver, 10,000 simulated cases, and the number a decision committee actually asks for: the probability the case creates value.
- **Break-even analysis:** cost-volume-profit from unit economics — contribution margin, break-even volume and revenue, margin of safety.
- **Report generation:** all outputs rendered into a single markdown deliverable with an executive recommendation up front.

## Gallery

All charts are generated from code in this repo (`python scripts/generate_charts.py`) on the same fictional case as the report, with fixed seeds.

| | |
|---|---|
| ![Tornado sensitivity chart](docs/img/tornado.png) | ![Monte Carlo NPV distribution](docs/img/npv_distribution.png) |
| ![TAM SAM SOM funnel](docs/img/market_funnel.png) | ![Segment revenue bars](docs/img/segment_revenue.png) |

## Project structure

```
consulting_toolkit/
├── market_sizing.py   # TAM/SAM/SOM funnel, bottom-up build, growth projection
├── benchmarking.py    # KPI normalization + weighted competitor ranking
├── segmentation.py    # RFM scoring, segment labels, segment summary
├── scenario.py        # NPV / IRR / payback, scenarios, tornado sensitivity
├── simulation.py      # Monte Carlo NPV distribution + decision-ready summary
├── breakeven.py       # contribution margin, break-even, margin of safety
├── data.py            # synthetic transaction-log generator
└── report.py          # markdown report assembly
examples/
└── market_entry_case.py   # end-to-end case: coffee chain entering a 2.4M metro
scripts/generate_charts.py # regenerates the README gallery
tests/                 # pytest suite covering every module
```

## Quick start

```bash
pip install -e ".[dev]"

python examples/market_entry_case.py   # writes examples/market_entry_report.md
pytest
ruff check .
```

## The example engagement

A fictional specialty coffee chain is evaluating entry into a metro market of 2.4M people. The script:

1. Sizes the opportunity top-down (population → target visitors → category spend → TAM ≈ $283M → SAM ≈ $156M → SOM ≈ $9M) and cross-checks it with a bottom-up build from outlet economics (≈ $10M).
2. Benchmarks four incumbent competitor archetypes on outlets, ticket size, review scores, and price position.
3. Segments the chain's existing customer base with RFM to show which segments fund the expansion.
4. Models a 12-outlet, 5-year entry case at a 10% discount rate, with upside and downside scenarios and a tornado sensitivity across the five main value drivers.
5. Runs 10,000 Monte Carlo cases over the five drivers: the base case is NPV-positive, but the probability of creating value is only **52%** — which is why the recommendation stages the rollout instead of committing to all 12 outlets on day one.
6. Computes the break-even point for a mature outlet (251 transactions/day vs 340 planned — a 26% margin of safety).
7. Writes the full analysis, led by the recommendation, to `examples/market_entry_report.md`.

## Concepts demonstrated

- Structuring an ambiguous business question into a MECE set of quantitative workstreams.
- Sanity-checking estimates by triangulating top-down and bottom-up approaches.
- Time-value-of-money analysis implemented from first principles (NPV closed form, IRR via bisection, interpolated payback).
- Quantifying uncertainty honestly: three hand-picked scenarios show three outcomes; the Monte Carlo simulation shows the whole NPV distribution and P(NPV > 0), and the recommendation is written off that number.
- Unit economics as a reality check: cost-volume-profit break-even alongside the discounted-cash-flow view.
- Communicating analysis as a decision-ready deliverable, not just numbers.

## Notes

- All data is synthetic or illustrative; no client or proprietary data is used.
- Core library built with `numpy`, `pandas`, and `tabulate` only; charts use `matplotlib` (dev extra).
- CI runs `ruff` and the full test suite on Python 3.10 and 3.12 for every push and pull request.
