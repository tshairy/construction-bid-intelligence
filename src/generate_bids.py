"""Generate a synthetic construction bid history that behaves like a real contractor's.

Built-in patterns the dashboard is designed to surface:
  - win rates differ by market and project type
  - margin erodes with each estimate revision
  - a share of open bids sits in the same stage for months

Usage: python src/generate_bids.py --bids 1500 --seed 7
"""
from __future__ import annotations

import argparse
import random
from datetime import date, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

OUT = Path(__file__).resolve().parents[1] / "data" / "bids.csv"

MARKETS = {  # market: (base win-rate lift, typical value multiplier)
    "Tampa": (0.10, 1.0), "Orlando": (0.04, 1.1), "Jacksonville": (-0.02, 0.9),
    "Miami": (-0.08, 1.5), "Sarasota": (0.06, 0.8), "Atlanta": (-0.12, 1.3),
}
TYPES = {  # project type: (win-rate lift, median value $)
    "Healthcare": (0.05, 6_500_000), "Education": (0.08, 4_000_000), "Multifamily": (-0.03, 9_000_000),
    "Retail": (0.02, 1_800_000), "Industrial": (0.00, 5_500_000), "Office": (-0.06, 7_000_000),
}
CLIENTS = ["Public", "Repeat private", "New private"]
STAGES = ["Qualifying", "Estimating", "Submitted", "Negotiating"]


def sigmoid(x: float) -> float:
    return 1 / (1 + np.exp(-x))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--bids", type=int, default=1500)
    ap.add_argument("--seed", type=int, default=7)
    args = ap.parse_args()
    rng = random.Random(args.seed)
    nrng = np.random.default_rng(args.seed)
    today = date(2026, 11, 30)

    rows = []
    for i in range(args.bids):
        market = rng.choice(list(MARKETS))
        ptype = rng.choice(list(TYPES))
        client = rng.choices(CLIENTS, [3, 4, 3])[0]
        m_lift, m_mult = MARKETS[market]
        t_lift, t_value = TYPES[ptype]
        value = round(float(nrng.lognormal(np.log(t_value * m_mult), 0.45)), -3)
        competitors = rng.randint(2, 9)
        revisions = min(int(nrng.poisson(1.6)), 6)
        first_margin = round(rng.uniform(0.10, 0.155), 4)
        final_margin = round(max(first_margin - revisions * rng.uniform(0.012, 0.022), -0.02), 4)
        days_to_due = rng.randint(7, 60)
        submitted = today - timedelta(days=rng.randint(0, 900))

        logit = (-0.6 + 2.2 * (m_lift + t_lift) + (0.55 if client == "Repeat private" else 0)
                 - 0.16 * competitors - 6.0 * (final_margin - 0.06) + 0.012 * days_to_due)
        p_win = float(sigmoid(logit))

        is_open = submitted > today - timedelta(days=150) and rng.random() < 0.55
        if is_open:
            status = "Open"
            stage = rng.choice(STAGES)
            stalled = rng.random() < 0.3
            days_in_stage = rng.randint(95, 220) if stalled else rng.randint(3, 60)
        else:
            status = "Won" if rng.random() < p_win else "Lost"
            stage, days_in_stage = "Closed", None

        rows.append({
            "bid_id": f"B{i:05d}", "market": market, "project_type": ptype, "client_type": client,
            "bid_value_usd": value, "competitors": competitors, "revisions": revisions,
            "first_estimate_margin": first_margin, "final_margin": final_margin,
            "days_to_due": days_to_due, "submitted_date": submitted.isoformat(),
            "status": status, "stage": stage, "days_in_stage": days_in_stage,
        })

    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(rows).to_csv(OUT, index=False)
    print(f"wrote {len(rows):,} bids to {OUT}")


if __name__ == "__main__":
    main()
