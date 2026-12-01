@echo off
setlocal
cd /d "%~dp0"
if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Creating local Python virtual environment...
  py -m venv .venv
  if errorlevel 1 goto fail
)
set "PY=.venv\Scripts\python.exe"
echo [2/4] Installing dependencies...
"%PY%" -m pip install -r requirements.txt
if errorlevel 1 goto fail
if not exist "data\banking_demo.sqlite" (
  echo [3/4] Generating 100%% synthetic demo data...
  "%PY%" -m src.generate_data
  if errorlevel 1 goto fail
)
if not exist "models\next_best_offer.joblib" (
  echo [3/4] Training recommender model...
  "%PY%" train.py
  if errorlevel 1 goto fail
)
if not exist "reports\metrics.json" (
  echo [3/4] Rebuilding evaluation report...
  "%PY%" train.py
  if errorlevel 1 goto fail
)
echo [4/4] Starting dashboard at http://localhost:8501
echo Close this terminal or press Ctrl+C to exit.
"%PY%" -m streamlit run app.py --server.headless false
if errorlevel 1 goto fail
exit /b 0
:fail
echo.
echo Something failed. Please copy the red error text and share it.
pause
exit /b 1
