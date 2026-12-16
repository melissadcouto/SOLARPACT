"""
SOLARPACT - Community Solar Comparison Engine
Team HELIO X

Compares shared solar investment with individual
household solar ownership.
"""

import numpy as np
import pandas as pd


def compare_community(
    capacity_kw,
    households,
    annual_generation_kwh,
    cost_per_kw,
    tariff,
    individual_capacity_kw=3.0,
    community_subsidy_inr=0.0,
    individual_subsidy_inr=0.0,
    annual_maintenance_rate=0.01,
    credit_utilization=1.0,
):
    """Compare shared and individual solar scenarios."""

    # 1. Validate household information
    required = {
        "household_id",
        "monthly_consumption_kwh",
    }

    if not isinstance(households, pd.DataFrame):
        raise ValueError("Households must be a DataFrame.")

    if households.empty:
        raise ValueError("At least one household is required.")

    if not required.issubset(households.columns):
        raise ValueError("Required household columns missing.")

    if households["household_id"].isna().any():
        raise ValueError("Household IDs cannot be missing.")

    if households["household_id"].duplicated().any():
        raise ValueError("Household IDs must be unique.")

    try:
        demand = pd.to_numeric(
            households["monthly_consumption_kwh"],
            errors="raise",
        ).to_numpy(dtype=float)

        (
            capacity_kw,
            annual_generation_kwh,
            cost_per_kw,
            tariff,
            individual_capacity_kw,
            community_subsidy_inr,
            individual_subsidy_inr,
            annual_maintenance_rate,
            credit_utilization,
        ) = map(float, [
            capacity_kw,
            annual_generation_kwh,
            cost_per_kw,
            tariff,
            individual_capacity_kw,
            community_subsidy_inr,
            individual_subsidy_inr,
            annual_maintenance_rate,
            credit_utilization,
        ])

    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("Inputs must be numeric.") from exc

    values = [
        capacity_kw,
        annual_generation_kwh,
        cost_per_kw,
        tariff,
        individual_capacity_kw,
        community_subsidy_inr,
        individual_subsidy_inr,
        annual_maintenance_rate,
        credit_utilization,
    ]

    if not np.isfinite(values).all():
        raise ValueError("Inputs must be finite.")

    if any(value < 0 for value in values):
        raise ValueError("Inputs cannot be negative.")

    if not np.isfinite(demand).all() or (demand < 0).any():
        raise ValueError("Invalid household consumption.")

    if cost_per_kw <= 0:
        raise ValueError("Cost per kW must be positive.")

    if not 0 <= annual_maintenance_rate <= 1:
        raise ValueError("Invalid maintenance rate.")

    if not 0 <= credit_utilization <= 1:
        raise ValueError("Invalid credit utilization.")

    if capacity_kw == 0 and annual_generation_kwh > 0:
        raise ValueError("Zero capacity cannot generate energy.")

    n = len(households)
    annual_demands = demand * 12

    # 2. Handle unavailable solar yield
    if capacity_kw == 0:
        return {
            "household_count": n,
            "shared": None,
            "individual": None,
            "upfront_reduction_pct": None,
        }

    specific_yield = annual_generation_kwh / capacity_kw

    # Import Irene's finance engine when available.
    from engines.finance import calculate_finance

    # 3. Calculate shared solar finances
    shared_finance = calculate_finance(
        capacity_kw=capacity_kw,
        annual_generation_kwh=annual_generation_kwh,
        annual_demand_kwh=float(annual_demands.sum()),
        cost_per_kw=cost_per_kw,
        tariff=tariff,
        subsidy_inr=community_subsidy_inr,
        annual_maintenance_rate=annual_maintenance_rate,
        credit_utilization=credit_utilization,
    )

    shared_investment = shared_finance["net_cost_inr"] / n
    shared_savings = shared_finance["annual_net_savings_inr"] / n
    shared_capacity = capacity_kw / n

    shared = {
        "capacity_per_household_kw": shared_capacity,
        "investment_per_household_inr": shared_investment,
        "annual_generation_per_household_kwh":
            annual_generation_kwh / n,
        "monthly_generation_per_household_kwh":
            annual_generation_kwh / (12 * n),
        "annual_net_savings_per_household_inr":
            shared_savings,
        "monthly_net_savings_per_household_inr":
            shared_savings / 12,
        "payback_years":
            shared_finance["payback_years"],
        "cost_per_equivalent_kw_inr":
            shared_investment / shared_capacity,
    }

    # 4. Calculate individual solar finances
    individual_generation = (
        individual_capacity_kw * specific_yield
    )

    individual_results = []

    for annual_demand in annual_demands:
        finance = calculate_finance(
            capacity_kw=individual_capacity_kw,
            annual_generation_kwh=individual_generation,
            annual_demand_kwh=float(annual_demand),
            cost_per_kw=cost_per_kw,
            tariff=tariff,
            subsidy_inr=individual_subsidy_inr,
            annual_maintenance_rate=annual_maintenance_rate,
            credit_utilization=credit_utilization,
        )

        individual_results.append(finance)

    individual_investment = float(np.mean([
        item["net_cost_inr"]
        for item in individual_results
    ]))

    individual_savings = float(np.mean([
        item["annual_net_savings_inr"]
        for item in individual_results
    ]))

    individual = {
        "capacity_per_household_kw":
            individual_capacity_kw,
        "investment_per_household_inr":
            individual_investment,
        "annual_generation_per_household_kwh":
            individual_generation,
        "monthly_generation_per_household_kwh":
            individual_generation / 12,
        "annual_net_savings_per_household_inr":
            individual_savings,
        "monthly_net_savings_per_household_inr":
            individual_savings / 12,
        "payback_years":
            individual_investment / individual_savings
            if individual_savings > 0 else None,
        "cost_per_equivalent_kw_inr":
            individual_investment / individual_capacity_kw
            if individual_capacity_kw > 0 else None,
    }

    # 5. Calculate reduction in upfront investment
    upfront_reduction = None

    if individual_investment > 0:
        upfront_reduction = (
            1 - shared_investment / individual_investment
        ) * 100

    return {
        "household_count": n,
        "shared": shared,
        "individual": individual,
        "upfront_reduction_pct": upfront_reduction,
    }
