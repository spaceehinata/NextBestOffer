"""Read-only API for the original NextBestOffer ML experiment."""

import json
import re
import sqlite3
from contextlib import closing
from functools import lru_cache
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from src.experiment import simulate_ab
from src.generate_data import CUTOFF, DB_PATH
from src.model import MODEL_PATH, REPORT_PATH, load_tables, recommend

app = FastAPI(title="NextBestOffer Lab API", version="2.0.0", docs_url="/api/docs")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173", "http://localhost:4173"],
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

SQL_EXAMPLES = {
    "acceptance_segment": """SELECT c.segment, COUNT(*) AS offers, ROUND(AVG(o.accepted)*100,2) AS acceptance_pct
FROM offers o JOIN customers c USING(customer_id)
GROUP BY c.segment ORDER BY acceptance_pct DESC""",
    "products": """SELECT p.product_name, COUNT(*) AS offers, SUM(o.accepted) AS accepted,
ROUND(AVG(o.accepted)*100,2) AS acceptance_pct
FROM offers o JOIN products p USING(product_id)
GROUP BY p.product_name ORDER BY acceptance_pct DESC""",
    "train_holdout": """SELECT CASE WHEN event_date < '2026-10-01' THEN 'train' ELSE 'holdout' END AS dataset,
COUNT(*) AS offers, ROUND(AVG(accepted)*100,2) AS acceptance_pct
FROM offers GROUP BY dataset""",
    "activity": """SELECT segment, COUNT(*) AS customers,
ROUND(AVG(monthly_income_gel),0) AS avg_income_gel,
ROUND(AVG(digital_sessions_30d),1) AS avg_sessions
FROM customers GROUP BY segment ORDER BY avg_sessions DESC""",
}


@lru_cache(maxsize=1)
def get_resources():
    if not all(p.exists() for p in [DB_PATH, MODEL_PATH, REPORT_PATH]):
        raise FileNotFoundError("Missing dataset or model. Run python -m src.generate_data and python train.py")
    customers, products, offers, holdings = load_tables()
    model = joblib.load(MODEL_PATH)
    report = json.loads(REPORT_PATH.read_text(encoding="utf-8"))
    return customers, products, offers, holdings, model, report


def records(frame):
    return json.loads(frame.replace({np.nan: None}).to_json(orient="records", date_format="iso"))


