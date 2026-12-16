
"""
SOLARPACT - Main Application
Team HELIO X

Rooftop Solar Feasibility and Community
Decision Support System
"""

from pathlib import Path

import pandas as pd
import streamlit as st


st.set_page_config(
    page_title="SOLARPACT | HELIO X",
    page_icon="☀️",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
DATA_DIR = BASE_DIR / "data"


def load_solar_data():
    """Load cached monthly solar irradiance data."""

    path = DATA_DIR / "solar_bengaluru.csv"

    if not path.exists():
        raise FileNotFoundError(
            "Solar irradiance dataset is missing."
        )

    data = pd.read_csv(path)

    required = {
        "month",
        "ghi_kwh_m2_day",
        "days",
    }

    if not required.issubset(data.columns):
        raise ValueError(
            "Solar dataset has missing columns."
        )

    return data


def reconcile_finance(
    finance,
    fairshare,
    annual_generation,
):
    """
    Align financial savings with household energy credits.

    The primary FairShare model excludes export revenue.
    Financial export scenarios are calculated separately.
    """

    finance = finance.copy()

    potential_gross_savings = float(
        finance["annual_gross_savings_inr"]
    )

    potential_net_savings = float(
        finance["annual_net_savings_inr"]
    )

    annual_utilized_energy = float(
        fairshare["utilized_kwh"].sum()
    ) * 12

    annual_gross_savings = float(
        fairshare["monthly_savings_inr"].sum()
    ) * 12

    annual_maintenance = float(
        finance["annual_maintenance_inr"]
    )

    annual_net_savings = (
        annual_gross_savings - annual_maintenance
    )

    net_cost = float(finance["net_cost_inr"])

    annual_unutilized_energy = max(
        0.0,
        annual_generation - annual_utilized_energy,
    )

    allocation_efficiency = (
        annual_utilized_energy
        / annual_generation * 100
        if annual_generation > 0
        else 0.0
    )

    payback = (
        net_cost / annual_net_savings
        if annual_net_savings > 0
        else None
    )

    finance.update({
        "annual_utilized_energy_kwh":
            annual_utilized_energy,

        "annual_consumption_savings_inr":
            annual_gross_savings,

        "annual_gross_savings_inr":
            annual_gross_savings,

        "annual_net_savings_inr":
            annual_net_savings,

        "monthly_net_savings_inr":
            annual_net_savings / 12,

        "annual_surplus_energy_kwh":
            annual_unutilized_energy,

        "annual_exported_energy_kwh":
            0.0,

        "annual_uncompensated_energy_kwh":
            annual_unutilized_energy,

        "annual_export_revenue_inr":
            0.0,

        "payback_years":
            payback,

        "potential_annual_gross_savings_inr":
            potential_gross_savings,

        "potential_annual_net_savings_inr":
            potential_net_savings,

        "annual_savings_gap_inr":
            max(
                0.0,
                potential_gross_savings
                - annual_gross_savings,
            ),

        "annual_unutilized_energy_kwh":
            annual_unutilized_energy,

        "allocation_efficiency_pct":
            allocation_efficiency,
    })

    return finance


def reconcile_community(community, finance):
    """Align shared community savings with FairShare."""

    community = community.copy()

    if community["shared"] is None:
        return community

    household_count = community["household_count"]

    shared = community["shared"].copy()

    annual_savings_per_household = (
        finance["annual_net_savings_inr"]
        / household_count
    )

    shared.update({
        "annual_net_savings_per_household_inr":
            annual_savings_per_household,

        "monthly_net_savings_per_household_inr":
            annual_savings_per_household / 12,

        "payback_years":
            finance["payback_years"],
    })

    community["shared"] = shared

    return community


def resolve_shading(inputs):
    """
    Resolve optional monthly shading data.

    Accept either a prepared monthly shading DataFrame
    or projected building geometry supplied by the UI.
    """

    monthly_shading = inputs.get("monthly_shading")

    if monthly_shading is not None:
        return monthly_shading, "Provided monthly shading"

    shading_geometry = inputs.get("shading_geometry")

    if shading_geometry is None:
        return None, "Structural shading not modelled"

    from engines.shading import calculate_monthly_shading

    monthly_shading = calculate_monthly_shading(
        target_polygon=shading_geometry["target_polygon"],
        target_height_m=shading_geometry["target_height_m"],
        neighbours=shading_geometry["neighbours"],
        latitude=shading_geometry.get("latitude", 12.9716),
        longitude=shading_geometry.get("longitude", 77.5946),
        year=shading_geometry.get("year", 2025),
        direct_fraction=shading_geometry.get(
            "direct_fraction", 0.75
        ),
    )

    return monthly_shading, "Estimated structural shading"


def calculate_results(inputs, monthly_ghi, selected_priority=None):
    """Connect all SOLARPACT calculation engines."""

    from engines.roof import assess_roof
    from engines.solar import calculate_generation
    from engines.finance import (
        calculate_finance,
        compare_financial_scenarios,
    )
    from engines.impact import calculate_impact
    from engines.fairshare import allocate_energy
    from engines.community import compare_community
    from engines.optimizer import optimize_capacity

    households = inputs["households"]

    if households.empty:
        raise ValueError(
            "Please provide at least one household."
        )

    annual_demand = float(
        households["monthly_consumption_kwh"].sum()
    ) * 12

    # 1. Rooftop assessment

    roof = assess_roof(
        total_area_m2=inputs["total_area_m2"],
        usable_fraction=inputs["usable_fraction"],
        area_per_kw=inputs["area_per_kw"],
    )

    max_capacity = roof["max_capacity_kw"]

    # 2. Optional structural shading

    monthly_shading, shading_model = resolve_shading(
        inputs
    )

    # 3. Estimate shading-adjusted solar yield

    reference_solar = calculate_generation(
        capacity_kw=1.0,
        monthly_ghi=monthly_ghi,
        performance_ratio=inputs["performance_ratio"],
        monthly_shading=monthly_shading,
    )

    annual_yield = reference_solar[
        "annual_yield_kwh_per_kw"
    ]

    # 4. Optimise system capacity

    optimization = optimize_capacity(
        max_capacity_kw=max_capacity,
        budget_inr=inputs["budget_inr"],
        cost_per_kw=inputs["cost_per_kw"],
        annual_demand_kwh=annual_demand,
        annual_yield_kwh_per_kw=annual_yield,
        tariff=inputs["tariff"],
        target_annual_generation_kwh=inputs[
            "target_annual_generation_kwh"
        ],
        annual_maintenance_rate=inputs[
            "annual_maintenance_rate"
        ],
        credit_utilization=inputs[
            "credit_utilization"
        ],
        horizon_years=inputs["horizon_years"],
    )

    # 5. Interactive installation priority

    scenario_options = {
        "Budget First": "budget_first",
        "Savings First": "savings_first",
        "Climate First": "climate_first",
    }

    available_scenarios = [
        name
        for name, key in scenario_options.items()
        if optimization[key] is not None
    ]

    if not available_scenarios:
        raise ValueError(
            "No installation scenarios are available."
        )

    default_index = (
        available_scenarios.index("Savings First")
        if "Savings First" in available_scenarios
        else 0
    )

    if selected_priority is not None:
        if selected_priority not in available_scenarios:
            raise ValueError("Selected installation priority is unavailable.")
        selected_scenario = selected_priority
    else:
        selected_scenario = st.sidebar.radio(
            "Installation priority",
            options=available_scenarios,
            index=default_index,
            help=(
                "Choose whether to prioritise affordability, "
                "long-term financial benefit or solar generation."
            ),
            key="installation_priority",
        )

    selected = optimization[
        scenario_options[selected_scenario]
    ]

    capacity = float(selected["capacity_kw"])

    # 6. Solar generation

    solar = calculate_generation(
        capacity_kw=capacity,
        monthly_ghi=monthly_ghi,
        performance_ratio=inputs["performance_ratio"],
        monthly_shading=monthly_shading,
    )

    annual_generation = solar[
        "annual_generation_kwh"
    ]

    monthly_generation = solar[
        "average_monthly_generation_kwh"
    ]

    # 7. FairShare household allocation

    fairshare = allocate_energy(
        households=households,
        monthly_generation_kwh=monthly_generation,
        tariff=inputs["tariff"],
        strategy=inputs["strategy"],
        alpha=inputs["alpha"],
        credit_utilization=inputs[
            "credit_utilization"
        ],
    )

    # 8. Installation costs and subsidy safeguards

    gross_cost = capacity * inputs["cost_per_kw"]

    requested_subsidy = inputs[
        "community_subsidy_inr"
    ]

    requested_individual_subsidy = inputs[
        "individual_subsidy_inr"
    ]

    if requested_subsidy < 0:
        raise ValueError(
            "Community subsidy cannot be negative."
        )

    if requested_individual_subsidy < 0:
        raise ValueError(
            "Individual subsidy cannot be negative."
        )

    subsidy = min(
        requested_subsidy,
        gross_cost,
    )

    individual_gross_cost = (
        inputs["individual_capacity_kw"]
        * inputs["cost_per_kw"]
    )

    individual_subsidy = min(
        requested_individual_subsidy,
        individual_gross_cost,
    )

    # 9. Primary FairShare financial model

    finance = calculate_finance(
        capacity_kw=capacity,
        annual_generation_kwh=annual_generation,
        annual_demand_kwh=annual_demand,
        cost_per_kw=inputs["cost_per_kw"],
        tariff=inputs["tariff"],
        subsidy_inr=subsidy,
        annual_maintenance_rate=inputs[
            "annual_maintenance_rate"
        ],
        credit_utilization=inputs[
            "credit_utilization"
        ],
    )

    finance = reconcile_finance(
        finance=finance,
        fairshare=fairshare,
        annual_generation=annual_generation,
    )

    # 10. Alternative financial scenarios
    # These are separate pooled-demand simulations.
    # Their savings are not added to FairShare savings.

    self_consumption_fraction = inputs.get(
        "self_consumption_fraction", 0.60
    )

    export_tariff = inputs.get(
        "export_tariff", 0.0
    )

    export_fraction = inputs.get(
        "export_fraction", 1.0
    )

    vnm_credit_utilization = inputs.get(
        "vnm_credit_utilization",
        inputs["credit_utilization"],
    )

    financial_scenarios = compare_financial_scenarios(
        capacity_kw=capacity,
        annual_generation_kwh=annual_generation,
        annual_demand_kwh=annual_demand,
        cost_per_kw=inputs["cost_per_kw"],
        tariff=inputs["tariff"],
        subsidy_inr=subsidy,
        annual_maintenance_rate=inputs[
            "annual_maintenance_rate"
        ],
        self_consumption_fraction=self_consumption_fraction,
        export_tariff=export_tariff,
        export_fraction=export_fraction,
        vnm_credit_utilization=vnm_credit_utilization,
    )

    # 10b. Optional advanced analytics. These are independent
    # pooled-demand estimates, never added to FairShare savings.
    from engines.seasonal_balance import calculate_seasonal_balance
    from engines.sensitivity import analyze_sensitivity

    seasonal_balance = calculate_seasonal_balance(
        monthly_generation=solar["monthly_generation"],
        monthly_demand_kwh=annual_demand / 12,
        tariff=inputs["tariff"],
        credit_utilization=inputs["credit_utilization"],
        export_tariff=0.0,
        export_fraction=0.0,
    )

    # Sensitivity uses the baseline pooled annual financial model.
    # Main dashboard finance is FairShare-reconciled and may differ.
    try:
        sensitivity = analyze_sensitivity(
            capacity_kw=capacity,
            annual_generation_kwh=annual_generation,
            annual_demand_kwh=annual_demand,
            cost_per_kw=inputs["cost_per_kw"],
            tariff=inputs["tariff"],
            subsidy_inr=subsidy,
            annual_maintenance_rate=inputs[
                "annual_maintenance_rate"
            ],
            credit_utilization=inputs["credit_utilization"],
            export_tariff=0.0,
            export_fraction=0.0,
        )
    except ValueError as exc:
        # For example, a fixed subsidy may exceed a cheaper
        # optimistic installation. Keep the main plan usable.
        if "Subsidy exceeds scenario gross cost." not in str(exc):
            raise
        sensitivity = {
            "available": False,
            "reason": str(exc),
            "scenarios": {},
            "sensitivity": [],
        }
    else:
        sensitivity["available"] = True

    # 11. Environmental impact

    impact = calculate_impact(
        annual_generation_kwh=annual_generation,
        emission_factor=inputs["emission_factor"],
    )

    # 12. Community versus individual solar

    community = compare_community(
        capacity_kw=capacity,
        households=households,
        annual_generation_kwh=annual_generation,
        cost_per_kw=inputs["cost_per_kw"],
        tariff=inputs["tariff"],
        individual_capacity_kw=inputs[
            "individual_capacity_kw"
        ],
        community_subsidy_inr=subsidy,
        individual_subsidy_inr=individual_subsidy,
        annual_maintenance_rate=inputs[
            "annual_maintenance_rate"
        ],
        credit_utilization=inputs[
            "credit_utilization"
        ],
    )

    community = reconcile_community(
        community,
        finance,
    )

    # 13. Shading summary

    unshaded_generation = solar[
        "annual_unshaded_generation_kwh"
    ]

    shading_loss = solar[
        "annual_shading_loss_kwh"
    ]

    shading_loss_pct = (
        shading_loss / unshaded_generation * 100
        if unshaded_generation > 0
        else 0.0
    )

    shading = {
        "enabled": monthly_shading is not None,
        "model": shading_model,
        "monthly_shading": monthly_shading,
        "annual_unshaded_generation_kwh":
            unshaded_generation,
        "annual_shading_loss_kwh":
            shading_loss,
        "annual_shading_loss_pct":
            shading_loss_pct,
    }

    # 14. Record assumptions

    assumptions = {
        "selected_capacity_kw": capacity,
        "selected_scenario": selected_scenario,
        "annual_demand_kwh": annual_demand,
        "household_count": len(households),
        "tariff": inputs["tariff"],
        "cost_per_kw": inputs["cost_per_kw"],
        "performance_ratio": inputs[
            "performance_ratio"
        ],
        "credit_utilization": inputs[
            "credit_utilization"
        ],
        "emission_factor": inputs["emission_factor"],
        "community_subsidy_inr": subsidy,
        "individual_subsidy_inr": individual_subsidy,
        "allocation_strategy": inputs["strategy"],
        "alpha": inputs["alpha"],

        "shading_model": shading_model,

        "self_consumption_fraction":
            self_consumption_fraction,

        "export_tariff":
            export_tariff,

        "export_fraction":
            export_fraction,

        "vnm_credit_utilization":
            vnm_credit_utilization,

        "financial_model": (
            "Allocation-adjusted household credits, "
            "excluding export revenue."
        ),

        "financial_scenario_model": (
            "Separate hypothetical pooled-demand "
            "comparisons. These are not added to "
            "FairShare savings."
        ),

        "optimization_model": (
            "Pooled-demand planning estimates using "
            "the selected solar yield. Subsidies and "
            "individual allocation constraints are "
            "excluded from optimisation."
        ),

        "allocation_model": (
            "Average monthly generation and constant "
            "monthly household demand."
        ),

        "impact_model": (
            "Potential operational grid emissions avoided, "
            "assuming generated solar energy displaces "
            "grid energy. Not a lifecycle carbon assessment."
        ),

        "disclaimer": (
            "Preliminary feasibility estimates only. "
            "Shared solar credits and alternative financial "
            "scenarios are simulated. Actual eligibility, "
            "structural safety, tariffs and utility approval "
            "require verification."
        ),
    }

    # 15. Return dashboard-ready results

    return {
        "roof": roof,
        "solar": solar,
        "finance": finance,
        "impact": impact,
        "fairshare": fairshare,
        "community": community,
        "optimization": optimization,
        "assumptions": assumptions,
        "shading": shading,
        "financial_scenarios": financial_scenarios,
        "sensitivity": sensitivity,
        "seasonal_balance": seasonal_balance,
    }


def main():
    """Launch the SOLARPACT application."""

    try:
        from ui.fallback_dashboard import (
            render_inputs,
            render_dashboard,
        )

        monthly_ghi = load_solar_data()

        inputs = render_inputs()

        if inputs is None:
            return

        results = calculate_results(
            inputs,
            monthly_ghi,
        )

        render_dashboard(results)

    except ImportError as exc:
        st.title("SOLARPACT")
        st.info(
            "Application modules are still being integrated."
        )
        st.error(str(exc))

    except FileNotFoundError as exc:
        st.error(str(exc))

    except ValueError as exc:
        st.error(f"Input validation: {exc}")

    except Exception as exc:
        st.error("An application error occurred.")
        st.exception(exc)


if __name__ == "__main__":
    main()
