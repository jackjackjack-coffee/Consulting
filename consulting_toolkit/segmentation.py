"""RFM customer segmentation (recency / frequency / monetary).

A transparent, widely used segmentation for retail and consumer businesses:
each customer is scored 1-5 on how recently they bought, how often, and how
much they spend, then mapped to named strategic segments.
"""

import pandas as pd

REQUIRED_COLUMNS = ["customer_id", "order_date", "order_value"]


def rfm_table(transactions: pd.DataFrame, as_of=None) -> pd.DataFrame:
    """Aggregate a transaction log into per-customer R, F, M values.

    Args:
        transactions: columns customer_id, order_date (datetime-like),
            order_value (numeric).
        as_of: reference date for recency; defaults to the day after the
            last transaction in the data.
    """
    missing = set(REQUIRED_COLUMNS) - set(transactions.columns)
    if missing:
        raise ValueError(f"transactions missing columns: {sorted(missing)}")

    tx = transactions.copy()
    tx["order_date"] = pd.to_datetime(tx["order_date"])
    if as_of is None:
        as_of = tx["order_date"].max() + pd.Timedelta(days=1)
    as_of = pd.to_datetime(as_of)

    rfm = tx.groupby("customer_id").agg(
        recency_days=("order_date", lambda d: (as_of - d.max()).days),
        frequency=("order_date", "count"),
        monetary=("order_value", "sum"),
    )
    return rfm


def score_rfm(rfm: pd.DataFrame, n_bins: int = 5) -> pd.DataFrame:
    """Add 1..n_bins quantile scores (5 = best) and a named segment."""

    def quantile_score(series: pd.Series, higher_is_better: bool) -> pd.Series:
        # rank first so ties/duplicate edges don't break qcut
        ranks = series.rank(method="first")
        score = pd.qcut(ranks, n_bins, labels=False) + 1
        return score if higher_is_better else n_bins + 1 - score

    scored = rfm.copy()
    scored["r_score"] = quantile_score(scored["recency_days"], higher_is_better=False)
    scored["f_score"] = quantile_score(scored["frequency"], higher_is_better=True)
    scored["m_score"] = quantile_score(scored["monetary"], higher_is_better=True)
    scored["segment"] = [
        _label(r, f, m)
        for r, f, m in zip(
            scored["r_score"], scored["f_score"], scored["m_score"], strict=True
        )
    ]
    return scored


def _label(r: int, f: int, m: int) -> str:
    value = (f + m) / 2
    if r >= 4 and value >= 4:
        return "Champions"
    if r >= 4 and value >= 2.5:
        return "Loyal / Growing"
    if r >= 4:
        return "New Customers"
    if r >= 2.5 and value >= 4:
        return "Need Attention"
    if r >= 2.5:
        return "Casual Buyers"
    if value >= 4:
        return "At Risk (High Value)"
    return "Hibernating"


def segment_summary(scored: pd.DataFrame) -> pd.DataFrame:
    """Per-segment customer counts, revenue, and revenue share."""
    summary = scored.groupby("segment").agg(
        customers=("segment", "size"),
        avg_recency_days=("recency_days", "mean"),
        avg_frequency=("frequency", "mean"),
        total_revenue=("monetary", "sum"),
    )
    summary["revenue_share"] = summary["total_revenue"] / summary["total_revenue"].sum()
    return summary.sort_values("total_revenue", ascending=False).round(
        {"avg_recency_days": 1, "avg_frequency": 2, "revenue_share": 3}
    )