def connect_ro():
    conn = sqlite3.connect(f"file:{DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
    conn.execute("PRAGMA query_only=ON")
    return conn


@app.get("/api/health")
def health():
    try:
        get_resources()
        return {"status": "ok", "synthetic": True}
    except Exception as e:
        raise HTTPException(status_code=503, detail=str(e)) from e


@app.get("/api/overview")
def overview():
    customers, products, offers, holdings, model, report = get_resources()
    with closing(connect_ro()) as db:
        by_product = pd.read_sql_query("""SELECT p.product_id, p.product_name, p.category,
          COUNT(*) AS exposures, SUM(o.accepted) AS accepted,
          ROUND(AVG(o.accepted)*100,2) AS acceptance_pct
          FROM offers o JOIN products p ON o.product_id=p.product_id
          GROUP BY p.product_id, p.product_name, p.category ORDER BY acceptance_pct DESC""", db)
        timeline = pd.read_sql_query("""SELECT substr(event_date,1,7) AS period,
           COUNT(*) AS exposures, SUM(accepted) AS accepted,
           ROUND(AVG(accepted)*100,2) AS acceptance_pct
           FROM offers GROUP BY substr(event_date,1,7) ORDER BY period""", db)
        by_segment = pd.read_sql_query("""SELECT c.segment,COUNT(*) AS offers,
           ROUND(AVG(o.accepted)*100,2) AS acceptance_pct
           FROM offers o JOIN customers c ON o.customer_id=c.customer_id
           GROUP BY c.segment ORDER BY acceptance_pct DESC""", db)
    return {"report": report, "products": records(by_product), "timeline": records(timeline),
            "segments": records(by_segment), "total_accepted": int(offers["accepted"].sum())}


@app.get("/api/customers")
def customer_list(search: str = Query("", max_length=70), limit: int = Query(300, ge=1, le=1800)):
    customers = get_resources()[0]
    selection = customers
    if search:
        token = search.casefold()
        selection = customers[customers["customer_id"].str.casefold().str.contains(re.escape(token), regex=True)
                              | customers["segment"].str.casefold().str.contains(re.escape(token), regex=True)]
    return {"customers": records(selection[["customer_id", "segment"]].head(limit)),
            "total": int(len(selection))}


@app.get("/api/customer/{customer_id}")
def customer_recommendations(customer_id: str, top_k: int = Query(3, ge=1, le=7),
                             objective: str = Query("response", pattern="^(response|value)$")):
    customers, products, offers, holdings, model, report = get_resources()
    matching = customers[customers["customer_id"] == customer_id]
    if matching.empty:
        raise HTTPException(404, "Unknown synthetic customer")
    history = offers[offers["event_date"] < CUTOFF]
    scored = recommend(customer_id, model, customers, products, history, holdings, top_k=len(products))
    total_eligible = int(len(scored))
    if not scored.empty:
        scored = scored.copy()
        scored["expected_value_index"] = scored["score"] * scored["margin_index"]
        sort_key = "score" if objective == "response" else "expected_value_index"
        scored = scored.sort_values(sort_key, ascending=False).head(top_k)
    record = matching.iloc[0].to_dict()
    return {"customer": record, "recommendations": records(scored),
            "eligible_count": total_eligible, "requested": top_k, "objective": objective,
            "cutoff": CUTOFF}


@app.get("/api/evaluation")
def evaluation():
    model, report = get_resources()[4:6]
    try:
        transformer = model.named_steps["preprocessing"]
        names = transformer.get_feature_names_out()
        weights = model.named_steps["model"].coef_[0]
        coefficients = [{"feature": str(f), "coefficient": float(w), "magnitude": float(abs(w))}
                        for f, w in zip(names, weights)]
        coefficients.sort(key=lambda item: item["magnitude"], reverse=True)
    except (KeyError, AttributeError):
        coefficients = []
    return {"report": report, "coefficients": coefficients[:18]}


@app.get("/api/sql/examples")
def sql_examples():
    return {"examples": SQL_EXAMPLES, "tables": ["customers", "products", "offers", "holdings"]}


class SQLRequest(BaseModel):
    query: str = Field(min_length=1, max_length=5000)


@app.post("/api/sql/query")
def run_sql(req: SQLRequest):
    statement = req.query.strip()
    if not re.match(r"^(SELECT|WITH)\b", statement, re.I):
        raise HTTPException(400, "Only read-only SELECT or WITH statements are permitted")
    if ";" in statement.rstrip(";"):
        raise HTTPException(400, "Only one SQL statement is allowed")
    with closing(connect_ro()) as db:
        operation_budget = [0]

        def progress():
            operation_budget[0] += 1
            return 1 if operation_budget[0] > 150 else 0

        db.set_progress_handler(progress, 10000)
        try:
            cursor = db.execute(statement)
            if not cursor.description:
                raise HTTPException(400, "Query must return rows")
            columns = [col[0] for col in cursor.description]
            results = cursor.fetchmany(201)
        except sqlite3.Error as e:
            raise HTTPException(400, f"SQL error: {str(e)}") from e
    return {"columns": columns, "rows": [list(row) for row in results[:200]],
            "truncated": len(results) > 200, "row_count": min(200, len(results))}


class ABRequest(BaseModel):
    n_per_arm: int = Field(1800, ge=300, le=8000)
    baseline_rate: float = Field(0.2, ge=0.05, le=0.5)
    relative_lift: float = Field(0.1, ge=-0.2, le=0.4)
    seed: int = Field(25, ge=1, le=999999)


@app.post("/api/experiment")
def experiment(req: ABRequest):
    return simulate_ab(**req.model_dump())


TASKS_KA = {
    "compare": "შეადარე ML მოდელი სეგმენტის/პოპულარობის საბაზისო მეთოდს, განმარტე სხვაობები და შეზღუდვები.",
    "test": "დაგეგმე შემთხვევითი, თანხმობაზე დაფუძნებული ონლაინ A/B ტესტი რეკომენდაციების დასალაგებლად და განსაზღვრე დამცავი მეტრიკები.",
    "segments": "შეისწავლე, რატომ განსხვავდება დაფიქსირებული და პროგნოზირებული პასუხები სინთეზურ სეგმენტებს შორის; ნუ გააკეთებ დაუსაბუთებელ მიზეზობრივ დასკვნებს.",
    "agent": "შეადგინე დაკარგული მნიშვნელობების, დუბლიკატების, მონაცემთა ცვლილების, განახლების დროულობისა და უსაფრთხო შეტყობინებების შემოწმების გეგმა; არ შეცვალო წყარო ავტომატურად.",
}

TASKS = {
    "compare": "Compare ML and segment/popularity baseline; discuss differences and limitations.",
    "test": "Design a randomized, consent-aware online experiment for ranking. Specify guardrail metrics.",
    "segments": "Investigate why observed and predicted outcomes differ across synthetic segments without making causal or fairness claims.",
    "agent": "Propose checks for missing values, duplicates, drift, freshness, and safe escalation; no automatic modification of source data.",
}


@app.get("/api/prompt")
def analyst_prompt(task: str = Query("compare", pattern="^(compare|test|segments|agent)$"),
                   lang: str = Query("en", pattern="^(en|ka)$")):
    report = get_resources()[5]
    context = {"cutoff": report["cutoff_date"], "train_offers": report["train_events"],
               "test_offers": report["test_events"], "model": report["model"], "baseline": report["baseline"]}
    if lang == "ka":
        instructions = ("როლი: საბანკო მონაცემთა ანალიტიკის უფროსი რევიუერი.\n"
                        "კონტექსტი: ყველა მონაცემი სინთეზურია.\n"
                        f"ამოცანა: {TASKS_KA[task]}\n"
                        "შეზღუდვები: არ გამოიგონო მიზეზობრივი ეფექტი, რეალური საბანკო პოლიტიკა ან პროდუქტიულ გარემოში მზადყოფნა. "
                        "განასხვავე ფაქტები და ვარაუდები. არ მოითხოვო მომხმარებლის პირადი მონაცემები.\n"
                        "პასუხი: მოკლე შეჯამება, მეტრიკების ინტერპრეტაცია, 3 რისკი, 3 შემდეგი ნაბიჯი და ერთი შეკითხვა.")
    else:
        instructions = ("ROLE: Senior banking analytics reviewer.\nCONTEXT: All data is synthetic.\n"
                        f"TASK: {TASKS[task]}\n"
                        "GUARDRAILS: Never invent causal lift, live-bank policy or production readiness. "
                        "Separate evidence and assumptions. Do not request personal data.\n"
                        "OUTPUT: Executive summary, metrics, 3 risks, 3 next steps, one question.")
    return {"prompt": f"{instructions}\n\nEVIDENCE:\n{json.dumps(context, indent=2, ensure_ascii=False)}"}
