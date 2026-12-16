
# SOLARPACT

### Shared Solar Feasibility & Community Decision Support System

**Shared Solar. Shared Opportunity.**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Tests](https://img.shields.io/badge/Tests-137%20Passed-brightgreen)
![Backend](https://img.shields.io/badge/Backend-Integrated-brightgreen)
![Frontend](https://img.shields.io/badge/Frontend-React%20Prototype-blue)

| Project Information | Details |
|---|---|
| Team | HELIO X |
| Event | CODE4CLIMATE - AAVARTAN 2026 |
| Institution | CHRIST University, Bengaluru |
| Problem Statement | PS10 - Rooftop Solar Feasibility and Community Decision Support |
| Development Status | Prototype integration |

---

## 1. Overview

SOLARPACT is a community-focused solar energy
decision-support platform designed to evaluate rooftop
solar potential, installation affordability, household
energy allocation and environmental benefits.

Traditional rooftop solar calculators primarily focus
on individual property owners.

SOLARPACT extends this approach by exploring shared
solar infrastructure for households with limited rooftop
access or installation budgets.

The platform combines geospatial assessment, solar
energy modelling, financial analysis, energy allocation
and budget optimisation into a unified system.

---

## 2. Problem Statement

Residential solar adoption faces several challenges:

- High upfront installation costs.
- Limited usable rooftop space.
- Lack of rooftop ownership among tenants.
- Unequal household electricity consumption.
- Uncertainty regarding financial returns.
- Limited awareness of shared solar opportunities.

A technically feasible solar installation is not
necessarily financially accessible to every household.

SOLARPACT addresses this gap through community-level
solar planning and equitable energy allocation.

---

## 3. Proposed Solution

SOLARPACT helps communities answer seven questions:

1. How much rooftop solar capacity can be installed?
2. How much electricity could the system generate?
3. How does seasonal shading affect generation?
4. Which installation capacity fits the available budget?
5. How can generated energy be allocated among households?
6. How does shared solar compare with individual ownership?
7. What financial and environmental benefits are possible?

The platform simulates shared solar credits inspired
by Virtual Net Metering (VNM).

Actual participation requires applicable regulatory
eligibility and utility approval.

---

## 4. Core Features

| Feature | Description |
|---|---|
| Rooftop Assessment | Estimates usable rooftop area and maximum installation capacity. |
| Building Geometry | Processes geographical building footprints. |
| Solar Analytics | Estimates monthly and annual electricity generation. |
| Seasonal Shading | Models potential generation losses caused by neighbouring buildings. |
| Financial Analysis | Calculates installation costs, savings, maintenance and simple payback. |
| Financial Scenarios | Compares self-consumption, grid export and simulated VNM. |
| FairShare | Distributes shared solar energy among participating households. |
| Community Comparison | Compares shared and individual solar investments. |
| Budget Optimiser | Recommends installation capacities under budget constraints. |
| Environmental Impact | Estimates potential avoided grid carbon emissions. |
| Interactive Dashboard | Presents analytical results and installation scenarios. |

The computational backend is implemented, integrated
and tested.

The repository includes 922 cached OSM building footprints, a Streamlit fallback and a React/FastAPI prototype. React feature parity and browser validation remain pending.

---

## 5. FairShare Energy Allocation

FairShare is SOLARPACT's household-level shared solar
energy allocation engine.

It supports three allocation strategies.

### Equal Allocation

Each participating household receives an equal
proportion of generated solar electricity.

    Equal Weight(i) = 1 / N

Where N is the number of participating households.

### Demand-Based Allocation

Energy is distributed proportionally to household
electricity consumption.

    Demand Weight(i) =
        Household Demand(i) / Total Community Demand

When total community demand is zero, the algorithm
falls back to equal allocation.

### Smart Allocation

Smart Allocation combines equal participation
with consumption-based distribution.

    Smart Weight(i) =
        (1 - alpha) * Equal Weight(i)
        + alpha * Demand Weight(i)

Where:

- alpha = 0: Fully equal allocation.
- alpha = 1: Fully demand-based allocation.
- Intermediate values: Hybrid allocation.

The hybrid approach allows communities to explore
trade-offs between equality and energy utilisation.

### Household Energy Credits

    Allocated Energy(i) =
        Monthly Generation * Allocation Weight(i)

    Utilised Energy(i) =
        min(
            Allocated Energy(i) * Credit Utilisation,
            Household Demand(i)
        )

    Monthly Gross Savings(i) =
        Utilised Energy(i) * Electricity Tariff

    Unutilised Energy(i) =
        Allocated Energy(i) - Utilised Energy(i)

FairShare preserves total allocated energy and prevents
utilised energy from exceeding household demand.

Unutilised energy is not automatically redistributed.

---

## 6. Why FairShare Matters

Consider two illustrative households.

| Parameter | Household A | Household B |
|---|---:|---:|
| Monthly demand | 100 kWh | 500 kWh |
| Equal allocation | 300 kWh | 300 kWh |
| Utilised energy | 100 kWh | 300 kWh |
| Unutilised energy | 200 kWh | 0 kWh |

Assume:

- Monthly solar generation: 600 kWh.
- Electricity tariff: INR 8/kWh.
- Credit utilisation: 100%.

| Strategy | Utilised Energy | Gross Monthly Savings |
|---|---:|---:|
| Equal | 400 kWh | INR 3,200 |
| Smart, alpha = 0.5 | 500 kWh | INR 4,000 |
| Demand-Based | 600 kWh | INR 4,800 |

In this illustrative example, demand-based allocation
produces 50% greater modelled gross savings than equal
allocation without increasing installation capacity.

This does not establish that demand-based allocation
is always the fairest strategy.

---

## 7. Rooftop and Solar Generation Modelling

### Rooftop Capacity

    Usable Rooftop Area =
        Total Rooftop Area * Usable Fraction

    Maximum Capacity =
        Usable Rooftop Area / Area Required per kWp

Building footprints provide approximate rooftop geometry.

Actual usable area depends on roof structure, access,
obstructions and installation requirements.

### Solar Generation

The solar engine uses cached monthly solar irradiance
data for Bengaluru.

    Monthly Generation =
        Capacity
        * Average Daily GHI
        * Days in Month
        * Performance Ratio
        * (1 - Shading Loss Fraction)

GHI represents Global Horizontal Irradiance.

The performance ratio represents aggregate system
losses excluding separately modelled structural shading.

Annual generation is obtained by summing monthly
generation estimates.

---

## 8. Seasonal Shading Analysis

SOLARPACT includes an optional geometry-based
seasonal shading engine.

The model uses:

- Solar elevation and azimuth.
- Building footprints in projected metre coordinates.
- Target rooftop height.
- Neighbouring building heights.
- Representative monthly solar positions.
- Estimated direct irradiance contribution.

The model estimates rooftop shadow coverage and
monthly structural shading losses.

Shading-adjusted solar yield is used consistently
in capacity optimisation and generation calculations.

When suitable geometry is unavailable, the application
uses the unshaded generation model and identifies
structural shading as not modelled.

The shading model is an approximation rather than
a detailed engineering-grade solar simulation.

---

## 9. Budget Optimisation

The optimisation engine evaluates installation
capacities under rooftop and financial constraints.

    Maximum Feasible Capacity =
        min(
            Rooftop Capacity,
            Available Budget / Cost per kWp
        )

Three installation priorities are supported.

### Budget First

Selects the lowest-cost feasible installation that
satisfies a specified annual generation target.

### Savings First

Selects the installation that maximises estimated
cumulative net financial benefit.

    Horizon Net Benefit =
        Annual Net Savings * Planning Horizon
        - Initial Investment

### Climate First

Selects the feasible installation that maximises
annual solar electricity generation.

The optimiser includes a zero-capacity option
and reports unavailable generation targets.

Optimisation uses pooled community demand and
excludes subsidies, financing costs, discounting,
degradation and individual allocation constraints.

---

## 10. Financial Modelling

The financial engine estimates:

- Gross installation expenditure.
- Applied subsidy assumptions.
- Net installation expenditure.
- Utilised solar electricity.
- Electricity bill savings.
- Annual maintenance expenditure.
- Annual net savings.
- Simple investment payback.

    Annual Net Savings =
        Annual Gross Savings - Annual Maintenance

    Simple Payback =
        Net Installation Cost / Annual Net Savings

Payback is unavailable when annual net savings
are zero or negative.

Subsidies are configurable assumptions and cannot
exceed the corresponding installation expenditure.

This safeguard does not establish subsidy eligibility.

---

## 11. Alternative Financial Scenarios

SOLARPACT supports three hypothetical pooled-demand
financial scenarios.

| Scenario | Description |
|---|---|
| Self-Consumption | Estimates savings from locally utilised solar electricity. |
| Grid Export | Models potential compensation for exported surplus electricity. |
| Virtual Net Metering | Simulates shared electricity credits across participating households. |

Scenario outcomes depend on configurable assumptions,
including electricity tariff, export compensation
and credit utilisation.

These scenarios are calculated separately from the
primary FairShare financial model.

Their savings are not added to FairShare savings.

Actual electricity billing arrangements require
verification of applicable regulations and tariffs.

---

## 12. Financial Reconciliation

Pooled community demand can overestimate electricity
savings when individual household allocations are
not fully utilised.

SOLARPACT reconciles its primary financial results
with household-level FairShare credits.

    Annual Gross Savings =
        Sum of Monthly Household Savings * 12

    Annual Net Savings =
        Annual Gross Savings - Annual Maintenance

The application distinguishes between:

- Potential pooled-demand savings.
- Allocation-adjusted household savings.
- Unutilised solar energy.
- Allocation efficiency.
- Potential savings gap.

The primary FairShare financial model excludes
export revenue.

The alternative grid export scenario is evaluated
separately to avoid double counting.

---

## 13. Community Affordability

SOLARPACT compares two installation approaches.

### Individual Solar

Each household independently invests in a specified
rooftop solar installation.

### Shared Solar

Participating households contribute towards a
community-scale installation and receive modelled
electricity credits.

The comparison includes:

- Upfront investment per household.
- Solar capacity per household.
- Estimated electricity generation.
- Average household net savings.
- Simple payback.
- Upfront investment reduction.
- Investment per equivalent kWp.

A smaller shared upfront investment may correspond
to a smaller solar capacity per household.

Capacity-normalised comparisons are included to
avoid misleading affordability conclusions.

---

## 14. Environmental Impact

Potential avoided operational grid emissions
are estimated using:

    Annual CO2 Avoided (kg) =
        Annual Solar Generation (kWh)
        * Grid Emission Factor (kg CO2/kWh)

    Annual CO2 Avoided (tonnes) =
        Annual CO2 Avoided (kg) / 1000

The selected historical reference factor is:

    0.727 kg CO2/kWh

Reference:

- Central Electricity Authority (CEA).
- Annual Report 2024-25.
- Section 2.11.1, page 23.
- Reference period: FY 2023-24.

This is a historical national grid reference
reported by the project's scientific team.

The factor remains configurable.

The model assumes generated solar electricity
displaces grid electricity.

It does not constitute a lifecycle carbon assessment
or a measurement of actual avoided emissions.

---

## 15. System Architecture

```mermaid
flowchart TD
    A[Community Inputs] --> B[Rooftop Assessment]
    C[Building Geometry] --> D[Seasonal Shading]
    E[NASA Solar Data] --> F[Solar Yield]
    D --> F
    B --> G[Budget Optimiser]
    F --> G
    A --> G
    G --> H[Installation Priority]
    H --> I[Solar Generation]
    I --> J[FairShare Allocation]
    I --> K[Financial Analysis]
    I --> L[Financial Scenarios]
    J --> M[Financial Reconciliation]
    K --> M
    M --> N[Community Comparison]
    I --> O[Environmental Impact]
    J --> P[Interactive Dashboard]
    M --> P
    N --> P
    O --> P
    L --> P
    G --> P
```

The architecture separates computational engines
from application orchestration and presentation.

Detailed function interfaces are documented in
`docs/architecture.md`.

---

## 16. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| Streamlit | Fallback interactive web application |
| React / Vite | New frontend |
| FastAPI / Uvicorn | Local API server |
| Leaflet | Interactive rooftop map |
| Pandas | Dataset processing |
| NumPy | Numerical calculations |
| Plotly | Interactive visualisations |
| Folium | Geospatial visualisation |
| Shapely | Building geometry and shadow calculations |
| PyProj | Coordinate transformations |
| pvlib | Solar position calculations |
| Requests | External data access |
| Pytest | Automated testing |
| Git and GitHub | Version control and collaboration |
| uv | Python environment and dependency management |

---

## 17. Data Sources

| Data | Source | Status |
|---|---|---|
| Solar irradiance | NASA POWER | Cached Bengaluru dataset |
| Building footprints | OpenStreetMap | 922 cached building footprints |
| Household demand | Synthetic dataset | Available |
| Electricity tariff | Configurable assumption | Requires regional verification |
| Installation cost | Configurable assumption | Illustrative |
| Subsidy | Configurable assumption | Eligibility requires verification |
| Grid emission factor | CEA historical reference | Scientific documentation in progress |
| Building heights | Geometry inputs and estimates | OSM tags or estimated heights |

### External References

- NASA POWER: https://power.larc.nasa.gov/
- OpenStreetMap: https://www.openstreetmap.org/
- Central Electricity Authority: https://cea.nic.in/
- PM Surya Ghar: https://pmsuryaghar.gov.in/

Detailed scientific source documentation is
available in `docs/scientific_sources.md`.

OpenStreetMap data requires appropriate attribution
when incorporated into the application.

### Demonstration Household Dataset

The repository includes a synthetic dataset
of 15 participating households.

- Monthly electricity demand: 4,700 kWh.
- Annual electricity demand: 56,400 kWh.

These values do not represent actual household
electricity records.

---

## 18. Repository Structure

```text
SOLARPACT/
|
|-- .streamlit/
|   |-- config.toml
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|
|-- engines/
|   |-- __init__.py
|   |-- roof.py
|   |-- geometry.py
|   |-- solar.py
|   |-- shading.py
|   |-- finance.py
|   |-- impact.py
|   |-- fairshare.py
|   |-- community.py
|   |-- optimizer.py
|
|-- ui/
|   |-- __init__.py
|   |-- dashboard.py
|   |-- styles.css
|
|-- data/
|   |-- households.csv
|   |-- solar_bengaluru.csv
|   |-- solar_bengaluru_raw.csv
|   |-- process_solar_data.py
|
|-- tests/
|   |-- test_engines.py
|   |-- test_fairshare.py
|   |-- test_optimizer.py
|   |-- test_community.py
|   |-- test_integration.py
|   |-- test_reconciliation.py
|   |-- test_solar_integration.py
|   |-- test_advanced_integration.py
|
|-- docs/
    |-- architecture.md
    |-- sources.md
```

Additional neighbourhood data and scientific
documentation will be included during final integration.

---

## 19. Installation

### Prerequisites

- Python 3.12
- Git
- uv
- Terminal or VS Code
- Repository access

### Clone the Repository

```bash
git clone https://github.com/melissadcouto/SOLARPACT.git
cd SOLARPACT
```

### Select the Integration Branch

```bash
git switch automated-completion
```

The enhanced prototype is maintained on automated-completion pending review into integration.

### Create the Virtual Environment

```bash
uv venv --python 3.12
```

### Activate the Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS or Linux:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
uv pip install -r requirements.txt
```

### Launch React and FastAPI (recommended prototype)

Install Node.js (CI uses Node 22). From the repository root:

```powershell
uv pip install -r requirements-api.txt
python -m uvicorn api:app --port 8000
```

Keep that terminal running. In a second PowerShell terminal from the repository root:

```powershell
cd web
npm.cmd install
npm.cmd run dev
```

Open http://localhost:5173. On macOS/Linux use npm instead of npm.cmd. API documentation is at http://127.0.0.1:8000/docs. The API root is not a website. Map tiles and the current hero photograph require internet access.

### Launch the Streamlit fallback

```bash
python -m streamlit run app.py
```

Local application address:

http://localhost:8501

The Streamlit fallback exposes additional scientific and financial controls not yet migrated to React.

The current backend can be validated independently
using the automated test suite.

---

## 20. Testing and Validation

GitHub Actions [run 49889169073](https://github.com/melissadcouto/SOLARPACT/actions/runs/49889169073) verified 137 passing tests, default and mapped-rooftop API responses, and the Vite production build at commit fbdaf5c. This is not a full browser end-to-end test.

### Run All Tests

```bash
python -m pytest -q -rs
```

### Validation Coverage

The test suite covers:

- Energy allocation conservation.
- Household demand constraints.
- Allocation strategy behaviour.
- Rooftop and budget constraints.
- Optimisation objectives.
- Community affordability comparisons.
- Financial reconciliation.
- Seasonal shading losses.
- Shading-adjusted optimisation.
- Geometry-based shading integration.
- Financial scenario separation.
- Export revenue safeguards.
- Subsidy safeguards.
- Environmental impact calculations.
- Zero-capacity installations.
- Invalid input handling.

Tests use controlled synthetic inputs and, where
appropriate, mocked dependencies.

Passing automated tests establishes computational
behaviour under tested conditions.

It does not establish real-world engineering accuracy,
regulatory eligibility or complete frontend usability.

---

## 21. Innovation

SOLARPACT extends conventional rooftop solar
assessment through community-level decision support.

Its primary differentiators are:

1. Household-level shared solar energy allocation.
2. Adjustable equality and demand-based weighting.
3. Shading-aware capacity optimisation.
4. Community versus individual affordability analysis.
5. Allocation-adjusted financial savings.
6. Separate hypothetical electricity billing scenarios.
7. Transparent scientific and financial assumptions.

The platform explores how shared solar infrastructure
could improve renewable energy accessibility for
households without independent rooftop access.

---

## 22. Sustainable Development Goals

### SDG 7 - Affordable and Clean Energy

Exploring more accessible renewable energy solutions.

### SDG 11 - Sustainable Cities and Communities

Supporting community-scale renewable energy planning.

### SDG 13 - Climate Action

Estimating potential operational grid emissions
avoided through solar electricity generation.

---

## 23. Current Development Status

- [x] Project architecture and repository setup.
- [x] Rooftop feasibility engine.
- [x] Building geometry processing.
- [x] Cached solar irradiance dataset.
- [x] Solar generation engine.
- [x] Seasonal shading engine.
- [x] Financial analysis.
- [x] Alternative financial scenarios.
- [x] FairShare energy allocation.
- [x] Community affordability comparison.
- [x] Budget optimisation.
- [x] Environmental impact assessment.
- [x] Central backend integration.
- [x] 137 passing automated tests.
- [x] Streamlit configuration.
- [x] Streamlit dashboard and initial React prototype.
- [ ] React feature parity and visual redesign.
- [x] Real neighbourhood building dataset (922 OSM footprints).
- [x] Scientific reference documentation (eligibility and assumptions still require verification).
- [ ] End-to-end browser validation.
- [ ] Cloud deployment (outside current local-demo scope).
- [ ] Final demonstration.

---

## 24. Limitations

SOLARPACT is a preliminary decision-support prototype.

Current limitations include:

- Building footprints do not establish certified
  usable rooftop area.
- Structural safety requires professional assessment.
- Building height information may be estimated.
- Seasonal shading uses representative solar positions.
- Solar generation is based on simplified GHI modelling.
- Household consumption data is synthetic.
- Allocation uses average monthly generation.
- Unutilised energy is not automatically redistributed.
- Optimisation uses pooled community demand.
- Financial projections exclude financing costs,
  discounting and long-term panel degradation.
- Tariffs and installation costs are configurable assumptions.
- Subsidies require independent eligibility verification.
- Virtual Net Metering credits are simulated.
- Carbon estimates assume grid electricity displacement.
- Real-world validation and final deployment are pending.

---

## 25. Future Scope

- High-resolution rooftop and obstruction assessment.
- Verified building height datasets.
- Real household smart-meter integration.
- Seasonal household demand modelling.
- Allocation-aware capacity optimisation.
- Dynamic redistribution of unused electricity credits.
- Battery storage optimisation.
- Verified regional tariff integration.
- Utility-specific shared solar eligibility assessment.
- Discounted long-term financial modelling.
- Community-scale pilot validation.

---

## 26. Team HELIO X

| Member | Responsibilities |
|---|---|
| Melissa | Technical lead, architecture, GitHub management, FairShare, community comparison, optimisation, integration and testing |
| Irene | Solar analytics, seasonal shading, financial modelling, environmental impact and scientific documentation |
| Aksa | Rooftop assessment, geographical data, dashboard and visualisations |

---

## 27. Development Workflow

| Branch | Purpose |
|---|---|
| main | Final stable release |
| backend-optimization | Allocation and optimisation development |
| solar-analytics | Scientific and financial analytics |
| frontend-roof | Rooftop assessment and dashboard development |
| integration | Combined application and testing |
| automated-completion | Enhanced local prototype and CI |

Team members develop their assigned modules
using shared function contracts.

Changes are reviewed and tested before integration
into the final release branch.

---

## 28. Disclaimer

SOLARPACT provides indicative solar feasibility,
financial and environmental estimates for educational
and preliminary decision-support purposes.

It does not guarantee installation suitability,
financial returns, government subsidies or
eligibility for shared solar arrangements.

Professional engineering assessment and applicable
utility and regulatory approvals are required before
real-world implementation.

---

**Built by Team HELIO X**

**SOLARPACT - Shared Solar. Shared Opportunity.**
