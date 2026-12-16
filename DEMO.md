# SOLARPACT — HELIO X hackathon demo

This branch uses the HELIO X / SOLARPACT frontend design and the real Python
calculation engines in the existing project. No JavaScript numerical
substitute is used. The frontend requests `POST /api/plan`; the API invokes
`app.calculate_results` and the rooftop, solar, shading, optimiser, FairShare,
finance, community and impact engines.

## Start on Windows (recommended)

1. Open this repository in GitHub Desktop or VS Code. Use branch
   `helox-ui-integration`.
2. Make sure Python 3.12 and Node.js 22 (or compatible recent Node) are installed.
3. Double-click `START-DEMO.bat`. On the first run it installs dependencies if
   needed and builds the frontend. Allow the local server to start.
4. The demo opens at **http://127.0.0.1:8000**. Keep the terminal open while
   presenting. Press Ctrl+C to stop it.

### Manual commands

Run in the repository root:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-api.txt
cd web
npm install
npm run build
cd ..
.venv\Scripts\python.exe scripts\run_demo.py
```

On Linux/macOS, use `python3.12 -m venv .venv` and `.venv/bin/python` instead.
The production build is served by the FastAPI server. For development, run
`python -m uvicorn api:app --port 8000` from the root, and `npm run dev` from
`web` in a second terminal. Vite proxies same-origin /api requests.

## Demo flow for judges (about 3 minutes)

1. **Home:** Explain that households without independent roof ownership can
   explore shared solar using one community installation.
2. **Solar planner:** Open the planner. Show how usable area, budget, cost and
   tariff change results calculated by the Python backend.
3. **Rooftop map:** Select an available cached Bengaluru building footprint.
   Enable structural shading, then view the seasonal generation estimate.
   If internet is down, base tiles can be absent, but cached outlines remain
   available; use manual area as a backup.
4. **Optimiser:** Compare Budget First, Savings First and Climate First, then
   select an available option. Explain the underlying constraints.
5. **FairShare:** Compare Equal, Demand proportional and Smart allocation.
   Adjust demand weighting. Show how allocated credits, actual utilisation and
   household-level savings differ. Export the actual calculated table as CSV.
6. **Economics & impact:** Distinguish installation expenditure, allocation-
   adjusted net savings, simple payback, separate hypothetical billing pathways,
   and potential operational emissions avoided.

## Validation and limitations

```powershell
.venv\Scripts\python.exe -m pip install pytest httpx
.venv\Scripts\python.exe -m pytest -q
```

The map uses cached OpenStreetMap building footprints and attributed online map
tiles. Monthly irradiance is the project's cached Bengaluru NASA POWER dataset.
Household demand remains synthetic. Shading based on approximate building
geometry and heights is a model, not a survey. Financial and emission results
are estimates, not guarantees or proof of subsidy, billing or utility eligibility.
The generated landing photograph is illustrative; it is not the surveyed
building data. The website runs locally and requires no account or external API
key. Map background tiles alone need internet.

The existing Streamlit app remains unchanged; use the React + FastAPI demo for
the new frontend.
