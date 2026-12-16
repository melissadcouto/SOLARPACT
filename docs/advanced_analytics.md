
# SOLARPACT — Advanced Scientific and Financial Analytics

Developed by Irene | Team HELIO X

## 1. Overview

SOLARPACT extends conventional rooftop solar feasibility
assessment with two additional analytical capabilities:

- Financial risk and sensitivity analysis.
- Seasonal energy balance and demand coverage.

These modules are independent of the frontend and reuse
the existing scientific and financial engines.

## 2. Financial Sensitivity Analysis

File: engines/sensitivity.py

Function: analyze_sensitivity()

### Objective

Evaluate how changes in installation costs, solar
generation and electricity tariffs affect financial
feasibility and investment recovery.

### Default Scenarios

| Parameter | Optimistic | Baseline | Conservative |
|---|---:|---:|---:|
| Installation cost | -10% | 0% | +15% |
| Solar generation | +10% | 0% | -15% |
| Electricity tariff | +10% | 0% | -10% |

These percentages are illustrative stress-test assumptions,
not statistically derived predictions.

### Methodology

Each scenario modifies the relevant baseline inputs
and reuses the existing calculate_finance() engine.

Capacity, annual demand, subsidy, maintenance rate,
credit utilization and export assumptions remain constant.

The engine also evaluates each parameter independently
using a configurable sensitivity range, defaulting to 10%.

Parameters are ranked by their impact on annual net savings.

### Outputs

- Optimistic, baseline and conservative scenarios.
- Gross and net installation costs.
- Annual and monthly net savings.
- Simple payback periods.
- Changes relative to the baseline.
- Individual parameter sensitivity.
- Minimum and maximum finite payback.
- Scenarios without positive financial payback.
- Most sensitive parameter.

### Demonstration

System capacity: 10 kWp
Annual generation: 14134.27575 kWh
Annual demand: 10000 kWh
Installation cost: INR 55000/kWp
Electricity tariff: INR 7/kWh
Annual maintenance: 1%
Subsidy: INR 0
Export compensation: Disabled

| Scenario | Gross investment | Annual net savings | Payback |
|---|---:|---:|---:|
| Optimistic | 495000 | 72050 | 6.87 years |
| Baseline | 550000 | 64500 | 8.53 years |
| Conservative | 632500 | 56675 | 11.16 years |

Electricity tariff is the most sensitive parameter
for annual savings in this demonstration.

Generation sensitivity is zero because generation
already exceeds annual demand and surplus electricity
does not receive compensation.

### Limitations

- Not a probabilistic risk assessment.
- No inflation or discounted cash flow.
- No long-term electricity tariff forecasting.
- Simple payback is not a guaranteed recovery period.
- Fixed subsidy assumptions must remain valid across
  all scenarios.
- Annual matching does not represent hourly electricity
  consumption or actual utility settlement.

## 3. Seasonal Energy Balance

File: engines/seasonal_balance.py

Function: calculate_seasonal_balance()

### Objective

Identify seasonal mismatches between rooftop solar
generation and community electricity demand.

The engine accepts either constant monthly demand
or a variable 12-month demand profile.

### Input Data

Monthly generation is obtained from the existing
calculate_generation() engine.

Required columns:

- month
- generation_kwh

Optional monthly demand profile:

- month
- demand_kwh

Shading-adjusted generation can be supplied directly.
Shading losses must not be applied a second time.

### Methodology

For each month:

Creditable generation =
    Generation * Credit utilization

Utilized energy =
    min(Creditable generation, Demand)

Energy deficit =
    Demand - Utilized energy

Remaining generation =
    Generation - Utilized energy

Simulated compensated export =
    Remaining generation * Export fraction

Uncompensated energy =
    Remaining generation - Compensated export

Demand coverage (%) =
    Utilized energy / Demand * 100

Estimated grid dependency (%) =
    Energy deficit / Demand * 100

Gross electricity savings =
    Utilized energy * Retail tariff
    + Compensated export * Export tariff

Percentage indicators return zero when demand is zero.

### Annual Reconciliation

Annual generation =
    Annual utilized energy + Annual surplus

Annual demand =
    Annual utilized energy + Annual deficit

Annual surplus =
    Annual compensated export + Annual uncompensated energy

Annual demand coverage is calculated using total
annual utilized energy divided by total annual demand,
rather than averaging monthly percentages.

### Outputs

- Monthly generation and demand.
- Monthly utilized energy.
- Monthly energy surplus and deficit.
- Monthly demand coverage.
- Estimated grid dependency.
- Simulated export compensation.
- Monthly gross electricity savings.
- Annual energy balance.
- Strongest and weakest generation months.
- Number of surplus and deficit months.
- Number of months with complete demand coverage.

### Demonstration

Dataset: NASA POWER Bengaluru 2025
System capacity: 10 kWp
Performance ratio: 0.75
Monthly community demand: 1200 kWh
Credit utilization: 1.0
Additional shading: None

Expected results:

- Annual generation: 14134.27575 kWh
- Annual demand: 14400 kWh
- Strongest generation month: March
- Weakest generation month: November
- Months with surplus: 5
- Months with deficit: 7
- Months fully covered: 5

### Limitations

- Monthly energy matching, not hourly load simulation.
- No battery storage modelling.
- No inter-month credit carryover.
- No verified utility billing or settlement simulation.
- Export compensation is configurable and illustrative.
- Gross savings exclude maintenance costs.
- Estimated deficits are not measured grid imports.
- Remaining generation is not necessarily physical
  grid export.
- Zero-demand coverage is represented as zero by
  convention and should be displayed as not applicable
  where appropriate.

## 4. Relationship to Existing Finance Engine

The original finance engine performs annual energy
matching, whereas seasonal balance performs monthly
energy matching.

These approaches can produce different savings estimates.

Seasonal gross savings must not be presented as annual
net savings without accounting for maintenance and
consistent financial assumptions.

Both models should be labelled clearly in the dashboard.

## 5. Automated Testing

Financial sensitivity tests:

tests/test_sensitivity.py

Seasonal energy balance tests:

tests/test_seasonal_balance.py

Test coverage includes:

- Baseline consistency.
- Scenario calculations.
- Parameter sensitivity.
- Zero generation and zero demand.
- Export compensation.
- Variable monthly demand.
- Invalid numerical inputs.
- Missing and duplicate monthly records.
- Energy conservation.
- NASA POWER dataset integration.
- Input DataFrame preservation.

Run tests using:

    python -m pytest tests/test_sensitivity.py -v
    python -m pytest tests/test_seasonal_balance.py -v
    python -m pytest -q

## 6. Recommended Dashboard Integration

Financial sensitivity:

- Three financial scenario cards.
- Payback comparison chart.
- Annual savings comparison chart.
- Parameter sensitivity bar chart.

Seasonal energy balance:

- Monthly generation versus demand chart.
- Monthly demand coverage chart.
- Monthly surplus and deficit chart.
- Annual coverage and estimated grid dependency.
- Strongest and weakest generation month indicators.

## 7. Scientific and Regulatory Disclaimer

SOLARPACT provides indicative solar feasibility,
financial and environmental estimates.

Results depend on dataset quality, structural geometry,
height assumptions, electricity demand, installation
costs and regulatory eligibility.

Actual electricity tariffs, subsidies, export
compensation and virtual net metering eligibility
require confirmation from relevant authorities.

These analytical modules support feasibility assessment
and scenario comparison rather than guaranteed outcomes.
