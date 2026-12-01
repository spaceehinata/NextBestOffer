"""NextBestOffer Lab: educational banking recommendation demo."""

import json
import sqlite3
from pathlib import Path
from contextlib import closing
import joblib
import pandas as pd
import plotly.express as px
import streamlit as st
from src.generate_data import DB_PATH, CUTOFF
from src.model import load_tables, recommend, MODEL_PATH, REPORT_PATH
from src.experiment import simulate_ab

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="NextBestOffer Lab", page_icon="🎯", layout="wide")
st.markdown("""
<style>
.stApp {background: #f8f7fb;}
[data-testid="stSidebar"] {background: #efebf8;}
h1, h2, h3 {color: #35234c;}
[data-testid="stMetricValue"] {color: #59378a;}
div.stButton button[kind="primary"] {background-color: #6540a0;}
</style>
""", unsafe_allow_html=True)

@st.cache_resource

def get_model():
    return joblib.load(MODEL_PATH)

@st.cache_data

def get_data():
    return load_tables()

@st.cache_data

def get_report():
    return json.loads(REPORT_PATH.read_text(encoding="utf-8"))

st.title("NextBestOffer Lab")
st.caption("Banking personalization and recommender system · Python + SQL + Machine Learning")
st.warning("DEMO ONLY: All customer records and responses are **synthetic**. Nothing here represents a real bank's customers, products, performance, or eligibility policy.", icon="🧪")

if not DB_PATH.exists() or not MODEL_PATH.exists() or not REPORT_PATH.exists():
    st.error("Project data or model not found. Run `python -m src.generate_data` and `python train.py`, or use RUN_WINDOWS.bat.")
    st.stop()

customers, products, offers, holdings = get_data()
report = get_report()
model = get_model()

page = st.sidebar.radio("Explore", ["Executive overview", "Customer recommender", "Model evaluation", "SQL analytics", "A/B simulation", "AI analyst prompt"])
st.sidebar.divider()
st.sidebar.caption("Train cutoff: " + report["cutoff_date"])
st.sidebar.caption("Synthetic project / not a financial recommendation tool")

if page == "Executive overview":
    st.subheader("Business question")
    st.write("Which eligible product should be recommended to each customer to increase *predicted offer acceptance* without promoting products they already hold?")
    a,b,c,d = st.columns(4)
    a.metric("Customers", f"{report['customer_count']:,}")
    b.metric("Products", report["product_count"])
    c.metric("Training offers", f"{report['train_events']:,}")
    d.metric("Held-out offers", f"{report['test_events']:,}")
    st.subheader("Recorded offer outcomes by product")
    with closing(sqlite3.connect(DB_PATH)) as conn:
        agg = pd.read_sql_query("""
            SELECT p.product_name, p.category, COUNT(*) AS exposures,
                   ROUND(AVG(o.accepted) * 100, 1) AS observed_acceptance_pct
            FROM offers o JOIN products p ON o.product_id = p.product_id
            GROUP BY p.product_name, p.category ORDER BY observed_acceptance_pct DESC
        """, conn)
    st.plotly_chart(px.bar(agg, x="observed_acceptance_pct", y="product_name", color="category", orientation="h", title="Synthetic offer acceptance rates", labels={"observed_acceptance_pct": "Observed acceptance (%)", "product_name": "Product"}), use_container_width=True)
    st.caption("These are generated offer outcomes, not causal treatment effects or real performance.")
    st.subheader("Workflow")
    st.code("Synthetic customers & products → SQLite offers → time-based holdout → sklearn model → offline evaluation → ranked eligible offers", language="text")

elif page == "Customer recommender":
    st.subheader("Explainable next-best-offer demo")
    st.caption("The UI uses the model trained before the cutoff, and excludes only products held or accepted **before** the cutoff.")
    example_ids = customers["customer_id"].iloc[:].tolist()
    selected = st.selectbox("Choose a synthetic customer", example_ids, index=8)
    record = customers.loc[customers["customer_id"] == selected].iloc[0]
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Segment", record["segment"])
    col2.metric("Monthly income", f"{record['monthly_income_gel']:,.0f} GEL")
    col3.metric("App visits / 30d", int(record["digital_sessions_30d"]))
    col4.metric("Savings / month", f"{record['monthly_savings_gel']:,.0f} GEL")
    st.write("Risk band (synthetic):", record["risk_band"])
    top_k = st.slider("Number of recommendations", 1, 7, 3)
    goal = st.radio("Ranking objective", ["Highest predicted response", "Highest illustrative expected value index"], horizontal=True)
    history = offers[offers["event_date"] < CUTOFF]
    recs = recommend(selected, model, customers, products, history, holdings, top_k=len(products))
    if not recs.empty:
        recs["expected_value_index"] = recs["score"] * recs["margin_index"]
        rank_by = "score" if goal == "Highest predicted response" else "expected_value_index"
        recs = recs.sort_values(rank_by, ascending=False).head(top_k).reset_index(drop=True)
    if recs.empty:
        st.info("No demo-eligible unseen products remain for this customer.")
    else:
        for rank, row in recs.iterrows():
            with st.container(border=True):
                left, right = st.columns([4,1])
                left.markdown(f"**{rank+1}. {row['product_name']}** · {row['category']}")
                left.write(row["description"])
                left.caption("Context (not a model attribution): " + row["why"])
                right.metric("Predicted response", f"{row['score']:.1%}")
                if goal != "Highest predicted response":
                    right.caption(f"Value index: {row['expected_value_index']:.3f}")
        st.download_button("Export customer recommendations (CSV)", recs.to_csv(index=False).encode("utf-8"), file_name=f"recommendations_{selected}.csv", mime="text/csv")
    st.caption("Expected value index = predicted acceptance probability × a **fictional, unitless** product margin index; no real currency or causal impact is implied.")
    with st.expander("Why this is a demonstration, not a lending decision"):
        st.write("Eligibility checks are simplified examples. Real financial product eligibility, risk assessment, regulatory controls, consent, and suitability must be approved by responsible bank teams. Rankings and explanations here are educational only.")

