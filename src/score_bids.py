"""Train a win-probability model on closed bids and score every open bid.

Writes data/open_bids_scored.csv, the file Tableau uses to rank the pipeline.
Usage: python src/score_bids.py
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

DATA = Path(__file__).resolve().parents[1] / "data"
CATEGORICAL = ["market", "project_type", "client_type"]
NUMERIC = ["competitors", "final_margin", "days_to_due", "revisions"]


def main() -> None:
    bids = pd.read_csv(DATA / "bids.csv")
    closed = bids[bids.status != "Open"]
    y = (closed.status == "Won").astype(int)

    model = Pipeline([
        ("prep", ColumnTransformer([
            ("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
            ("num", StandardScaler(), NUMERIC),
        ])),
        ("clf", LogisticRegression(max_iter=1000)),
    ])
    X_train, X_test, y_train, y_test = train_test_split(
        closed[CATEGORICAL + NUMERIC], y, test_size=0.25, random_state=42, stratify=y)
    model.fit(X_train, y_train)
    auc = roc_auc_score(y_test, model.predict_proba(X_test)[:, 1])
    print(f"closed bids: {len(closed):,}  win rate: {y.mean():.1%}  holdout ROC AUC: {auc:.3f}")

    model.fit(closed[CATEGORICAL + NUMERIC], y)  # refit on all closed bids before scoring
    open_bids = bids[bids.status == "Open"].copy()
    open_bids["win_probability"] = model.predict_proba(open_bids[CATEGORICAL + NUMERIC])[:, 1].round(3)
    open_bids["expected_value_usd"] = (open_bids.win_probability * open_bids.bid_value_usd).round(-3)
    open_bids["stalled"] = open_bids.days_in_stage >= 90
    open_bids.sort_values("expected_value_usd", ascending=False).to_csv(DATA / "open_bids_scored.csv", index=False)
    print(f"scored {len(open_bids):,} open bids -> data/open_bids_scored.csv")


if __name__ == "__main__":
    main()
