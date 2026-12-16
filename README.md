# ☀️ SOLARPACT

### Shared Solar Feasibility & Community Decision Support System

**Making solar energy accessible beyond individual rooftops.**

![Python](https://img.shields.io/badge/Python-3.12-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-red)
![Tests](https://img.shields.io/badge/Tests-70%20Passed-brightgreen)
![Integration](https://img.shields.io/badge/Integration-In%20Progress-orange)

**Team:** HELIO X  
**Event:** CODE4CLIMATE — AAVARTAN 2026  
**Institution:** CHRIST University, Bengaluru  
**Problem Statement:** PS10 — Rooftop Solar Feasibility and Community Decision Support

---

## 1. Overview

SOLARPACT is a community-focused solar energy decision
support platform that evaluates rooftop solar potential,
installation affordability, household energy allocation,
financial returns and environmental benefits.

Unlike conventional rooftop solar calculators that focus
on individual property owners, SOLARPACT explores shared
solar infrastructure as a potential solution for households
with limited rooftop access or installation budgets.

The platform combines geospatial assessment, solar energy
modelling, financial analysis and allocation algorithms
into a unified decision-making system.

---

## 2. Problem Statement

Traditional residential solar adoption faces several barriers:

- High upfront installation costs.
- Limited usable rooftop space.
- Lack of rooftop ownership among tenants.
- Unequal household electricity consumption.
- Uncertainty regarding installation capacity and returns.
- Limited understanding of shared solar opportunities.

A technically feasible rooftop installation is not
necessarily financially accessible to every household.

SOLARPACT addresses this gap by evaluating solar energy
at the community level rather than exclusively at the
individual household level.

---

## 3. Proposed Solution

SOLARPACT helps communities answer six questions:

1. How much rooftop solar capacity can be installed?
2. How much electricity could the installation generate?
3. Which installation capacity fits the available budget?
4. How can generated energy be allocated among households?
5. How does shared solar compare with individual ownership?
6. What financial and environmental benefits are possible?

The platform models shared solar energy credits inspired
by Virtual Net Metering (VNM).

Actual participation depends on applicable regulations,
utility approval and consumer eligibility.

---

## 4. Core Features

| Feature | Description |
|---|---|
| Rooftop Assessment | Estimates usable rooftop area and maximum solar capacity. |
| Solar Analytics | Estimates monthly and annual electricity generation. |
| Financial Analysis | Calculates installation costs, savings and simple payback. |
| FairShare | Distributes shared solar energy among participating households. |
| Community Comparison | Compares shared and individual solar investments. |
| Budget Optimiser | Evaluates feasible installation capacities under budget constraints. |
| Environmental Impact | Estimates potential avoided grid carbon emissions. |
| Interactive Dashboard | Presents results and supports scenario exploration. |

The central application and backend allocation and
optimisation engines are implemented. Remaining team
modules and dashboard integration are in progress.

---

## 5. FairShare Energy Allocation

FairShare is SOLARPACT's household-level energy
allocation engine.

It supports three allocation strategies.

### Equal Allocation

Every participating household receives the same
proportion of generated solar energy.

    Weight(i) = 1 / N

Where N is the number of participating households.

### Demand-Based Allocation

Energy is distributed proportionally to household
electricity consumption.

    Weight(i) = Demand(i) / Total Community Demand

If total community demand is zero, the algorithm
falls back to equal allocation.

### Smart Allocation

Smart Allocation combines equal participation with
demand-based allocation.

    Weight(i) =
        (1 - alpha) * Equal Weight(i)
        + alpha * Demand Weight(i)

Where:

- alpha = 0: Fully equal allocation.
- alpha = 1: Fully demand-based allocation.
- 0 < alpha < 1: Hybrid allocation.

The hybrid approach allows communities to explore
trade-offs between equal participation and energy
utilisation.

### Household Energy Credits

    Allocated Energy(i) =
        Monthly Generation * Weight(i)

    Utilised Energy(i) =
        min(
            Allocated Energy(i) * Credit Utilisation,
            Household Demand(i)
        )

    Monthly Gross Savings(i) =
        Utilised Energy(i) * Electricity Tariff

    Unutilised Energy(i) =
        Allocated Energy(i) - Utilised Energy(i)

FairShare preserves total allocated energy and
prevents household utilised energy from exceeding
household demand.

Unutilised energy is not automatically redistributed.

---

## 6. Why Allocation Matters

Consider an illustrative community with two households:

| Parameter | Household A | Household B |
|---|---:|---:|
| Monthly electricity demand | 100 kWh | 500 kWh |
| Equal solar allocation | 300 kWh | 300 kWh |
| Utilised solar energy | 100 kWh | 300 kWh |
| Unutilised energy | 200 kWh | 0 kWh |

Assuming 600 kWh monthly generation, full credit
utilisation and an electricity tariff of INR 8/kWh:

| Strategy | Utilised Energy | Gross Monthly Savings |
|---|---:|---:|
| Equal | 400 kWh | INR 3,200 |
| Smart (alpha = 0.5) | 500 kWh | INR 4,000 |
| Demand-Based | 600 kWh | INR 4,800 |

In this example, demand-based allocation produces
50% greater modelled gross savings than equal allocation.

This improvement is achieved through energy allocation,
without increasing installation capacity.

The example is illustrative and does not imply that
demand-based allocation is always the fairest policy.

---

## 7. Budget Optimisation

SOLARPACT evaluates installation capacities subject
to rooftop and financial constraints.

    Maximum Feasible Capacity =
        min(
            Rooftop Capacity,
            Available Budget / Cost per kWp
        )

The optimiser evaluates candidate capacities and
provides three decision strategies.

### Budget First

Selects the lowest-cost feasible installation that
satisfies a specified annual generation target.

### Savings First

Selects the installation that maximises estimated
cumulative net financial benefit over the selected
planning horizon.

    Horizon Net Benefit =
        Annual Net Savings * Planning Horizon
        - Initial Investment

### Climate First

Selects the feasible installation that maximises
annual solar electricity generation.

When no installation can satisfy the Budget First
generation target, that recommendation is unavailable.

The optimiser includes a zero-capacity option to
avoid forcing financially unsuitable installations.

Optimisation currently uses pooled community demand
and excludes subsidies, discounting and degradation.

---

## 8. Community Affordability

SOLARPACT compares:

### Individual Solar

Each household independently invests in a specified
rooftop solar installation.

### Shared Solar

Participating households contribute towards a
community-scale installation and receive modelled
energy credits.

The comparison includes:

- Upfront investment per household.
- Solar capacity per household.
- Estimated electricity generation.
- Average household net savings.
- Simple payback period.
- Upfront investment reduction.
- Investment per equivalent kWp.

A lower shared upfront investment may also correspond
to a smaller solar capacity per household.

Therefore, SOLARPACT includes capacity-normalised
investment comparisons rather than treating lower
upfront expenditure alone as proof of cost efficiency.

---

## 9. Financial Consistency

Pooled community electricity demand can overestimate
savings when individual household energy allocations
are not fully utilised.

SOLARPACT distinguishes between:

- Potential pooled-demand savings.
- Allocation-adjusted household savings.
- Unutilised solar energy.
- Allocation efficiency.
- Potential savings gap.

    Annual Gross Savings =
        Sum of Monthly Household Credits * 12

    Annual Net Savings =
        Annual Gross Savings - Annual Maintenance

    Simple Payback =
        Net Installation Cost / Annual Net Savings

Payback is unavailable when annual net savings
are zero or negative.

The selected installation's financial results and
shared community savings are reconciled with FairShare
household credits.

Optimiser recommendations remain pooled-demand
planning estimates.

---

## 10. Environmental Impact

Potential avoided carbon emissions are estimated using:

    Annual CO2 Avoided (kg) =
        Annual Solar Generation (kWh)
        * Grid Emission Factor (kg CO2/kWh)

    Annual CO2 Avoided (tonnes) =
        Annual CO2 Avoided (kg) / 1000

This is a preliminary estimate that assumes generated
solar electricity displaces grid electricity.

Actual avoided emissions depend on grid conditions,
energy utilisation and export arrangements.

---

## 11. System Architecture

```mermaid
flowchart TD
    A[Community Inputs] --> B[Rooftop Assessment]
    C[Solar Irradiance Data] --> D[Solar Analytics]
    B --> E[Budget Optimiser]
    D --> E
    A --> E
    E --> F[Installation Priority]
    F --> G[Solar Generation]
    G --> H[FairShare Allocation]
    G --> I[Financial Analysis]
    H --> J[Financial Reconciliation]
    I --> J
    J --> K[Community Comparison]
    G --> L[Environmental Impact]
    H --> M[Interactive Dashboard]
    J --> M
    K --> M
    L --> M
    E --> M
```

The architecture separates computational engines
from the application and presentation layers.

Detailed function interfaces and data contracts are
available in `docs/architecture.md`.

---

## 12. Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Core programming language |
| Streamlit | Interactive web application |
| Pandas | Dataset processing |
| NumPy | Numerical calculations |
| Plotly | Interactive visualisations |
| Folium | Geospatial visualisation |
| Shapely | Geometry processing |
| PyProj | Coordinate transformations |
| Requests | External data access |
| Pytest | Automated testing |
| Git and GitHub | Version control and collaboration |

---

## 13. Data Sources

| Data | Source | Intended Use |
|---|---|---|
| Building footprints | OpenStreetMap | Approximate rooftop geometry |
| Solar irradiance | NASA POWER | Solar generation estimation |
| Household consumption | Synthetic demonstration dataset | Community allocation modelling |
| Electricity tariff | Configurable assumption | Financial analysis |
| Installation cost | Configurable assumption | Investment estimation |
| Subsidy | Configurable assumption | Eligible financial scenarios |
| Grid emission factor | Configurable assumption | Environmental impact |

### External References

- OpenStreetMap: https://www.openstreetmap.org/
- NASA POWER: https://power.larc.nasa.gov/
- PM Surya Ghar: https://pmsuryaghar.gov.in/
- Central Electricity Authority: https://cea.nic.in/

External data integration and source documentation
are being finalised.

### Demonstration Dataset

The repository includes a synthetic dataset of
15 participating households.

- Total monthly electricity demand: 4,700 kWh.
- Total annual electricity demand: 56,400 kWh.

The household dataset is simulated and does not
represent actual household electricity records.

---

## 14. Repository Structure

```text
SOLARPACT/
|
|-- app.py
|-- requirements.txt
|-- README.md
|-- .gitignore
|
|-- engines/
|   |-- __init__.py
|   |-- roof.py
|   |-- solar.py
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
|   |-- .gitkeep
|
|-- tests/
|   |-- test_engines.py
|   |-- test_fairshare.py
|   |-- test_optimizer.py
|   |-- test_community.py
|   |-- test_integration.py
|   |-- test_reconciliation.py
|
|-- docs/
    |-- architecture.md
    |-- sources.md
```

Additional solar and geospatial datasets will be
included during team integration.

---

## 15. Installation

### Prerequisites

- Python 3.12
- Git
- A terminal or VS Code
- uv (recommended for environment management)

### Clone the Repository

```bash
git clone https://github.com/melissadcouto/SOLARPACT.git
cd SOLARPACT
```

### Switch to the Development Branch

During active development:

```bash
git switch integration
```

After the final release, use the main branch.

### Create the Virtual Environment

```bash
uv venv --python 3.12
```

### Activate the Environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

macOS / Linux:

```bash
source .venv/bin/activate
```

### Install Dependencies

```bash
uv pip install -r requirements.txt
```

### Launch the Application

```bash
python -m streamlit run app.py
```

The application normally opens at:

http://localhost:8501

Full execution requires the completed solar,
rooftop, finance, impact and dashboard modules,
along with the required solar dataset.

---

## 16. Testing and Validation

SOLARPACT includes automated tests covering:

- Energy allocation conservation.
- Household demand constraints.
- Allocation strategy behaviour.
- Budget and rooftop capacity constraints.
- Optimisation objectives.
- Community investment comparisons.
- Financial reconciliation.
- Zero-generation scenarios.
- Payback calculations.
- Invalid input handling.
- Application integration.

### Current Verified Test Results

| Test Module | Passed | Skipped |
|---|---:|---:|
| FairShare | 17 | 0 |
| Budget Optimisation | 23 | 0 |
| Community Comparison | 15 | 0 |
| Financial Reconciliation | 15 | 0 |
| Application Integration | 0 | 20 |
| Total | 70 | 20 |

Current result: **70 passed, 20 skipped, 0 failed.**

Community comparison tests use a mocked finance
engine. Financial reconciliation tests use
synthetic financial inputs.

Application integration tests are prepared but
await the remaining team modules.

### Run the Current Test Suite

```bash
python -m pytest tests/test_fairshare.py tests/test_optimizer.py tests/test_community.py tests/test_reconciliation.py tests/test_integration.py -q
```

---

## 17. Innovation

SOLARPACT extends conventional rooftop solar
assessment by incorporating community-level
decision support.

Its key differentiators are:

1. Household-level shared solar energy allocation.
2. Adjustable equality and demand-based weighting.
3. Budget-constrained installation recommendations.
4. Community versus individual affordability analysis.
5. Allocation-adjusted financial savings.
6. Transparent modelling assumptions.

The platform demonstrates how shared solar
infrastructure could improve accessibility for
households with limited rooftop ownership or
individual installation budgets.

---

## 18. Sustainable Development Goals

SOLARPACT aligns with the objectives of:

### SDG 7 — Affordable and Clean Energy

Exploring accessible renewable energy solutions.

### SDG 11 — Sustainable Cities and Communities

Supporting community-scale energy planning.

### SDG 13 — Climate Action

Estimating the potential environmental benefits
of solar electricity generation.

---

## 19. Limitations

SOLARPACT is a preliminary decision support
prototype, not a certified solar engineering tool.

Current limitations include:

- Building footprints do not establish verified
  usable rooftop area.
- Structural integrity requires professional assessment.
- Detailed obstruction and shading analysis is limited.
- Household consumption data is simulated.
- Electricity tariffs and installation costs are assumptions.
- Allocation uses average monthly generation.
- Unutilised energy is not automatically redistributed.
- Optimisation uses pooled community demand.
- Financial projections exclude discounting, financing
  costs and panel degradation.
- Subsidies are not automatically guaranteed.
- Virtual Net Metering credits are simulated.
- Actual shared solar participation depends on
  applicable regulations and utility approval.
- Complete application integration is in progress.

---

## 20. Future Scope

- High-resolution rooftop and shading assessment.
- Real household smart-meter integration.
- Seasonal household demand modelling.
- Allocation-aware capacity optimisation.
- Dynamic redistribution of unused energy credits.
- Battery storage optimisation.
- Verified regional electricity tariff integration.
- Utility-specific shared solar eligibility assessment.
- Long-term discounted financial modelling.
- Community-scale deployment and pilot validation.

---

## 21. Team HELIO X

| Member | Responsibility |
|---|---|
| Melissa | Technical lead, system architecture, GitHub management, FairShare, community comparison, optimisation, integration and testing |
| Irene | Solar analytics, financial modelling, environmental impact and solar data |
| Aksa | Rooftop assessment, geospatial analysis, dashboard and visualisations |

---

## 22. Development Workflow

| Branch | Purpose |
|---|---|
| main | Final stable release |
| backend-optimization | Allocation and optimisation engines |
| solar-analytics | Solar, finance and environmental analytics |
| frontend-roof | Rooftop assessment and dashboard |
| integration | Combined application and integration testing |

Team members develop their assigned modules
independently using shared function contracts.

Changes are integrated and tested before being
merged into the final main branch.

---

## 23. Disclaimer

SOLARPACT provides indicative solar feasibility,
financial and environmental estimates for educational
and decision-support purposes.

It does not guarantee installation suitability,
financial returns, government subsidies or
eligibility for shared solar arrangements.

Professional engineering assessment and relevant
utility and regulatory approvals are required
before real-world implementation.

---

**Built by Team HELIO X**

**SOLARPACT — Shared Solar. Shared Opportunity.**
