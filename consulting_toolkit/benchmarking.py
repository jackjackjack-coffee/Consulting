"""Competitor benchmarking: normalize KPIs and produce a weighted ranking."""

import pandas as pd


def normalize_kpis(df: pd.DataFrame, higher_is_better: dict[str, bool]) -> pd.DataFrame:
    """Min-max normalize each KPI column to [0, 1].

    Args:
        df: one row per competitor, one column per KPI (index = competitor name).
        higher_is_better: for each KPI column, whether larger raw values are
            better (True) or worse (False, e.g. price, churn). Worse-is-higher
            KPIs are inverted so 1.0 is always "best".
    """
    missing = set(df.columns) - set(higher_is_better)
    if missing:
        raise ValueError(f"missing direction for KPIs: {sorted(missing)}")

    normalized = pd.DataFrame(index=df.index)
    for col in df.columns:
        lo, hi = df[col].min(), df[col].max()
        if hi == lo:
            normalized[col] = 0.5  # no spread -> neutral score
            continue
        score = (df[col] - lo) / (hi - lo)
        normalized[col] = score if higher_is_better[col] else 1 - score
    return normalized


def weighted_ranking(
    df: pd.DataFrame,
    higher_is_better: dict[str, bool],
    weights: dict[str, float],
) -> pd.DataFrame:
    """Score and rank competitors on weighted, normalized KPIs.

    Returns the input KPIs plus a `composite_score` in [0, 1] and a `rank`
    column (1 = strongest competitor), sorted best-first.
    """
    if set(weights) != set(df.columns):
        raise ValueError("weights must cover exactly the KPI columns")
    total = sum(weights.values())
    if total <= 0:
        raise ValueError("weights must sum to a positive number")

    normalized = normalize_kpis(df, higher_is_better)
    composite = sum(normalized[col] * (w / total) for col, w in weights.items())

    result = df.copy()
    result["composite_score"] = composite
    result["rank"] = composite.rank(ascending=False, method="min").astype(int)
    return result.sort_values("composite_score", ascending=False)
