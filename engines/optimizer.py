"""
SOLARPACT - Budget Optimisation Engine
Team HELIO X

Evaluates feasible rooftop solar capacities and
recommends budget, savings and climate priorities.
"""

import numpy as np
import pandas as pd


def optimize_capacity(
    max_capacity_kw,
    budget_inr,
    cost_per_kw,
    annual_demand_kwh,
    annual_yield_kwh_per_kw,
    tariff,
    target_annual_generation_kwh=None,
    annual_maintenance_rate=0.01,
    credit_utilization=1.0,
    horizon_years=10,
    step_kw=0.5,
):
    """Evaluate feasible solar installation capacities."""

    # 1. Validate numerical inputs
    try:
        (
            max_capacity_kw,
            budget_inr,
            cost_per_kw,
            annual_demand_kwh,
            annual_yield_kwh_per_kw,
            tariff,
            annual_maintenance_rate,
            credit_utilization,
            horizon_years,
            step_kw,
        ) = map(float, [
            max_capacity_kw,
            budget_inr,
            cost_per_kw,
            annual_demand_kwh,
            annual_yield_kwh_per_kw,
            tariff,
            annual_maintenance_rate,
            credit_utilization,
            horizon_years,
            step_kw,
        ])

        if target_annual_generation_kwh is not None:
            target_annual_generation_kwh = float(
                target_annual_generation_kwh
            )

    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("Inputs must be numeric.") from exc

    values = [
        max_capacity_kw,
        budget_inr,
        cost_per_kw,
        annual_demand_kwh,
        annual_yield_kwh_per_kw,
        tariff,
        annual_maintenance_rate,
        credit_utilization,
        horizon_years,
        step_kw,
    ]

    if not np.isfinite(values).all():
        raise ValueError("Inputs must be finite.")

    if any(value < 0 for value in values):
        raise ValueError("Inputs cannot be negative.")

    if cost_per_kw <= 0:
        raise ValueError("Cost per kW must be positive.")

    if step_kw <= 0:
        raise ValueError("Capacity step must be positive.")

    if horizon_years <= 0:
        raise ValueError("Analysis horizon must be positive.")

    if not 0 <= annual_maintenance_rate <= 1:
        raise ValueError("Invalid maintenance rate.")

    if not 0 <= credit_utilization <= 1:
        raise ValueError("Invalid credit utilization.")

    if target_annual_generation_kwh is not None:
        if (
            not np.isfinite(target_annual_generation_kwh)
            or target_annual_generation_kwh < 0
        ):
            raise ValueError("Invalid generation target.")

    warnings = []

    # 2. Determine maximum feasible capacity
    affordable_capacity = budget_inr / cost_per_kw

    feasible_capacity = min(
        max_capacity_kw,
        affordable_capacity,
    )

    if affordable_capacity < max_capacity_kw:
        warnings.append(
            "Installation capacity is limited by budget."
        )

    elif max_capacity_kw < affordable_capacity:
        warnings.append(
            "Installation capacity is limited by rooftop area."
        )

    if feasible_capacity == 0:
        warnings.append(
            "No positive installation capacity is feasible."
        )

    # 3. Generate feasible capacity candidates
    candidate_count = feasible_capacity / step_kw

    if not np.isfinite(candidate_count) or candidate_count > 100000:
        raise ValueError(
            "Too many capacity candidates. Increase step_kw."
        )

    capacities = np.arange(
        int(np.floor(candidate_count)) + 1,
        dtype=float,
    ) * step_kw

    capacities = capacities[
        capacities <= feasible_capacity
    ]

    # Include the exact maximum feasible capacity.
    capacities = np.unique(
        np.append(capacities, feasible_capacity)
    )

    # 4. Calculate financial and energy performance
    investment = capacities * cost_per_kw

    generation = (
        capacities * annual_yield_kwh_per_kw
    )

    utilized_energy = np.minimum(
        generation * credit_utilization,
        annual_demand_kwh,
    )

    gross_savings = utilized_energy * tariff

    maintenance = (
        investment * annual_maintenance_rate
    )

    net_savings = gross_savings - maintenance

    horizon_net_benefit = (
        net_savings * horizon_years - investment
    )

    payback = np.divide(
        investment,
        net_savings,
        out=np.full_like(investment, np.nan),
        where=net_savings > 0,
    )

    if not np.isfinite([
        investment,
        generation,
        net_savings,
        horizon_net_benefit,
    ]).all():
        raise ValueError("Calculated values exceed numeric limits.")

    candidates = pd.DataFrame({
        "capacity_kw": capacities,
        "investment_inr": investment,
        "annual_generation_kwh": generation,
        "annual_net_savings_inr": net_savings,
        "horizon_net_benefit_inr": horizon_net_benefit,
        "payback_years": payback,
    })

    def recommendation(row):
        """Convert a candidate row to a result dictionary."""
        result = row.to_dict()

        if pd.isna(result["payback_years"]):
            result["payback_years"] = None

        return result

    # 5. Budget First recommendation
    budget_first = None

    if target_annual_generation_kwh is None:
        warnings.append(
            "Set an annual generation target for Budget First."
        )

    else:
        eligible = candidates[
            candidates["annual_generation_kwh"]
            >= target_annual_generation_kwh
        ]

        if eligible.empty:
            warnings.append(
                "Generation target cannot be met within constraints."
            )

        else:
            best_budget = eligible.sort_values(
                ["investment_inr", "capacity_kw"]
            ).iloc[0]

            budget_first = recommendation(best_budget)

    # 6. Savings First recommendation
    best_savings = candidates.sort_values(
        ["horizon_net_benefit_inr", "investment_inr"],
        ascending=[False, True],
    ).iloc[0]

    savings_first = recommendation(best_savings)

    if savings_first["capacity_kw"] == 0:
        warnings.append(
            "No evaluated installation improves net financial "
            "benefit over the selected analysis horizon."
        )

    # 7. Climate First recommendation
    best_climate = candidates.sort_values(
        ["annual_generation_kwh", "investment_inr"],
        ascending=[False, True],
    ).iloc[0]

    climate_first = recommendation(best_climate)

    # 8. Return all recommendations
    return {
        "budget_first": budget_first,
        "savings_first": savings_first,
        "climate_first": climate_first,
        "candidates": candidates,
        "warnings": warnings,
    }
