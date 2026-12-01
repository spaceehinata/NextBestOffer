"""Train a next-best-offer response ranker on logged synthetic exposures."""

import json
import sqlite3
from contextlib import closing
from pathlib import Path
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import average_precision_score, brier_score_loss, roc_auc_score, log_loss, ndcg_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from .generate_data import DB_PATH, CUTOFF
from .catalog import is_eligible

ROOT = Path(__file__).resolve().parents[1]
MODEL_PATH = ROOT / "models" / "next_best_offer.joblib"
REPORT_PATH = ROOT / "reports" / "metrics.json"
NUMERIC = ["monthly_income_gel", "avg_balance_gel", "digital_sessions_30d", "travel_txn_90d", "ecommerce_txn_90d", "monthly_savings_gel", "savings_fit", "travel_fit", "ecommerce_fit", "digital_fit", "income_fit"]
CATEGORICAL = ["segment", "risk_band", "product_id", "segment_product", "category"]


def load_tables(db_path=DB_PATH):
    with closing(sqlite3.connect(db_path)) as conn:
        customers = pd.read_sql_query("SELECT * FROM customers", conn)
        products = pd.read_sql_query("SELECT * FROM products", conn)
        offers = pd.read_sql_query("SELECT * FROM offers", conn)
        holdings = pd.read_sql_query("SELECT * FROM holdings", conn)
    return customers, products, offers, holdings


def join_offers(customers, products, offers):
    return offers.merge(customers, on="customer_id", validate="many_to_one").merge(products, on="product_id", validate="many_to_one")


def features(frame):
    f = frame.copy()
    f["segment_product"] = f["segment"].astype(str) + "::" + f["product_id"].astype(str)
    p = f["product_id"]
    f["savings_fit"] = f["monthly_savings_gel"] / 1000 * p.isin(["savings_plan", "term_deposit", "round_up"])
    f["travel_fit"] = f["travel_txn_90d"] / 10 * p.isin(["travel_card", "premium_bundle"])
    f["ecommerce_fit"] = f["ecommerce_txn_90d"] / 20 * p.isin(["cashback_card", "installment"])
    f["digital_fit"] = f["digital_sessions_30d"] / 30 * p.isin(["bill_autopay", "budget_coach", "premium_bundle"])
    f["income_fit"] = f["monthly_income_gel"] / 4000 * p.isin(["personal_loan", "installment"])
    return f[NUMERIC + CATEGORICAL]


def pipeline():
    preprocessing = ColumnTransformer([
        ("continuous", StandardScaler(), NUMERIC),
        ("categorical", OneHotEncoder(handle_unknown="ignore"), CATEGORICAL),
    ])
    return Pipeline([
        ("preprocessing", preprocessing),
        ("model", LogisticRegression(max_iter=700, random_state=42)),
    ])


def segment_popularity(train, test):
    """Smoothed acceptance-rate baseline fitted only on historical offers."""
    rates = train.groupby(["segment", "product_id"])["accepted"].agg(["sum", "count"])
    global_product = train.groupby("product_id")["accepted"].agg(["sum", "count"])
    prior = float(train["accepted"].mean())
    product_rates = (global_product["sum"] + 10 * prior) / (global_product["count"] + 10)
    result = []
    for s, p in zip(test["segment"], test["product_id"]):
        if (s, p) in rates.index:
            total = rates.loc[(s, p)]
            r = (total["sum"] + 12 * product_rates.loc[p]) / (total["count"] + 12)
        else:
            r = product_rates.get(p, prior)
        result.append(float(r))
    return np.asarray(result)


def ranking_metrics(df, probabilities, k=3):
    ranked = df[["customer_id", "accepted"]].copy()
    ranked["score"] = np.asarray(probabilities)
    hits, ndcgs, recalls, customers = [], [], [], 0
    for _, subset in ranked.groupby("customer_id"):
        truth = subset["accepted"].to_numpy()
        if int(truth.sum()) == 0:
            continue
        customers += 1
        top = subset.sort_values("score", ascending=False).head(k)
        chosen = top["accepted"].to_numpy()
        hits.append(float(chosen.sum() > 0))
        recalls.append(float(chosen.sum() / truth.sum()))
        ndcgs.append(float(ndcg_score([truth], [subset["score"].to_numpy()], k=min(k, len(subset))) if len(subset) > 1 else 1.0))
    return {f"hit_rate_at_{k}": float(np.mean(hits)) if hits else None,
            f"recall_at_{k}": float(np.mean(recalls)) if recalls else None,
            f"ndcg_at_{k}": float(np.mean(ndcgs)) if ndcgs else None,
            "users_with_positive_holdout": customers,
            "evaluated_customers_total": int(ranked["customer_id"].nunique())}


