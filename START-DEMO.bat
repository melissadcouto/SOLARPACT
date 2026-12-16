@echo off
setlocal
cd /d "%~dp0"
echo SOLARPACT - Team HELIO X
where npm >nul 2>&1
if errorlevel 1 (
  echo Node.js and npm are required. Install Node.js 22 LTS and try again.
  goto :fail
)
if not exist ".venv\Scripts\python.exe" (
  py -3.12 -m venv .venv
  if errorlevel 1 goto :fail
)
".venv\Scripts\python.exe" -c "import fastapi, uvicorn, streamlit, shapely, pyproj, pvlib, pandas" >nul 2>&1
if errorlevel 1 (
  ".venv\Scripts\python.exe" -m pip install -r requirements-api.txt
  if errorlevel 1 goto :fail
)
pushd web
if not exist "node_modules\vite" (
  call npm ci
  if errorlevel 1 (popd & goto :fail)
)
call npm run build
if errorlevel 1 (popd & goto :fail)
popd
".venv\Scripts\python.exe" scripts\run_demo.py
if errorlevel 1 goto :fail
exit /b 0
:fail
echo.
echo Demo could not start. Review the error above. Python 3.12 and Node.js 22 are required.
pause
exit /b 1
