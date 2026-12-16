
import numpy as np
import pandas as pd


def calculate_generation(
    capacity_kw,
    monthly_ghi,
    performance_ratio=0.75,
    monthly_shading=None
):
    """
    Estimate monthly and annual solar generation.

    Parameters
    ----------
    capacity_kw : float
        Installed solar capacity in kWp.

    monthly_ghi : pandas.DataFrame
        Columns: month, ghi_kwh_m2_day, days.

    performance_ratio : float
        System efficiency factor excluding separately
        modelled structural shading losses.

    monthly_shading : pandas.DataFrame, optional
        Columns: month, shading_loss_fraction.

    Returns
    -------
    dict
        Monthly generation, annual generation,
        average monthly generation and annual yield.
    """

    # Validate numerical inputs
    if not np.isfinite(
        [capacity_kw, performance_ratio]
    ).all():
        raise ValueError("Inputs must be finite.")

    if capacity_kw < 0:
        raise ValueError("Capacity cannot be negative.")

    if not 0 <= performance_ratio <= 1:
        raise ValueError(
            "Performance ratio must be between 0 and 1."
        )

    # Validate irradiance dataset
    required = ["month", "ghi_kwh_m2_day", "days"]

    if not set(required).issubset(monthly_ghi.columns):
        raise ValueError("Missing required GHI columns.")

    df = monthly_ghi[required].copy()

    for column in required:
        df[column] = pd.to_numeric(
            df[column], errors="raise"
        )

    if not np.isfinite(df.to_numpy()).all():
        raise ValueError("Invalid irradiance data.")

    if sorted(df["month"].tolist()) != list(range(1, 13)):
        raise ValueError(
            "Dataset must contain each month exactly once."
        )

    if (df["ghi_kwh_m2_day"] < 0).any():
        raise ValueError("GHI cannot be negative.")

    if (
        (df["days"] < 28)
        | (df["days"] > 31)
        | (df["days"] % 1 != 0)
    ).any():
        raise ValueError("Invalid number of days.")

    df = df.sort_values("month").reset_index(drop=True)

    # Incorporate monthly structural shading
    if monthly_shading is None:

        df["shading_loss_fraction"] = 0.0

    else:

        required_shading = [
            "month",
            "shading_loss_fraction"
        ]

        if not set(required_shading).issubset(
            monthly_shading.columns
        ):
            raise ValueError("Missing shading columns.")

        shading = monthly_shading[
            required_shading
        ].copy()

        for column in required_shading:
            shading[column] = pd.to_numeric(
                shading[column], errors="raise"
            )

        if not np.isfinite(shading.to_numpy()).all():
            raise ValueError("Invalid shading values.")

        if sorted(shading["month"].tolist()) != list(
            range(1, 13)
        ):
            raise ValueError(
                "Shading must contain all 12 months."
            )

        if not shading[
            "shading_loss_fraction"
        ].between(0, 1).all():
            raise ValueError(
                "Shading losses must be between 0 and 1."
            )

        df = df.merge(
            shading,
            on="month",
            validate="one_to_one"
        )

    # Calculate monthly irradiation
    df["monthly_irradiation_kwh_m2"] = (
        df["ghi_kwh_m2_day"] * df["days"]
    )

    # Calculate specific yield without structural shading
    df["unshaded_yield_kwh_per_kw"] = (
        df["monthly_irradiation_kwh_m2"]
        * performance_ratio
    )

    # Apply structural shading losses
    df["yield_kwh_per_kw"] = (
        df["unshaded_yield_kwh_per_kw"]
        * (1 - df["shading_loss_fraction"])
    )

    # Calculate electricity generation
    df["unshaded_generation_kwh"] = (
        capacity_kw
        * df["unshaded_yield_kwh_per_kw"]
    )

    df["generation_kwh"] = (
        capacity_kw * df["yield_kwh_per_kw"]
    )

    df["shading_loss_kwh"] = (
        df["unshaded_generation_kwh"]
        - df["generation_kwh"]
    )

    # Annual results
    annual_generation = float(
        df["generation_kwh"].sum()
    )

    annual_yield = float(
        df["yield_kwh_per_kw"].sum()
    )

    annual_unshaded_generation = float(
        df["unshaded_generation_kwh"].sum()
    )

    annual_shading_loss = float(
        df["shading_loss_kwh"].sum()
    )

    return {
        "monthly_generation": df,
        "annual_generation_kwh": annual_generation,
        "average_monthly_generation_kwh":
            annual_generation / 12,
        "annual_yield_kwh_per_kw": annual_yield,
        "annual_unshaded_generation_kwh":
            annual_unshaded_generation,
        "annual_shading_loss_kwh":
            annual_shading_loss
    }
