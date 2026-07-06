"""Synthetic data generators for the example engagement.

Keeps the demos and charts reproducible end to end without any client or
proprietary data.
"""

import numpy as np
import pandas as pd


def simulate_transactions(n_customers: int = 3000, seed: int = 11) -> pd.DataFrame:
    """Synthetic 12-month transaction log for a retail customer base.

    Customer order counts follow a Poisson-Gamma mix (a few heavy buyers,
    a long casual tail) and spend levels are lognormal, so the resulting
    RFM segmentation shows realistic revenue concentration.
    """
    rng = np.random.default_rng(seed)
    rows = []
    start = pd.Timestamp("2025-07-01")
    for customer_id in range(n_customers):
        n_orders = rng.poisson(rng.gamma(2.0, 3.0)) + 1
        days = rng.integers(0, 365, size=n_orders)
        spend_level = rng.lognormal(2.0, 0.4)
        for day in days:
            rows.append(
                {
                    "customer_id": customer_id,
                    "order_date": start + pd.Timedelta(days=int(day)),
                    "order_value": round(spend_level * rng.uniform(0.7, 1.3), 2),
                }
            )
    return pd.DataFrame(rows)