elif page == "Model evaluation":
    st.subheader("Offline evaluation on future logged offers")
    st.write("We train only on exposures before **2026-10-01** and evaluate on later exposures. Both strategies receive the same held-out candidates.")
    l, r = st.columns(2)
    m, b = report["model"], report["baseline"]
    l.metric("Model AUC", f"{m['roc_auc']:.3f}", delta=f"{m['roc_auc']-b['roc_auc']:+.3f} vs baseline")
    r.metric("Model AP", f"{m['average_precision']:.3f}", delta=f"{m['average_precision']-b['average_precision']:+.3f} vs baseline")
    metrics = pd.DataFrame([
        {"Approach": "Logistic ML model", "AUC":m["roc_auc"], "Average Precision":m["average_precision"], "NDCG@3":m["ndcg_at_3"], "HitRate@3":m["hit_rate_at_3"], "Brier (lower is better)":m["brier_score"]},
        {"Approach":"Segment/popularity baseline", "AUC":b["roc_auc"], "Average Precision":b["average_precision"], "NDCG@3":b["ndcg_at_3"], "HitRate@3":b["hit_rate_at_3"], "Brier (lower is better)":b["brier_score"]},
    ])
    st.dataframe(metrics.style.format({k:"{:.3f}" for k in metrics.columns if k != "Approach"}), use_container_width=True, hide_index=True)
    st.subheader("Prediction checks by customer segment")
    seg = pd.DataFrame(report["segments"])
    chart = seg.melt(id_vars="segment", value_vars=["observed_acceptance_rate","average_predicted_probability"], var_name="metric", value_name="rate")
    st.plotly_chart(px.bar(chart, x="segment", y="rate", color="metric", barmode="group", title="Observed vs predicted (illustrative segment calibration)"), use_container_width=True)
    st.caption("This is a diagnostic, not a formal fairness audit. No protected-group fairness claims are made.")
    with st.expander("Inspect model coefficients (associations, not causal explanations)"):
        terms = model.named_steps["preprocessing"].get_feature_names_out()
        coefs = model.named_steps["model"].coef_[0]
        coefficient_df = pd.DataFrame({"feature": terms, "coefficient": coefs}).sort_values("coefficient", ascending=False)
        st.dataframe(coefficient_df.head(15).round(3), use_container_width=True, hide_index=True)
        st.caption("Numeric features are standardized and categorical features are one-hot encoded. Coefficients are not per-customer SHAP attributions.")
    with st.expander("Important evaluation caveats"):
        st.write("Top-K is measured over *logged held-out offers only*, not all products; unoffered products have unknown outcomes. AUC measures discrimination, not business lift. Actual incremental profit needs consent-aware online A/B tests, cost assumptions, eligibility rules and monitoring for selection/exposure bias. A fixed cutoff prevents temporal leakage, but other dataset biases may remain.")
    st.download_button("Download evaluation report", REPORT_PATH.read_bytes(), file_name="metrics.json", mime="application/json")

