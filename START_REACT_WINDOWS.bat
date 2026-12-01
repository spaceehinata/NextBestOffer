@echo off
setlocal
cd /d "%~dp0"
where py >nul 2>&1
if errorlevel 1 (
  echo Python launcher is missing. Install Python 3.11 and try again.
  pause
  exit /b 1
)
where npm >nul 2>&1
if errorlevel 1 (
  echo Node.js and npm are missing. Install Node.js LTS from https://nodejs.org and try again.
  pause
  exit /b 1
)
echo.
echo [1/3] Checking Python dependencies...
py -m pip install -r requirements-api.txt
if errorlevel 1 (echo Python installation failed.& pause & exit /b 1)
echo.
echo [2/3] Checking React dependencies...
pushd frontend
if not exist "node_modules\react" (
  call npm install
  if errorlevel 1 (popd & echo npm installation failed.& pause & exit /b 1)
)
popd
echo.
echo [3/3] Starting API and React development server...
start "NextBestOffer Python API" /D "%~dp0" cmd /k py -m uvicorn api:app --host 127.0.0.1 --port 8000
start "NextBestOffer React" /D "%~dp0frontend" cmd /k npm run dev
timeout /t 5 /nobreak >nul
start "" "http://127.0.0.1:5173"
echo.
echo React dashboard: http://127.0.0.1:5173
echo API docs: http://127.0.0.1:8000/api/docs
echo Close the two server windows when finished.
pause
