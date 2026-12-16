
"""
SOLARPACT Seasonal Energy Balance Engine.

Estimates monthly solar demand coverage, surplus,
unmet demand and potential electricity savings.

Monthly energy matching is not equivalent to
hourly physical electricity imports or exports.
"""

import math
import calendar

import numpy as np
import pandas as pd


def calculate_seasonal_balance(
    monthly_generation,
    monthly_demand_kwh,
    tariff=7.0,
    credit_utilization=1.0,
    export_tariff=0.0,
    export_fraction=0.0,
):
    """
    Parameters
    ----------
    monthly_generation : pandas.DataFrame
        Contains month and generation_kwh columns.

    monthly_demand_kwh : float or pandas.DataFrame
        Constant monthly community demand, or a
        DataFrame containing month and demand_kwh.

    tariff : float
        Assumed retail electricity tariff in INR/kWh.

    credit_utilization : float
        Fraction of generation available for
        demand offset, between zero and one.

    export_tariff : float
        Assumed export compensation in INR/kWh.

    export_fraction : float
        Fraction of remaining generation eligible
        for simulated export compensation.

    Returns
    -------
    dict
        Monthly balance, annual summary and assumptions.
    """

    parameters = {
        "tariff": tariff,
        "credit_utilization": credit_utilization,
        "export_tariff": export_tariff,
        "export_fraction": export_fraction,
    }

    for name, value in parameters.items():
        if not math.isfinite(value):
            raise ValueError(
                f"{name} must be finite."
            )

        if value < 0:
            raise ValueError(
                f"{name} cannot be negative."
            )

    if not 0 <= credit_utilization <= 1:
        raise ValueError(
            "Credit utilization must be between 0 and 1."
        )

    if not 0 <= export_fraction <= 1:
        raise ValueError(
            "Export fraction must be between 0 and 1."
        )

    def validate_monthly_data(data, value_column):

        if not isinstance(data, pd.DataFrame):
            raise ValueError(
                "Monthly data must be a DataFrame."
            )

        required = {"month", value_column}

        if not required.issubset(data.columns):
            raise ValueError(
                f"Required columns: {required}"
            )

        frame = data[
            ["month", value_column]
        ].copy()

        for column in frame.columns:

            frame[column] = pd.to_numeric(
                frame[column],
                errors="coerce",
            )

        if not np.isfinite(
            frame.to_numpy(dtype=float)
        ).all():
            raise ValueError(
                "Monthly data must contain finite numbers."
            )

        if sorted(frame["month"].tolist()) != list(
            range(1, 13)
        ):
            raise ValueError(
                "Exactly one record for each month is required."
            )

        if (frame[value_column] < 0).any():
            raise ValueError(
                f"{value_column} cannot be negative."
            )

        frame["month"] = frame["month"].astype(int)

        return frame.sort_values(
            "month"
        ).reset_index(drop=True)

    # 1. Validate monthly generation

    balance = validate_monthly_data(
        monthly_generation,
        "generation_kwh",
    )

    # 2. Prepare community demand

    if isinstance(monthly_demand_kwh, pd.DataFrame):

        demand = validate_monthly_data(
            monthly_demand_kwh,
            "demand_kwh",
        )

        balance = balance.merge(
            demand,
            on="month",
            validate="one_to_one",
        )

        demand_model = "Monthly demand profile"

    else:

        demand = float(monthly_demand_kwh)

        if not math.isfinite(demand) or demand < 0:
            raise ValueError(
                "Monthly demand must be finite and non-negative."
            )

        balance["demand_kwh"] = demand

        demand_model = "Constant monthly demand"

    # 3. Calculate monthly energy balance

    balance["month_name"] = balance["month"].map(
        lambda month: calendar.month_abbr[month]
    )

    balance["creditable_generation_kwh"] = (
        balance["generation_kwh"]
        * credit_utilization
    )

    balance["utilized_kwh"] = np.minimum(
        balance["creditable_generation_kwh"],
        balance["demand_kwh"],
    )

    balance["deficit_kwh"] = (
        balance["demand_kwh"]
        - balance["utilized_kwh"]
    ).clip(lower=0)

    balance["surplus_kwh"] = (
        balance["generation_kwh"]
        - balance["utilized_kwh"]
    ).clip(lower=0)

    balance["exported_kwh"] = (
        balance["surplus_kwh"]
        * export_fraction
    )

    balance["uncompensated_kwh"] = (
        balance["surplus_kwh"]
        - balance["exported_kwh"]
    )

    # 4. Calculate monthly demand coverage

    balance["demand_coverage_pct"] = (
        balance["utilized_kwh"]
        .div(
            balance["demand_kwh"].replace(0, np.nan)
        )
        .mul(100)
        .fillna(0)
    )

    balance["grid_dependency_pct"] = (
        balance["deficit_kwh"]
        .div(
            balance["demand_kwh"].replace(0, np.nan)
        )
        .mul(100)
        .fillna(0)
    )

    # 5. Estimate monthly gross savings

    balance["consumption_savings_inr"] = (
        balance["utilized_kwh"] * tariff
    )

    balance["export_revenue_inr"] = (
        balance["exported_kwh"] * export_tariff
    )

    balance["gross_savings_inr"] = (
        balance["consumption_savings_inr"]
        + balance["export_revenue_inr"]
    )

    # 6. Calculate annual totals

    annual_generation = float(
        balance["generation_kwh"].sum()
    )

    annual_demand = float(
        balance["demand_kwh"].sum()
    )

    annual_utilized = float(
        balance["utilized_kwh"].sum()
    )

    annual_deficit = float(
        balance["deficit_kwh"].sum()
    )

    annual_surplus = float(
        balance["surplus_kwh"].sum()
    )

    annual_exported = float(
        balance["exported_kwh"].sum()
    )

    annual_uncompensated = float(
        balance["uncompensated_kwh"].sum()
    )

    strongest = balance.loc[
        balance["generation_kwh"].idxmax()
    ]

    weakest = balance.loc[
        balance["generation_kwh"].idxmin()
    ]

    annual_coverage = (
        annual_utilized / annual_demand * 100
        if annual_demand > 0
        else 0.0
    )

    annual_grid_dependency = (
        annual_deficit / annual_demand * 100
        if annual_demand > 0
        else 0.0
    )

    summary = {
        "annual_generation_kwh": annual_generation,
        "annual_demand_kwh": annual_demand,
        "annual_utilized_kwh": annual_utilized,
        "annual_deficit_kwh": annual_deficit,
        "annual_surplus_kwh": annual_surplus,
        "annual_exported_kwh": annual_exported,
        "annual_uncompensated_kwh": annual_uncompensated,

        "annual_demand_coverage_pct": annual_coverage,
        "annual_grid_dependency_pct": annual_grid_dependency,

        "annual_gross_savings_inr": float(
            balance["gross_savings_inr"].sum()
        ),

        "annual_consumption_savings_inr": float(
            balance["consumption_savings_inr"].sum()
        ),

        "annual_export_revenue_inr": float(
            balance["export_revenue_inr"].sum()
        ),

        "strongest_month": str(
            strongest["month_name"]
        ),

        "weakest_month": str(
            weakest["month_name"]
        ),

        "strongest_month_generation_kwh": float(
            strongest["generation_kwh"]
        ),

        "weakest_month_generation_kwh": float(
            weakest["generation_kwh"]
        ),

        "months_with_surplus": int(
            (balance["surplus_kwh"] > 1e-9).sum()
        ),

        "months_with_deficit": int(
            (balance["deficit_kwh"] > 1e-9).sum()
        ),

        "months_fully_covered": int(
            (
                (balance["deficit_kwh"] <= 1e-9)
                & (balance["demand_kwh"] > 0)
            ).sum()
        ),
    }

    return {
        "monthly_balance": balance,
        "summary": summary,
        "assumptions": {
            "demand_model": demand_model,
            "time_resolution": "Monthly",
            "tariff_inr_per_kwh": tariff,
            "credit_utilization": credit_utilization,
            "export_tariff_inr_per_kwh": export_tariff,
            "export_fraction": export_fraction,
            "battery_storage_modelled": False,
            "inter_month_credit_carryover": False,
            "hourly_matching": False,
            "maintenance_included": False,
            "export_compensation_verified": False,
        },
    }
