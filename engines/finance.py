
import math


def calculate_finance(
    capacity_kw,
    annual_generation_kwh,
    annual_demand_kwh,
    cost_per_kw,
    tariff,
    subsidy_inr=0.0,
    annual_maintenance_rate=0.01,
    credit_utilization=1.0,
    export_tariff=0.0,
    export_fraction=0.0
):
    """
    Calculate solar installation economics.

    Export parameters are optional.
    Default behaviour follows the original
    SOLARPACT financial architecture.

    All monetary values are in INR.
    All energy values are in kWh.
    """

    inputs = {
        "capacity_kw": capacity_kw,
        "annual_generation_kwh": annual_generation_kwh,
        "annual_demand_kwh": annual_demand_kwh,
        "cost_per_kw": cost_per_kw,
        "tariff": tariff,
        "subsidy_inr": subsidy_inr,
        "annual_maintenance_rate": annual_maintenance_rate,
        "credit_utilization": credit_utilization,
        "export_tariff": export_tariff,
        "export_fraction": export_fraction
    }

    # Validate all numerical inputs
    for name, value in inputs.items():

        if not math.isfinite(value):
            raise ValueError(f"{name} must be finite.")

        if value < 0:
            raise ValueError(f"{name} cannot be negative.")

    if cost_per_kw <= 0:
        raise ValueError("Cost per kW must be positive.")

    ratios = {
        "annual_maintenance_rate": annual_maintenance_rate,
        "credit_utilization": credit_utilization,
        "export_fraction": export_fraction
    }

    for name, value in ratios.items():

        if not 0 <= value <= 1:
            raise ValueError(
                f"{name} must be between 0 and 1."
            )

    # Installation cost
    gross_cost = capacity_kw * cost_per_kw

    if subsidy_inr > gross_cost:
        raise ValueError(
            "Subsidy cannot exceed installation cost."
        )

    net_cost = gross_cost - subsidy_inr

    # Electricity utilized by the community
    utilized_energy = min(
        annual_generation_kwh * credit_utilization,
        annual_demand_kwh
    )

    # Remaining electricity
    surplus_energy = max(
        0.0,
        annual_generation_kwh - utilized_energy
    )

    # Eligible compensated grid export
    exported_energy = (
        surplus_energy * export_fraction
    )

    uncompensated_energy = (
        surplus_energy - exported_energy
    )

    # Savings from electricity consumption
    consumption_savings = utilized_energy * tariff

    # Revenue from compensated grid export
    export_revenue = exported_energy * export_tariff

    # Total annual financial benefit
    gross_savings = (
        consumption_savings + export_revenue
    )

    # Annual maintenance expenditure
    maintenance = (
        gross_cost * annual_maintenance_rate
    )

    # Annual and monthly net savings
    net_savings = gross_savings - maintenance

    monthly_savings = net_savings / 12

    # Simple payback period
    if net_savings > 0:
        payback = net_cost / net_savings
    else:
        payback = None

    return {
        "gross_cost_inr": gross_cost,
        "subsidy_inr": subsidy_inr,
        "net_cost_inr": net_cost,

        "annual_utilized_energy_kwh": utilized_energy,
        "annual_surplus_energy_kwh": surplus_energy,
        "annual_exported_energy_kwh": exported_energy,
        "annual_uncompensated_energy_kwh":
            uncompensated_energy,

        "annual_consumption_savings_inr":
            consumption_savings,

        "annual_export_revenue_inr": export_revenue,

        "annual_gross_savings_inr": gross_savings,
        "annual_maintenance_inr": maintenance,
        "annual_net_savings_inr": net_savings,
        "monthly_net_savings_inr": monthly_savings,

        "payback_years": payback
    }

def compare_financial_scenarios(
    capacity_kw,
    annual_generation_kwh,
    annual_demand_kwh,
    cost_per_kw,
    tariff,
    subsidy_inr=0.0,
    annual_maintenance_rate=0.01,
    self_consumption_fraction=0.60,
    export_tariff=0.0,
    export_fraction=1.0,
    vnm_credit_utilization=0.90
):
    """
    Compare three hypothetical solar billing scenarios.

    These scenarios do not establish regulatory
    eligibility or guarantee financial returns.
    """

    common = {
        "capacity_kw": capacity_kw,
        "annual_generation_kwh": annual_generation_kwh,
        "annual_demand_kwh": annual_demand_kwh,
        "cost_per_kw": cost_per_kw,
        "tariff": tariff,
        "subsidy_inr": subsidy_inr,
        "annual_maintenance_rate":
            annual_maintenance_rate
    }

    # Scenario 1: Self-consumption only
    self_consumption = calculate_finance(
        **common,
        credit_utilization=self_consumption_fraction,
        export_tariff=0.0,
        export_fraction=0.0
    )

    # Scenario 2: Compensated grid export
    grid_export = calculate_finance(
        **common,
        credit_utilization=self_consumption_fraction,
        export_tariff=export_tariff,
        export_fraction=export_fraction
    )

    # Scenario 3: Simulated virtual net metering
    virtual_net_metering = calculate_finance(
        **common,
        credit_utilization=vnm_credit_utilization,
        export_tariff=0.0,
        export_fraction=0.0
    )

    return {
        "self_consumption": self_consumption,
        "grid_export": grid_export,
        "virtual_net_metering": virtual_net_metering
    }