def classification_metrics(y, prob):
    return {"roc_auc": float(roc_auc_score(y, prob)),
            "average_precision": float(average_precision_score(y, prob)),
            "brier_score": float(brier_score_loss(y, prob)),
            "log_loss": float(log_loss(y, prob, labels=[0, 1]))}


def evaluate_by_segment(test, model_scores):
    work = test[["segment", "accepted"]].copy()
    work["score"] = model_scores
    result = []
    for segment, data in work.groupby("segment"):
        result.append({"segment": str(segment), "sample_size": int(len(data)),
                       "observed_acceptance_rate": round(float(data["accepted"].mean()), 4),
                       "average_predicted_probability": round(float(data["score"].mean()), 4)})
    return result


def train_model(db_path=DB_PATH, model_path=MODEL_PATH, report_path=REPORT_PATH):
    customers, products, offers, holdings = load_tables(db_path)
    data = join_offers(customers, products, offers)
    train = data[data["event_date"] < CUTOFF].copy()
    test = data[data["event_date"] >= CUTOFF].copy()
    if train.empty or test.empty or train["accepted"].nunique() != 2:
        raise ValueError("Not enough valid train and test offers")
    estimator = pipeline()
    estimator.fit(features(train), train["accepted"])
    prob = estimator.predict_proba(features(test))[:, 1]
    baseline = segment_popularity(train, test)
    y = test["accepted"].to_numpy()
    report = {
        "data_label": "100% SYNTHETIC DEMO DATA — NOT BANK DATA",
        "cutoff_date": CUTOFF,
        "train_events": int(len(train)), "test_events": int(len(test)),
        "train_acceptance_rate": round(float(train["accepted"].mean()), 5),
        "test_acceptance_rate": round(float(test["accepted"].mean()), 5),
        "customer_count": len(customers), "product_count": len(products),
        "model": {**classification_metrics(y, prob), **ranking_metrics(test, prob)},
        "baseline": {**classification_metrics(y, baseline), **ranking_metrics(test, baseline)},
        "segments": evaluate_by_segment(test, prob),
        "methodology": "Fixed global time holdout: historical offers before cutoff for training, later logged exposures for evaluation. Top-K is measured only over held-out logged offers; no counterfactual or causal uplift claim.",
        "compliance": "All records are generated; product filters are illustrative and NOT real lending/eligibility decisions.",
    }
    model_path = Path(model_path)
    report_path = Path(report_path)
    model_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(estimator, model_path)
    report_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    return report


def recommend(customer_id, model, customers, products, offers, holdings, top_k=5):
    matches = customers[customers["customer_id"] == customer_id]
    if matches.empty:
        raise ValueError(f"Unknown customer: {customer_id}")
    customer = matches.iloc[0].to_dict()
    existing = set(holdings.loc[holdings["customer_id"] == customer_id, "product_id"].tolist())
    existing |= set(offers.loc[(offers["customer_id"] == customer_id) & (offers["accepted"] == 1), "product_id"].tolist())
    eligible_products = [p for p in products.to_dict("records") if p["product_id"] not in existing and is_eligible(customer, p)]
    if not eligible_products:
        return pd.DataFrame(columns=["product_name", "category", "score", "description", "why"]) 
    candidates = pd.DataFrame(eligible_products)
    for col in customers.columns:
        if col != "customer_id":
            candidates[col] = customer[col]
    candidates["customer_id"] = customer_id
    candidates["score"] = model.predict_proba(features(candidates))[:, 1]
    candidates["why"] = candidates.apply(lambda row: explain_fit(customer, row), axis=1)
    return candidates.sort_values("score", ascending=False)[["product_id", "product_name", "category", "description", "score", "why", "margin_index"]].head(top_k).reset_index(drop=True)


def explain_fit(customer, product):
    """Interpretable contextual notes; not a claim of feature attribution or causality."""
    pid = product["product_id"]
    if pid in ["savings_plan", "term_deposit", "round_up"]:
        return "Savings-oriented offer; monthly savings and customer segment are model inputs."
    if pid == "travel_card":
        return "Travel-oriented offer; travel activity is available to the model."
    if pid in ["cashback_card", "installment"]:
        return "Shopping-oriented offer; e-commerce activity is available to the model."
    if pid in ["bill_autopay", "budget_coach", "premium_bundle"]:
        return "Digital-service offer; app activity is available to the model."
    return "Candidate is eligible under demo rules; score estimates response based on historical patterns."
