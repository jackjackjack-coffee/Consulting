"""Generate the README gallery charts into docs/img/.

Inputs mirror examples/market_entry_case.py (same parameters and seeds), so
the charts always tell the same story as the committed report. Requires the
dev extras: pip install -e ".[dev]"

Run from the repository root:
    python scripts/generate_charts.py
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
from matplotlib.patches import PathPatch  # noqa: E402
from matplotlib.path import Path as MplPath  # noqa: E402
from matplotlib.ticker import FuncFormatter  # noqa: E402

from consulting_toolkit.data import simulate_transactions  # noqa: E402
from consulting_toolkit.market_sizing import top_down  # noqa: E402
from consulting_toolkit.scenario import BusinessCase, evaluate_case, sensitivity  # noqa: E402
from consulting_toolkit.segmentation import rfm_table, score_rfm, segment_summary  # noqa: E402
from consulting_toolkit.simulation import simulate_npv, summarize_npv  # noqa: E402

OUT_DIR = Path(__file__).resolve().parent.parent / "docs" / "img"

# Chart chrome (light surface), categorical slots, and the ordinal blue ramp.
SURFACE = "#fcfcfb"
INK = "#0b0b0b"
INK_2 = "#52514e"
MUTED = "#898781"
GRID = "#e1e0d9"
BASELINE = "#c3c2b7"
BLUE, RED = "#2a78d6", "#e34948"
RAMP = ["#6da7ec", "#2a78d6", "#104281"]  # ordinal light -> dark

DISCOUNT_RATE = 0.10
BASE_CASE = BusinessCase(
    initial_investment=6_500_000,
    year1_revenue=6_000_000,
    growth=0.12,
    operating_margin=0.34,
    fixed_costs=650_000,
    horizon_years=5,
)


def setup_style():
    plt.rcParams.update(
        {
            "figure.facecolor": SURFACE,
            "axes.facecolor": SURFACE,
            "savefig.facecolor": SURFACE,
            "savefig.dpi": 200,
            "font.family": "sans-serif",
            "font.size": 10,
            "text.color": INK_2,
            "axes.edgecolor": BASELINE,
            "axes.linewidth": 1.0,
            "axes.labelcolor": MUTED,
            "axes.titlecolor": INK,
            "axes.grid": True,
            "axes.axisbelow": True,
            "grid.color": GRID,
            "grid.linewidth": 0.8,
            "grid.linestyle": "-",
            "xtick.color": MUTED,
            "ytick.color": MUTED,
            "xtick.labelsize": 9,
            "ytick.labelsize": 9,
            "axes.spines.top": False,
            "axes.spines.right": False,
            "axes.spines.left": False,
            "legend.frameon": False,
            "legend.fontsize": 9,
        }
    )


def titled(ax, title, subtitle):
    ax.set_title(title, loc="left", fontweight="bold", fontsize=13, pad=24)
    ax.text(
        0, 1.03, subtitle, transform=ax.transAxes, fontsize=9.5, color=INK_2, va="bottom"
    )


def compact_money(value, _pos=None):
    sign = "-" if value < 0 else ""
    value = abs(value)
    if value >= 1e6:
        text = f"{value / 1e6:.1f}M".replace(".0M", "M")
    elif value >= 1e3:
        text = f"{value / 1e3:.0f}K"
    else:
        text = f"{value:.0f}"
    return f"{sign}${text}"


def px_height(ax, px=22.0):
    """Convert a pixel height to data units (call after limits are final)."""
    inv = ax.transData.inverted()
    return abs(inv.transform((0, px))[1] - inv.transform((0, 0))[1])


def capped_hbar(ax, y, x0, x1, height, color, radius_px=4.0):
    """Horizontal bar with rounded corners at the data end, square at the base.

    Call only after the axes limits are final: the pixel radius is converted
    to data units through the current transform.
    """
    if x1 == x0:
        return
    inv = ax.transData.inverted()
    rx, ry = np.abs(inv.transform((radius_px, radius_px)) - inv.transform((0, 0)))
    rx, ry = min(rx, abs(x1 - x0)), min(ry, height / 2)
    s = 1.0 if x1 > x0 else -1.0
    xr = x1 - s * rx  # where the end-rounding starts
    y0, y1 = y - height / 2, y + height / 2
    k = 0.5523  # quarter-circle bezier constant
    verts = [
        (x0, y0),
        (xr, y0),
        (xr + s * k * rx, y0), (x1, y0 + (1 - k) * ry), (x1, y0 + ry),
        (x1, y1 - ry),
        (x1, y1 - (1 - k) * ry), (xr + s * k * rx, y1), (xr, y1),
        (x0, y1),
        (x0, y0),
    ]
    codes = [
        MplPath.MOVETO, MplPath.LINETO,
        MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
        MplPath.LINETO,
        MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
        MplPath.LINETO, MplPath.CLOSEPOLY,
    ]
    ax.add_patch(
        PathPatch(MplPath(verts, codes), facecolor=color, edgecolor="none", zorder=3)
    )


def save(fig, name):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    path = OUT_DIR / name
    fig.savefig(path, bbox_inches="tight", pad_inches=0.3)
    plt.close(fig)
    print(f"wrote {path.relative_to(OUT_DIR.parent.parent)}")


def chart_tornado():
    base_npv = evaluate_case(BASE_CASE, DISCOUNT_RATE)["npv"]
    swings = {
        "year1_revenue": 0.15,
        "operating_margin": 0.15,
        "growth": 0.50,
        "initial_investment": 0.15,
        "fixed_costs": 0.25,
    }
    labels = {
        "year1_revenue": "Year-1 revenue (±15%)",
        "operating_margin": "Operating margin (±15%)",
        "growth": "Revenue growth (±50%)",
        "initial_investment": "Initial investment (±15%)",
        "fixed_costs": "Fixed costs (±25%)",
    }
    results = sensitivity(BASE_CASE, DISCOUNT_RATE, swings)
    ordered = sorted(results.items(), key=lambda kv: abs(kv[1][1] - kv[1][0]))

    fig, ax = plt.subplots(figsize=(8, 4.4))
    lo_all = min(min(v) for v in results.values())
    hi_all = max(max(v) for v in results.values())
    span = hi_all - lo_all
    ax.set_xlim(lo_all - 0.24 * span, hi_all + 0.24 * span)
    ax.set_ylim(-0.6, len(ordered) - 0.4 + 0.75)

    bar_h = px_height(ax)
    for i, (_, (low, high)) in enumerate(ordered):
        worse, better = min(low, high, base_npv), max(low, high, base_npv)
        capped_hbar(ax, i, base_npv, worse, bar_h, RED)
        capped_hbar(ax, i, base_npv, better, bar_h, BLUE)
        ax.annotate(compact_money(worse), (worse, i), xytext=(-6, 0),
                    textcoords="offset points", ha="right", va="center",
                    fontsize=9, color=INK_2)
        ax.annotate(compact_money(better), (better, i), xytext=(6, 0),
                    textcoords="offset points", ha="left", va="center",
                    fontsize=9, color=INK_2)

    ax.axvline(base_npv, color=INK_2, lw=1.2, zorder=4)
    ax.annotate(f"base NPV {compact_money(base_npv)}", (base_npv, len(ordered) - 0.1),
                xytext=(0, 6), textcoords="offset points", ha="center",
                fontsize=9, color=INK)
    ax.set_yticks(range(len(ordered)), [labels[d] for d, _ in ordered])
    ax.tick_params(axis="y", labelsize=10, labelcolor=INK_2)
    ax.xaxis.set_major_formatter(FuncFormatter(compact_money))
    ax.grid(axis="y", visible=False)
    ax.legend(
        handles=[
            plt.Rectangle((0, 0), 1, 1, color=RED, label="downside swing"),
            plt.Rectangle((0, 0), 1, 1, color=BLUE, label="upside swing"),
        ],
        loc="lower right",
    )
    titled(
        ax, "What moves the answer — NPV sensitivity",
        "One-way swings on each driver, 12-outlet entry case at a 10% discount rate",
    )
    save(fig, "tornado.png")


def chart_market_funnel():
    market = top_down(
        population=2_400_000,
        target_share_of_population=0.38,
        annual_spend_per_customer=310.0,
        serviceable_fraction=0.55,
        obtainable_share=0.06,
    )
    stages = [
        ("TAM", market.tam, "total category spend, 2.4M metro"),
        ("SAM", market.sam, "reachable with an urban footprint (55%)"),
        ("SOM", market.som, "realistic share vs incumbents (6%)"),
    ]

    fig, ax = plt.subplots(figsize=(8, 3.6))
    ax.set_xlim(0, market.tam * 1.16)
    ax.set_ylim(-0.62, 2.62)
    bar_h = px_height(ax)
    for i, ((_, value, note), color) in enumerate(
        zip(reversed(stages), reversed(RAMP), strict=True)
    ):
        capped_hbar(ax, i, 0, value, bar_h, color)
        ax.annotate(compact_money(value), (value, i), xytext=(7, 5),
                    textcoords="offset points", ha="left", va="center",
                    fontsize=10, fontweight="bold", color=INK)
        ax.annotate(note, (value, i), xytext=(7, -7),
                    textcoords="offset points", ha="left", va="center",
                    fontsize=8.5, color=MUTED)

    ax.set_yticks(range(3), [s for s, _, _ in reversed(stages)])
    ax.tick_params(axis="y", labelsize=11, labelcolor=INK_2)
    ax.xaxis.set_major_formatter(FuncFormatter(compact_money))
    ax.grid(axis="y", visible=False)
    titled(
        ax, "Market opportunity — the sizing funnel",
        "Top-down TAM → SAM → SOM; the bottom-up build from outlet economics lands at $10M",
    )
    save(fig, "market_funnel.png")


def chart_npv_distribution():
    npvs = simulate_npv(
        BASE_CASE,
        DISCOUNT_RATE,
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
    summary = summarize_npv(npvs)

    fig, ax = plt.subplots(figsize=(8, 4.4))
    counts, edges = np.histogram(npvs, bins=60)
    centers = (edges[:-1] + edges[1:]) / 2
    colors = [RED if c < 0 else BLUE for c in centers]
    ax.bar(centers, counts, width=(edges[1] - edges[0]) * 0.9, color=colors,
           linewidth=0, alpha=0.9)

    ax.axvline(0, color=INK_2, lw=1.2)
    ax.annotate(
        f"P(NPV > 0) = {summary['prob_value_creating']:.0%}",
        (0.97, 0.86), xycoords="axes fraction", ha="right",
        fontsize=12, fontweight="bold", color=INK,
    )
    ax.annotate(
        f"median {compact_money(summary['p50'])} · "
        f"P5 {compact_money(summary['p5'])} · P95 {compact_money(summary['p95'])}",
        (0.97, 0.79), xycoords="axes fraction", ha="right", fontsize=9.5, color=INK_2,
    )

    ax.xaxis.set_major_formatter(FuncFormatter(compact_money))
    ax.set_xlabel("Net present value")
    ax.set_ylabel("Simulated cases")
    titled(
        ax, "The whole distribution, not three scenarios",
        "10,000 Monte Carlo cases with triangular low/likely/high estimates on five drivers",
    )
    save(fig, "npv_distribution.png")


def chart_segment_revenue():
    segments = segment_summary(score_rfm(rfm_table(simulate_transactions())))
    ordered = segments.sort_values("total_revenue")  # largest ends up on top

    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.set_xlim(0, ordered["total_revenue"].max() * 1.18)
    ax.set_ylim(-0.62, len(ordered) - 0.38)
    bar_h = px_height(ax)
    for i, (_, row) in enumerate(ordered.iterrows()):
        capped_hbar(ax, i, 0, row["total_revenue"], bar_h, BLUE)
        ax.annotate(
            f"{row['revenue_share']:.0%}", (row["total_revenue"], i), xytext=(7, 0),
            textcoords="offset points", ha="left", va="center", fontsize=9.5,
            color=INK_2,
        )

    ax.set_yticks(range(len(ordered)), ordered.index)
    ax.tick_params(axis="y", labelsize=10, labelcolor=INK_2)
    ax.xaxis.set_major_formatter(FuncFormatter(compact_money))
    ax.set_xlabel("12-month revenue (share of total at bar end)")
    ax.grid(axis="y", visible=False)
    titled(
        ax, "Which customers fund the expansion",
        "RFM segmentation of the home-market base — Champions alone carry 41% of revenue",
    )
    save(fig, "segment_revenue.png")


def main():
    setup_style()
    chart_tornado()
    chart_market_funnel()
    chart_npv_distribution()
    chart_segment_revenue()


if __name__ == "__main__":
    main()
