# NextBestOffer Lab — Banking Recommendation System

A complete, interview-ready **Python + SQL + machine learning** demonstration of a **next-best-product-offer recommender** for retail banking.

> **Privacy and accuracy:** This project uses **100% fictional synthetic records**. It is not associated with or endorsed by Bank of Georgia or any other bank. Its simple eligibility rules are illustrative, **not** real lending or financial product suitability rules. The performance metrics are synthetic; no causal revenue uplift or production readiness is claimed.

## The problem

Banks have multiple products and many possible customer offers. How can an analytics team prioritize relevant offers for each customer, while excluding products a customer already owns and applying approved eligibility constraints?

This demo reproduces a miniature workflow:

```text
Synthetic customer and product profiles
                 ↓
     SQLite offer/exposure logs
                 ↓
  Time-ordered train / test cutoff
                 ↓
  SQL + pandas feature preparation
                 ↓
  sklearn model + popularity baseline
                 ↓
  Offline AUC / AP / NDCG@3 / Hit@3
                 ↓
  Eligibility-filtered recommendations
                 ↓
       Interactive Streamlit UI
```

## Run on Windows (Python 3.11)

1. Download and unzip the whole project to your Desktop.
2. Install [Python](https://www.python.org/downloads/) if needed and enable **Add Python to PATH**.
3. **Double-click `RUN_WINDOWS.bat`**. On first run it creates `.venv`, installs packages, checks demo artifacts, and starts the dashboard in your browser.
4. Visit **http://localhost:8501** if the browser does not open by itself.
5. Keep the terminal open while using the dashboard. Press `Ctrl+C` in the terminal to stop.

If you prefer PowerShell / VS Code, use these commands from the project directory:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m src.generate_data
.\.venv\Scripts\python.exe train.py
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Rebuild the model:** double-click `REBUILD_MODEL.bat`, or run `python train.py` in the active environment. To regenerate fictional customers, run `python -m src.generate_data` first, which intentionally replaces the synthetic demo SQLite database.

## What the dashboard shows

| Page | Why it matters in an interview |
|---|---|
| Executive overview | Product analytics, segment response rates and problem definition |
| Customer recommender | Personalized top offers, constraints and business-value tradeoff |
| Model evaluation | Baseline comparison, predictive quality, ranking quality, caveats |
| SQL analytics | Real SQL joins, aggregates and read-only business questions |
| A/B simulation | Randomized experiment, confidence interval and two-proportion z-test |
| AI analyst prompt | Structured AI prompting with strict evidence and privacy guardrails |

### The model

- **Outcome:** Whether an exposed/eligible product offer was accepted (`accepted=1`) in fictional history.
- **Inputs:** Customer segment, income, balance, digital engagement, savings, purchase/travel activity, risk band and product metadata. Product-category interactions are engineered explicitly.
- **Estimator:** `scikit-learn` preprocessing pipeline (`StandardScaler`, `OneHotEncoder`) followed by `LogisticRegression`.
- **Baseline:** Historically smoothed segment-by-product response rate, using **train-only** data.
- **Time split:** Before `2026-10-01` is training; from that date is held-out evaluation. No test offer outcomes are used in fitting, preprocessing, or baseline rates.
- **Metrics:** ROC-AUC, Average Precision, Brier score, and NDCG@3 / HitRate@3 among observed **held-out exposed** candidates.
- **Business view:** Optional `P(accept) × fictional margin index` rankings, without presenting an unverified monetary uplift.
- **Exclusions:** Offers for products already held/accepted **before the cutoff** are excluded in the recommender view; simplified demo eligibility checks are applied before ranking.

**Limitations:** Real banking requires secure enterprise data, consent management, product policy, suitability checks, stronger temporal feature snapshots, unbiased exposure logging, A/B experimentation, stability monitoring, and audit/legal review. This model does **not** provide real credit/loan decisions.

## Project structure

```text
nextbestoffer_lab/
├── app.py                 # Streamlit dashboard
├── train.py               # End-to-end model training + evaluation
├── optional_spark.py      # Optional PySpark aggregation exercise
├── RUN_WINDOWS.bat        # Installs / launches locally
├── REBUILD_MODEL.bat
├── requirements.txt
├── src/
│   ├── catalog.py         # Fictional product catalogue / eligibility demo
│   ├── generate_data.py   # Synthetic event-generation pipeline
│   ├── model.py           # Features, model, baseline and ranking metrics
│   ├── data_quality.py    # Data integrity checks
│   └── experiment.py      # A/B statistical simulation
├── tests/
│   ├── test_pipeline.py
│   └── test_experiment.py
├── .streamlit/            # Dashboard theme
├── data/                  # Generated demo database
├── models/                # Trained model
├── reports/               # Evaluation metrics JSON
├── DATA_DICTIONARY.md
└── OPTIONAL_SPARK.md
```

## Validate the work

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe -m src.data_quality
.\.venv\Scripts\python.exe train.py
```

Tests check chronology, label exclusion from features, successful training, recommendation eligibility/exclusions, and ranking metric behavior.

## Optional Spark demo

See [OPTIONAL_SPARK.md](OPTIONAL_SPARK.md). PySpark is **not required** to run the dashboard. You can demonstrate an equivalent aggregate in local Spark if Java is available.


## Sources / methodology references

- [scikit-learn pipelines and preprocessing](https://scikit-learn.org/stable/getting_started.html)
- [Streamlit installation and app execution](https://docs.streamlit.io/get-started/installation)
- [Offline recommendation evaluation limitations](https://doi.org/10.1002/aaai.12051)

## License

Demo/educational use only. No private datasets are bundled.
