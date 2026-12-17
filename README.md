
# ☀️ SOLARPACT

### One Rooftop. Many Homes. Shared Sunshine.

> Sunlight is free. Access to solar energy isn't.

![Python](https://img.shields.io/badge/Python-3.12-blue)
![React](https://img.shields.io/badge/Frontend-React-blue)
![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green)
![Status](https://img.shields.io/badge/Status-Hackathon%20Prototype-orange)

## Project Information

| | Details |
|---|---|
| Team | HELIO X |
| Hackathon | CODE4CLIMATE – AAVARTAN 2026 |
| Institution | CHRIST University, Bengaluru |
| Problem Statement | PS10 – Rooftop Solar Feasibility and Community Decision Support |

## Access the Working Project

**The integrated application and source code are available in the final-integration branch.**

[Access the complete project](https://github.com/melissadcouto/SOLARPACT/tree/final-integration)

[Detailed Technical Documentation](https://github.com/melissadcouto/SOLARPACT/blob/final-integration/README.md)

[Demonstration and Installation Guide](https://github.com/melissadcouto/SOLARPACT/blob/final-integration/DEMO.md)

## Overview

SOLARPACT is an intelligent, community-focused rooftop solar planning, affordability and energy allocation platform.

Conventional rooftop solar planning primarily focuses on individual property owners. SOLARPACT extends this approach by enabling communities to explore shared solar infrastructure, particularly for households with limited rooftop access or installation budgets.

The platform combines geographical analysis, scientific solar modelling, financial feasibility, transparent energy allocation and budget optimisation into a unified decision-support system.

## Problem Statement

- High upfront solar installation costs.
- Unequal access to suitable rooftop space.
- Limited solar participation opportunities for apartment residents and tenants.
- Uncertainty regarding electricity savings and investment recovery.
- Difficulty distributing shared solar benefits fairly.
- Lack of integrated community-level solar planning tools.

## Our Solution

SOLARPACT enables communities to evaluate where solar panels can be installed, how much electricity they could generate, how affordable the installation is and how its benefits could be distributed.

## Core Features

| Feature | Description |
|---|---|
| Rooftop Assessment | Estimates usable rooftop area and feasible installation capacity. |
| Interactive Mapping | Utilises cached OpenStreetMap building footprints. |
| Solar Intelligence | Estimates monthly and annual generation using Bengaluru irradiance data. |
| Seasonal Shading | Models potential generation losses from neighbouring buildings. |
| Financial Analysis | Estimates installation costs, savings, maintenance and payback. |
| FairShare | Supports equal, demand-based and hybrid energy allocation. |
| Community Comparison | Compares shared and individual solar investments. |
| Budget Optimisation | Evaluates budget, savings and climate-focused installation strategies. |
| Financial Reconciliation | Accounts for household-level utilisation of allocated energy credits. |
| Environmental Impact | Estimates potential avoided grid carbon emissions. |
| Virtual Net Metering Simulation | Explores shared solar credit distribution. |
| Interactive Dashboard | Displays calculations, maps, graphs and planning scenarios. |

## Key Innovation – FairShare

FairShare is our transparent household-level energy allocation mechanism.

It supports three strategies:

- Equal allocation: Every household receives an equal share.
- Demand-based allocation: Energy is allocated according to household electricity consumption.
- Smart allocation: Combines equality and demand-based distribution using adjustable weighting.

The platform accounts for household consumption limits and unutilised energy credits, providing more meaningful financial projections.

Our innovation is not simply estimating solar generation, but enabling communities to make informed decisions about sharing its benefits.

## Mathematical Methodology

### Rooftop Capacity

Usable Area = Total Rooftop Area × Usable Fraction

Maximum Capacity = Usable Area / Area Required per kW

### Solar Generation

Monthly Generation = Capacity × Average Daily GHI × Days × Performance Ratio × (1 − Shading Loss)

Annual Generation = Sum of Monthly Generation

### Financial Analysis

Installation Cost = Capacity × Cost per kW

Net Investment = Installation Cost − Applied Subsidy

Annual Net Savings = Annual Gross Savings − Maintenance Cost

Payback Period = Net Investment / Annual Net Savings

### FairShare Allocation

Equal Weight = 1 / Number of Households

Demand Weight = Household Demand / Total Community Demand

Smart Weight = (1 − α) × Equal Weight + α × Demand Weight

Allocated Energy = Total Generation × Allocation Weight

### Budget Optimisation

Maximum Feasible Capacity = min(Rooftop Capacity, Budget / Cost per kW)

The optimiser evaluates three priorities:

- Budget First: Lowest-cost feasible installation meeting the generation target.
- Savings First: Maximum estimated financial benefit over the planning horizon.
- Climate First: Maximum feasible solar generation.

### Environmental Impact

Potential CO2 Avoided = Annual Solar Generation × Grid Emission Factor

Historical reference emission factor: 0.727 kg CO2/kWh, as documented by the project team.

## System Architecture

```mermaid
flowchart TD
    A[Community Inputs] --> D[Python Calculation Engines]
    B[OpenStreetMap Data] --> D
    C[NASA POWER Data] --> D
    D --> E[Rooftop and Shading Assessment]
    D --> F[Solar and Financial Modelling]
    D --> G[FairShare Allocation]
    D --> H[Budget Optimisation]
    D --> I[Environmental Impact]
    E --> J[FastAPI]
    F --> J
    G --> J
    H --> J
    I --> J
    J --> K[React Interactive Dashboard]
```

## Technology Stack

- Python 3.12
- React
- Vite
- FastAPI
- Uvicorn
- Streamlit
- Pandas
- NumPy
- Plotly
- Leaflet
- Shapely
- PyProj
- pvlib
- Pytest
- Git and GitHub

## Data Sources

- [NASA POWER](https://power.larc.nasa.gov/) – Solar irradiance.
- [OpenStreetMap](https://www.openstreetmap.org/) – Building footprint information.
- [Central Electricity Authority](https://cea.nic.in/) – Historical grid emission reference.
- [PM Surya Ghar](https://pmsuryaghar.gov.in/) – Residential solar subsidy reference.
- Synthetic household electricity consumption dataset.

Financial assumptions are configurable. Government subsidy eligibility and utility arrangements require independent verification.

## Installation and Execution

### Prerequisites

- Python 3.12
- Node.js 22 or compatible recent version
- Git

### Clone the Project

```bash
git clone -b final-integration https://github.com/melissadcouto/SOLARPACT.git
cd SOLARPACT
```

### Quick Start – Windows

Double-click `START-DEMO.bat` in the project directory.

Alternatively, execute the following commands in PowerShell:

```powershell
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements-api.txt
cd web
npm install
npm run build
cd ..
.venv\Scripts\python.exe scripts\run_demo.py
```

Open the application at:

http://127.0.0.1:8000

## Repository Structure

```text
SOLARPACT/
├── api.py
├── app.py
├── START-DEMO.bat
├── DEMO.md
├── requirements.txt
├── requirements-api.txt
├── engines/
├── data/
├── docs/
├── scripts/
├── tests/
├── ui/
└── web/
```

## Testing and Validation

The computational backend includes automated tests covering energy conservation, allocation strategies, financial reconciliation, capacity constraints, solar generation, shading and optimisation.

Run the test suite using:

```bash
python -m pip install pytest httpx
python -m pytest -q
```

## Sustainable Development Goals

- SDG 7 – Affordable and Clean Energy.
- SDG 11 – Sustainable Cities and Communities.
- SDG 13 – Climate Action.

## Limitations

- Rooftop feasibility estimates require professional structural verification.
- Historical irradiance does not guarantee future electricity generation.
- Household electricity consumption data is synthetic.
- Financial projections depend on configurable assumptions.
- Virtual Net Metering is simulated and does not perform actual utility billing.
- Shading estimates are approximate.
- Environmental estimates do not constitute a complete lifecycle assessment.

## Future Scope

- Real-time smart meter integration.
- Advanced rooftop and shading assessment.
- Battery storage optimisation.
- Dynamic energy credit redistribution.
- Utility and government programme integration.
- Community-scale pilot deployments.
- Expansion to additional geographical regions.

## Team HELIO X

| Member | Responsibilities |
|---|---|
| Melissa | Technical leadership, FairShare, budget optimisation, backend integration and testing |
| Irene | Solar analytics, financial modelling, seasonal shading and environmental impact |
| Aksa | Geospatial analysis, rooftop assessment, frontend and interactive visualisation |

## Our Vision

To make renewable energy not only technically feasible, but collectively accessible, financially sustainable and transparently shared.

**Built by Team HELIO X**

**Harnessing sunlight. Engineering tomorrow.**
