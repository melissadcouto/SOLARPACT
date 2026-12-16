
# SOLARPACT — Advanced Analytics Integration Guide

Author: Irene
Team: HELIO X
Source branch: solar-analytics

## 1. Required Files

Engines:

- engines/sensitivity.py
- engines/seasonal_balance.py

Tests:

- tests/test_sensitivity.py
- tests/test_seasonal_balance.py

Documentation:

- docs/advanced_analytics.md
- docs/advanced_analytics_integration.md

No additional Python dependencies are required.

## 2. Import the Engines

Add the following imports to the application
integration layer:

```python
from engines.sensitivity import analyze_sensitivity
from engines.seasonal_balance import calculate_seasonal_balance
```

## 3. Calculate Advanced Analytics

Use the final selected system capacity and the
existing shading-adjusted solar generation results.

The following helper can be adapted to the new
application architecture.

```python
def calculate_advanced_analytics(
    inputs,
    capacity_kw,
    solar,
):
    monthly_demand = float(
        inputs["households"][
            "monthly_consumption_kwh"
        ].sum()
    )

    annual_demand = monthly_demand * 12

    tariff = inputs["tariff"]

    credit_utilization = inputs.get(
        "credit_utilization", 1.0
    )

    export_tariff = inputs.get(
        "export_tariff", 0.0
    )

    export_fraction = inputs.get(
        "export_fraction", 0.0
    )

    seasonal_balance = calculate_seasonal_balance(
        monthly_generation=solar["monthly_generation"],
        monthly_demand_kwh=monthly_demand,
        tariff=tariff,
        credit_utilization=credit_utilization,
        export_tariff=export_tariff,
        export_fraction=export_fraction,
    )

    sensitivity = analyze_sensitivity(
        capacity_kw=capacity_kw,
        annual_generation_kwh=solar[
            "annual_generation_kwh"
        ],
        annual_demand_kwh=annual_demand,
        cost_per_kw=inputs["cost_per_kw"],
        tariff=tariff,
        subsidy_inr=inputs.get(
            "community_subsidy_inr", 0.0
        ),
        annual_maintenance_rate=inputs.get(
            "annual_maintenance_rate", 0.01
        ),
        credit_utilization=credit_utilization,
        export_tariff=export_tariff,
        export_fraction=export_fraction,
    )

    return {
        "sensitivity": sensitivity,
        "seasonal_balance": seasonal_balance,
    }
```

The selected capacity, subsidy and export assumptions
must match those used by the main finance engine.

If a fixed subsidy exceeds the gross cost in a
sensitivity scenario, the engine raises ValueError.
Handle this with a clear user-facing warning rather
than silently changing the subsidy.

## 4. Extend the Results Dictionary

After the existing solar calculations:

```python
advanced = calculate_advanced_analytics(
    inputs,
    capacity_kw,
    solar,
)

results.update(advanced)
```

Adapt variable names to the current application.

## 5. Financial Sensitivity Dashboard

Suggested section title:

Financial Risk and Sensitivity

```python
sensitivity = results["sensitivity"]

optimistic = sensitivity["optimistic"]
baseline = sensitivity["baseline"]
conservative = sensitivity["conservative"]
```

Each scenario provides:

- gross_cost_inr
- net_cost_inr
- annual_net_savings_inr
- monthly_net_savings_inr
- payback_years
- savings_change_pct
- payback_change_years

Display None payback values as:

"No positive payback under these assumptions"

### Scenario Comparison DataFrame

```python
import pandas as pd

scenario_df = pd.DataFrame([
    {
        "Scenario": name.title(),
        "Investment (INR)": item["net_cost_inr"],
        "Annual Savings (INR)": item[
            "annual_net_savings_inr"
        ],
        "Payback (Years)": item["payback_years"],
    }
    for name, item
    in sensitivity["scenarios"].items()
])
```

### Parameter Sensitivity Chart

```python
sensitivity_df = pd.DataFrame(
    sensitivity["sensitivity"]
)
```

Use:

- parameter
- savings_impact_inr
- low_annual_savings_inr
- high_annual_savings_inr

The savings impact measures the difference between
the low and high parameter scenarios.

It is not a probability of financial loss.

## 6. Seasonal Energy Balance Dashboard

Suggested section title:

Seasonal Solar Performance

```python
seasonal = results["seasonal_balance"]

monthly = seasonal["monthly_balance"]
summary = seasonal["summary"]
```

### Recommended Summary Metrics

- annual_demand_coverage_pct
- annual_grid_dependency_pct
- annual_surplus_kwh
- annual_deficit_kwh
- strongest_month
- weakest_month
- months_fully_covered

### Monthly Generation Versus Demand

Use the following columns:

```python
generation_chart = monthly[
    [
        "month_name",
        "generation_kwh",
        "demand_kwh",
    ]
]
```

### Monthly Surplus and Deficit

```python
balance_chart = monthly[
    [
        "month_name",
        "surplus_kwh",
        "deficit_kwh",
    ]
]
```

### Monthly Demand Coverage

```python
coverage_chart = monthly[
    [
        "month_name",
        "demand_coverage_pct",
        "grid_dependency_pct",
    ]
]
```

Preserve chronological month order.

When demand is zero, display coverage and grid
dependency as not applicable where appropriate.

## 7. Mandatory Display Notes

Financial sensitivity:

"Illustrative financial stress-test scenarios,
not guaranteed financial outcomes."

Seasonal energy balance:

"Estimated monthly energy matching. Deficits and
surpluses do not represent measured grid imports
or exports."

Seasonal gross savings exclude maintenance.

Annual financial savings and monthly-matched
seasonal savings may differ.

Do not apply shading losses twice.

Do not imply verified subsidy, export tariff or
virtual net metering eligibility.

## 8. Integration Acceptance Checks

- Baseline sensitivity results match the existing
  finance engine under identical assumptions.
- All charts update when system capacity changes.
- Seasonal generation totals match the solar engine.
- Monthly demand totals match household inputs.
- Shading-adjusted generation is used consistently.
- Zero generation and zero demand do not crash the UI.
- Unavailable payback is displayed appropriately.
- Invalid sensitivity scenarios are handled.
- Monthly chart order is January to December.
- Existing allocation and optimization remain functional.

## 9. Testing

Run:

    python -m pytest tests/test_sensitivity.py -v

    python -m pytest tests/test_seasonal_balance.py -v

    python -m pytest -q

Launch the integrated application:

    python -m streamlit run app.py

Complete final acceptance testing after the
redesigned frontend has been integrated.
