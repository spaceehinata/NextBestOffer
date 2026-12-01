"""Build reproducible, entirely synthetic demo tables in SQLite."""

import argparse
from datetime import datetime, timedelta
from pathlib import Path
import sqlite3
from contextlib import closing
import numpy as np
import pandas as pd
from .catalog import PRODUCTS, PRODUCT_COLUMNS, SEGMENTS, is_eligible

ROOT = Path(__file__).resolve().parents[1]
DB_PATH = ROOT / "data" / "banking_demo.sqlite"
CUTOFF = "2026-10-01"


def sigmoid(x):
    return 1.0 / (1.0 + np.exp(-np.clip(x, -30, 30)))


def propensity(c, p, rng):
    product = p["product_id"]
    segment = c["segment"]
    base = {
        "savings_plan": -1.9, "round_up": -1.9, "term_deposit": -2.0,
        "cashback_card": -1.7, "travel_card": -2.2, "bill_autopay": -1.7,
        "budget_coach": -1.8, "premium_bundle": -2.3,
        "installment": -2.2, "personal_loan": -2.6, "family_bundle": -2.3,
    }[product]
    preferences = {
        "Student": {"round_up": .7, "budget_coach": .6, "installment": .35},
        "Young Professional": {"cashback_card": .6, "travel_card": .5, "savings_plan": .4},
        "Family": {"family_bundle": .9, "bill_autopay": .55, "cashback_card": .4},
        "Established": {"term_deposit": .75, "premium_bundle": .7, "travel_card": .35},
        "Retiree": {"term_deposit": .6, "bill_autopay": .55, "savings_plan": .4},
    }
    fit = preferences.get(segment, {}).get(product, 0.0)
    if product in {"savings_plan", "term_deposit", "round_up"}:
        fit += 1.10 * np.log1p(c["monthly_savings_gel"]) / np.log1p(2000)
    if product in {"travel_card", "premium_bundle"}:
        fit += 1.80 * min(c["travel_txn_90d"] / 12, 1)
    if product in {"cashback_card", "installment"}:
        fit += 1.75 * min(c["ecommerce_txn_90d"] / 24, 1)
    if product in {"bill_autopay", "budget_coach", "premium_bundle"}:
        fit += 1.60 * min(c["digital_sessions_30d"] / 35, 1)
    if product in {"personal_loan", "installment"}:
        fit += 1.00 * min(c["monthly_income_gel"] / 7000, 1)
    return float(sigmoid(base + fit + rng.normal(0, .22)))


def make_customers(n, rng):
    segments = rng.choice(SEGMENTS, n, p=[.15, .28, .25, .22, .10])
    customers = []
    for i, seg in enumerate(segments, 1):
        base = {"Student": 950, "Young Professional": 2800, "Family": 3900,
                "Established": 6400, "Retiree": 2250}[seg]
        income = float(np.clip(base * rng.lognormal(0, .45), 400, 16000))
        balance = float(np.clip(income * rng.lognormal(.10, .77), 100, 40000))
        digital = int(rng.poisson({"Student": 33, "Young Professional": 29, "Family": 23, "Established": 19, "Retiree": 11}[seg]))
        travel = int(rng.poisson({"Student": 1.5, "Young Professional": 4, "Family": 2, "Established": 7, "Retiree": 1}[seg]))
        ecom = int(rng.poisson({"Student": 13, "Young Professional": 19, "Family": 18, "Established": 15, "Retiree": 6}[seg]))
        savings = float(np.clip(income * rng.beta(1.5, 6), 10, 4000))
        risk = str(rng.choice(["low", "medium", "high"], p=[.55, .34, .11]))
        customers.append((f"C{i:05d}", str(seg), round(income, 2), round(balance, 2),
                          digital, travel, ecom, round(savings, 2), risk))
    return pd.DataFrame(customers, columns=["customer_id", "segment", "monthly_income_gel", "avg_balance_gel", "digital_sessions_30d", "travel_txn_90d", "ecommerce_txn_90d", "monthly_savings_gel", "risk_band"])


def generate(n_customers=1800, seed=42, db_path=DB_PATH):
    rng = np.random.default_rng(seed)
    customers = make_customers(n_customers, rng)
    products = pd.DataFrame(PRODUCTS, columns=PRODUCT_COLUMNS)
    owns, events = [], []
    for c in customers.to_dict("records"):
        eligible = [p for p in products.to_dict("records") if is_eligible(c, p)]
        rng.shuffle(eligible)
        owned = set()
        if len(eligible) > 6 and rng.random() < .48:
            owned.add(eligible.pop()["product_id"])
        for p in owned:
            owns.append((c["customer_id"], p))
        count = len(eligible)
        n_train = max(3, int(count * .59))
        for j, p in enumerate(eligible):
            if j < n_train:
                when = datetime(2026, 8, 5) + timedelta(days=float(rng.uniform(0, 52)))
            else:
                when = datetime(2026, 10, 5) + timedelta(days=float(rng.uniform(0, 40)))
            accepted = int(rng.random() < propensity(c, p, rng))
            events.append((c["customer_id"], p["product_id"], when.strftime("%Y-%m-%d"), accepted))
    events_df = pd.DataFrame(events, columns=["customer_id", "product_id", "event_date", "accepted"])
    events_df = events_df.sort_values(["event_date", "customer_id", "product_id"]).reset_index(drop=True)
    db_path = Path(db_path)
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with closing(sqlite3.connect(db_path)) as conn:
        conn.executescript("""
        DROP TABLE IF EXISTS offers;
        DROP TABLE IF EXISTS holdings;
        DROP TABLE IF EXISTS products;
        DROP TABLE IF EXISTS customers;
        """)
        customers.to_sql("customers", conn, index=False)
        products.to_sql("products", conn, index=False)
        events_df.to_sql("offers", conn, index=False)
        pd.DataFrame(owns, columns=["customer_id", "product_id"]).to_sql("holdings", conn, index=False)
        conn.executescript("""
        CREATE INDEX offers_by_customer ON offers(customer_id, event_date);
        CREATE INDEX offers_by_product ON offers(product_id);
        CREATE INDEX offers_by_date ON offers(event_date);
        CREATE INDEX holdings_by_customer ON holdings(customer_id);
        """)
        conn.commit()
    return {"customers": len(customers), "offers": len(events_df), "accepted": int(events_df["accepted"].sum()), "database": str(db_path)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--customers", type=int, default=1800)
    parser.add_argument("--seed", type=int, default=42)
    args = parser.parse_args()
    print(generate(args.customers, args.seed))
