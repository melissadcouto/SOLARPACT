"""
SOLARPACT - FairShare Energy Allocation Engine
Team HELIO X

Distributes shared solar generation among households
using equal, demand-based and hybrid allocation.
"""

import numpy as np
import pandas as pd


def allocate_energy(
    households,
    monthly_generation_kwh,
    tariff,
    strategy="smart",
    alpha=0.5,
    credit_utilization=1.0,
):
    """
    Calculate household-level solar energy allocation.

    Parameters
    ----------
    households : pandas.DataFrame
        Household IDs and monthly electricity consumption.
    monthly_generation_kwh : float
        Available monthly solar generation in kWh.
    tariff : float
        Electricity tariff in INR per kWh.
    strategy : str
        equal, demand, or smart.
    alpha : float
        Demand-based weight in SmartShare (0 to 1).
    credit_utilization : float
        Fraction of allocated energy eligible for utilization.

    Returns
    -------
    pandas.DataFrame
        Household allocations, savings and demand coverage.
    """

    # 1. Validate household data
    required_columns = {
        "household_id",
        "monthly_consumption_kwh",
    }

    if not isinstance(households, pd.DataFrame):
        raise ValueError("Households must be a DataFrame.")

    if households.empty:
        raise ValueError("At least one household is required.")

    if not required_columns.issubset(households.columns):
        raise ValueError("Required household columns are missing.")

    result = households[
        ["household_id", "monthly_consumption_kwh"]
    ].copy()

    if result["household_id"].isna().any():
        raise ValueError("Household IDs cannot be missing.")

    if result["household_id"].duplicated().any():
        raise ValueError("Household IDs must be unique.")

    try:
        demand = pd.to_numeric(
            result["monthly_consumption_kwh"],
            errors="raise",
        ).to_numpy(dtype=float)

    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("Consumption must be numeric.") from exc

    if not np.isfinite(demand).all():
        raise ValueError("Consumption must be finite.")

    if (demand < 0).any():
        raise ValueError("Consumption cannot be negative.")

    result["monthly_consumption_kwh"] = demand

    # 2. Validate numerical parameters
    try:
        monthly_generation_kwh = float(monthly_generation_kwh)
        tariff = float(tariff)
        alpha = float(alpha)
        credit_utilization = float(credit_utilization)

    except (ValueError, TypeError, OverflowError) as exc:
        raise ValueError("Parameters must be numeric.") from exc

    values = [
        monthly_generation_kwh,
        tariff,
        alpha,
        credit_utilization,
    ]

    if not np.isfinite(values).all():
        raise ValueError("Parameters must be finite.")

    if monthly_generation_kwh < 0:
        raise ValueError("Generation cannot be negative.")

    if tariff < 0:
        raise ValueError("Tariff cannot be negative.")

    if not 0 <= alpha <= 1:
        raise ValueError("Alpha must be between 0 and 1.")

    if not 0 <= credit_utilization <= 1:
        raise ValueError(
            "Credit utilization must be between 0 and 1."
        )

    if strategy not in ("equal", "demand", "smart"):
        raise ValueError("Unknown allocation strategy.")

    # 3. Calculate allocation weights
    n = len(result)
    total_demand = demand.sum()

    if not np.isfinite(total_demand):
        raise ValueError("Total demand must be finite.")

    equal_weights = np.full(n, 1.0 / n)

    if total_demand > 0:
        demand_weights = demand / total_demand
    else:
        demand_weights = equal_weights.copy()

    if strategy == "equal":
        weights = equal_weights

    elif strategy == "demand":
        weights = demand_weights

    else:
        weights = (
            (1 - alpha) * equal_weights
            + alpha * demand_weights
        )

    # Normalize weights for numerical consistency
    weights = weights / weights.sum()

    # 4. Allocate available solar generation
    allocated = monthly_generation_kwh * weights

    # 5. Calculate usable energy and surplus
    utilized = np.minimum(
        allocated * credit_utilization,
        demand,
    )

    surplus = allocated - utilized

    # 6. Calculate financial benefits
    savings = utilized * tariff

    # 7. Calculate household demand coverage
    coverage = np.divide(
        utilized,
        demand,
        out=np.zeros_like(demand),
        where=demand > 0,
    ) * 100

    # 8. Prepare output table
    result["allocation_pct"] = weights * 100
    result["allocated_kwh"] = allocated
    result["utilized_kwh"] = utilized
    result["surplus_kwh"] = surplus
    result["monthly_savings_inr"] = savings
    result["demand_coverage_pct"] = coverage

    return result
