# SolarPact
A React homepage and seven-section solar planner for Team HELIO X. Independent of the Python and Streamlit implementation.

## Run locally
Install Node.js 22 with npm. Open the solar-web folder in VS Code, then run these commands in its terminal.

    npm ci
    npm run dev

Open the local address printed by Vite. Use npm run build for a static deployment and npm run preview to preview that build.

## Demo walkthrough
1. Select Open planner from the homepage. Play the sunrise study on Overview.
2. Choose a roof on Site assessment and adjust usable surface.
3. Select a month on Solar & shading.
4. Compare households and strategies on FairShare.
5. Change the budget and move the projection slider on Financials.
6. Compare three fixed sizes on Optimisation.
7. Explore cumulative avoided emissions on Impact.

## Working with plans
Use the plan name to open, rename, create or duplicate a plan. Browser storage retains inputs on this origin only where enabled. Clear site data to remove all local plans. Use Review plan for a downloadable HTML summary or monthly CSV. Open the HTML report in a browser to print to PDF.

## Scope
This is a client-side planner with sample Bengaluru roofs and editable household usage. Geometry inputs are notes and monthly shade is averaged. No remote accounts, real site surveys, live weather feeds or automatic optimisation engine are included. Comparison cards use fixed capacities. Figures are illustrative.
