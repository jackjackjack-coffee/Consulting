import pandas as pd
import pytest

from consulting_toolkit.segmentation import rfm_table, score_rfm, segment_summary


@pytest.fixture
def transactions():
    return pd.DataFrame(
        {
            "customer_id": [1, 1, 1, 2, 3, 3],
            "order_date": [
                "2026-06-01",
                "2026-06-15",
                "2026-06-28",
                "2025-09-10",
                "2026-01-05",
                "2026-03-20",
            ],
            "order_value": [40.0, 55.0, 60.0, 20.0, 30.0, 35.0],
        }
    )


def test_rfm_table_aggregates_correctly(transactions):
    rfm = rfm_table(transactions, as_of="2026-07-01")
    assert rfm.loc[1, "recency_days"] == 3
    assert rfm.loc[1, "frequency"] == 3
    assert rfm.loc[1, "monetary"] == pytest.approx(155.0)
    assert rfm.loc[2, "frequency"] == 1


def test_rfm_table_requires_columns():
    with pytest.raises(ValueError):
        rfm_table(pd.DataFrame({"customer_id": [1]}))


def test_scoring_and_segments():
    # 50 customers spread across activity levels so quantile bins are stable.
    rows = []
    for cid in range(50):
        rows.append(
            {
                "customer_id": cid,
                "order_date": pd.Timestamp("2026-06-30") - pd.Timedelta(days=cid * 7),
                "order_value": 10.0 + cid,
            }
        )
    rfm = rfm_table(pd.DataFrame(rows), as_of="2026-07-01")
    scored = score_rfm(rfm)

    for col in ("r_score", "f_score", "m_score"):
        assert scored[col].between(1, 5).all()
    assert scored["segment"].notna().all()

    # Most recent buyer must have the top recency score.
    assert scored.loc[0, "r_score"] == 5


def test_segment_summary_revenue_share_sums_to_one():
    rows = [
        {"customer_id": cid, "order_date": "2026-06-01", "order_value": 25.0}
        for cid in range(20)
    ]
    scored = score_rfm(rfm_table(pd.DataFrame(rows), as_of="2026-07-01"))
    summary = segment_summary(scored)
    assert summary["revenue_share"].sum() == pytest.approx(1.0)
    assert summary["customers"].sum() == 20