elif page == "SQL analytics":
    st.subheader("Read-only SQL analysis")
    query_choices = {
        "Acceptance by segment": """SELECT c.segment, COUNT(*) AS offers, ROUND(AVG(o.accepted)*100,2) AS acceptance_pct
FROM offers o JOIN customers c USING(customer_id)
GROUP BY c.segment ORDER BY acceptance_pct DESC""",
        "Products by acceptance": """SELECT p.product_name, COUNT(*) AS offers, SUM(o.accepted) AS accepted,
ROUND(AVG(o.accepted)*100,2) AS acceptance_pct
FROM offers o JOIN products p USING(product_id)
GROUP BY p.product_name ORDER BY acceptance_pct DESC""",
        "Train vs held-out date": """SELECT CASE WHEN event_date < '2026-10-01' THEN 'train' ELSE 'holdout' END AS dataset,
COUNT(*) AS offers, ROUND(AVG(accepted)*100,2) AS acceptance_pct
FROM offers GROUP BY dataset""",
        "High activity segments": """SELECT segment, COUNT(*) AS customers,
ROUND(AVG(monthly_income_gel),0) AS avg_income_gel,
ROUND(AVG(digital_sessions_30d),1) AS avg_sessions
FROM customers GROUP BY segment ORDER BY avg_sessions DESC""",
    }
    choice = st.selectbox("Example query", list(query_choices))
    query = st.text_area("SQL (editable; read-only)", query_choices[choice], height=180)
    if st.button("Run SQL", type="primary"):
        try:
            if not query.lstrip().lower().startswith(("select", "with")):
                raise ValueError("Only SELECT and WITH queries are allowed.")
            con = sqlite3.connect(f"file:{DB_PATH.resolve().as_posix()}?mode=ro", uri=True)
            con.execute("PRAGMA query_only=ON")
            con.set_progress_handler(lambda: 1, 1000000)
            try:
                cursor = con.execute(query)
                rows = cursor.fetchmany(201)
                headers = [col[0] for col in cursor.description]
            finally:
                con.close()
            st.dataframe(pd.DataFrame(rows[:200], columns=headers), use_container_width=True, hide_index=True)
            if len(rows) > 200:
                st.info("Showing first 200 rows.")
        except (sqlite3.Error, ValueError) as e:
            st.error(f"SQL error: {e}")
    st.caption("Tables: customers, products, offers, holdings. Queries cannot modify the SQLite database.")

elif page == "A/B simulation":
    st.subheader("Randomized A/B test — statistical simulation")
    st.warning("This is a fresh simulated experiment with a deliberately chosen effect. It does NOT test the trained recommender or establish real-world financial impact.")
    p1, p2, p3 = st.columns(3)
    n_arm = p1.slider("Customers per arm", min_value=300, max_value=8000, value=1800, step=100)
    base_rate = p2.slider("Assumed control response (%)", min_value=5, max_value=50, value=20) / 100
    lift = p3.slider("Assumed relative effect (%)", min_value=-20, max_value=40, value=10) / 100
    seed = st.number_input("Random seed", value=25, min_value=1, max_value=999999)
    result = simulate_ab(n_arm, base_rate, lift, int(seed))
    x1,x2,x3,x4 = st.columns(4)
    x1.metric("Control response", f"{result['observed_control']:.1%}")
    x2.metric("Treatment response", f"{result['observed_treatment']:.1%}")
    x3.metric("Observed difference", f"{result['absolute_difference']*100:+.2f} pp")
    x4.metric("Two-sided p-value", f"{result['two_sided_p_value']:.4f}")
    st.write(f"95% confidence interval for the **absolute** response difference: **[{result['ci_lower']*100:.2f}, {result['ci_upper']*100:.2f}] percentage points**.")
    chart = pd.DataFrame({"arm": ["Control", "Treatment"], "rate": [result["observed_control"], result["observed_treatment"]]})
    st.plotly_chart(px.bar(chart, x="arm", y="rate", text=chart["rate"].map(lambda x: f"{x:.1%}"), range_y=[0, max(chart["rate"]) * 1.3], title="Simulated randomized outcomes"), use_container_width=True)
    st.caption("For teaching: normal-approximation 95% interval and two-proportion z-test. Results vary with random sampling. P<0.05 alone is not a production go/no-go criterion; power, effect size, customer outcomes and guardrails matter.")

elif page == "AI analyst prompt":
    st.subheader("AI-assisted analytics with human review")
    st.write("This page prepares a bounded analytics prompt that can be copied into an AI assistant, **without sharing real customer data**.")
    objective = st.selectbox("Task", ["Explain model vs baseline", "Propose an A/B test", "Investigate segment differences", "Design a recurring data quality agent"])
    task_map = {
        "Explain model vs baseline": "Compare ML and segment/popularity baseline; discuss relevance and limitations.",
        "Propose an A/B test": "Design a randomized, consent-aware online experiment for next-best-offer ranking and specify guardrail metrics.",
        "Investigate segment differences": "Find possible reasons observed and predicted outcomes differ across simulated segments; avoid causal or fairness claims without evidence.",
        "Design a recurring data quality agent": "Propose checks for nulls, duplicates, drift, accepted>exposed errors, data freshness, and safe escalation; do not modify source data automatically.",
    }
    summary = {"cutoff":report["cutoff_date"], "train_offers":report["train_events"], "test_offers":report["test_events"], "model_metrics":report["model"], "baseline_metrics":report["baseline"]}
    prompt = f"""ROLE: You are a senior banking analytics reviewer.\nCONTEXT: This is a synthetic demonstration, not bank customer data.\nTASK: {task_map[objective]}\nEVIDENCE: {json.dumps(summary, indent=2)}\nGUARDRAILS:\n- Never invent causal lift, production readiness, or bank policy.\n- Separate measured results, assumptions and recommendations.\n- Explain time-split limitations and exposure bias.\n- Never request personal customer identifiers or sensitive data.\nOUTPUT: Executive summary (100 words), metrics interpretation, 3 specific risks, 3 next steps, one clarifying question."""
    st.code(prompt, language="text")
    st.download_button("Download reusable AI prompt", prompt, file_name="analyst_prompt.txt", mime="text/plain")
    st.caption("This tool generates a prompt, not an AI response. Any assistant output must be checked before use.")

