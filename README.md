# Consulting Analytics Toolkit

A Python toolkit that reproduces the quantitative core of a strategy-consulting engagement — the analyses behind a market-entry recommendation — and assembles them into a client-style report:

- **Market sizing:** top-down TAM / SAM / SOM funnel with a bottom-up unit-economics cross-check and CAGR projections.
- **Competitor benchmarking:** KPI normalization (handling both "higher is better" and "lower is better" metrics) and weighted composite ranking.
- **Customer segmentation:** RFM (recency / frequency / monetary) scoring with named strategic segments and a revenue-share summary.
- **Business case modeling:** NPV, IRR, and payback period; base / upside / downside scenarios; one-way (tornado) sensitivity analysis of NPV drivers.
- **Report generation:** all outputs rendered into a single markdown deliverable with an executive recommendation up front.

## Project structure

```
consulting_toolkit/
├── market_sizing.py   # TAM/SAM/SOM funnel, bottom-up build, growth projection
├── benchmarking.py    # KPI normalization + weighted competitor ranking
├── segmentation.py    # RFM scoring, segment labels, segment summary
├── scenario.py        # NPV / IRR / payback, scenarios, tornado sensitivity
└── report.py          # markdown report assembly
examples/
└── market_entry_case.py   # end-to-end case: coffee chain entering a 2.4M metro
tests/                 # pytest suite covering every module
```

## Quick start

```bash
pip install -e ".[dev]"

python examples/market_entry_case.py   # writes examples/market_entry_report.md
pytest
```

## The example engagement

A fictional specialty coffee chain is evaluating entry into a metro market of 2.4M people. The script:

1. Sizes the opportunity top-down (population → target visitors → category spend → TAM ≈ $283M → SAM ≈ $156M → SOM ≈ $9M) and cross-checks it with a bottom-up build from outlet economics (≈ $10M).
2. Benchmarks four incumbent competitor archetypes on outlets, ticket size, review scores, and price position.
3. Segments the chain's existing customer base with RFM to show which segments fund the expansion.
4. Models a 12-outlet, 5-year entry case at a 10% discount rate, with upside and downside scenarios and a tornado sensitivity across the five main value drivers.
5. Writes the full analysis, led by the recommendation, to `examples/market_entry_report.md`.

## Concepts demonstrated

- Structuring an ambiguous business question into a MECE set of quantitative workstreams.
- Sanity-checking estimates by triangulating top-down and bottom-up approaches.
- Time-value-of-money analysis implemented from first principles (NPV closed form, IRR via bisection, interpolated payback).
- Communicating analysis as a decision-ready deliverable, not just numbers.

## Notes

- All data is synthetic or illustrative; no client or proprietary data is used.
- Built with `numpy`, `pandas`, and `tabulate` only.
