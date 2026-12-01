# NextBestOffer Lab — React Studio v2

A new **React + Vite** interface for the same synthetic-data machine learning demonstration. The original SQLite database, `src/` feature engineering, trained scikit-learn pipeline, `train.py` and evaluation report are preserved. The original Streamlit `app.py` is also retained as an optional legacy view.

## Requirements

- Windows 10/11, **Python 3.11** and **Node.js LTS** (which includes npm)
- Internet connection for the **first** `npm install` and Python dependency installation

## One-click Windows startup

1. Extract the entire ZIP (do not run from inside the compressed archive).
2. Open the extracted `NextBestOffer_React_Pro` folder in VS Code (**File → Open Folder**).
3. Double-click `START_REACT_WINDOWS.bat` or run `./START_REACT_WINDOWS.bat` from the terminal.
4. Open `http://127.0.0.1:5173`.

Two terminal windows will remain open while the app is running. Close them to stop the servers.

## Manual startup

Use **two terminals** in the project root:

Terminal 1:

```powershell
py -m pip install -r requirements-api.txt
py -m uvicorn api:app --host 127.0.0.1 --port 8000
```

Terminal 2:

```powershell
cd frontend
npm install
npm run dev
```

Then open `http://127.0.0.1:5173`. Python remains the backend; React is the presentation layer. API documentation: `http://127.0.0.1:8000/api/docs`.

## Features

- 6 redesigned views: Overview, Recommender, Model Evaluation, SQL Analytics, A/B Simulator and AI Analyst
- English/Georgian switch with manually translated UI, product names, explanations and AI prompt templates
- Dark/light theme, both remembered in the browser
- Motion-enhanced visualizations, responsive layout, microinteractions, hover states and animated score bars
- Data fetched from the **real** local Python API, not fabricated frontend metrics
- Customer filtering and ranking with actual scikit-learn model; export to CSV
- Read-only SQLite query execution with a 200-row result limit
- Simulated A/B statistics using the unchanged original `src.experiment.simulate_ab` function

## Architecture

```text
React / Vite frontend (localhost:5173)
       | HTTP /api, Vite proxy
       v
FastAPI (localhost:8000)
       |
       +---- SQLite (data/banking_demo.sqlite)
       +---- trained sklearn pipeline (models/next_best_offer.joblib)
       +---- original Python recommender (src/model.py)
       +---- original A/B simulator (src/experiment.py)
       +---- training report (reports/metrics.json)
```

The dataset and products are purely fictional. Nothing in this demo is a real lending decision, genuine bank policy, or proof of incremental financial impact. Logistic regression evaluates logged synthetic offer outcomes on a time holdout, not causal effectiveness.

## Retraining

Use `REBUILD_MODEL.bat` or run:

```powershell
py -m src.generate_data
py train.py
```

Restart the Python API after retraining, as it caches the model and data in memory.

## Themes and language

Click the language control (ქართული / ENG) or the moon/sun control in the top toolbar. The choice persists across refreshes in browser local storage. Defaults: Georgian + dark.

## Notes

- The developer's original Streamlit dashboard remains in `app.py`. To run it, install `requirements.txt` and use `streamlit run app.py`.
- `npm run build` can be run in `frontend/` to produce production assets in `frontend/dist/`; FastAPI does not automatically serve the built frontend.
- The Vite and FastAPI servers must both be running for the local development dashboard to work.
