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


def calculate_results(inputs, monthly_ghi):
    """Connect all SOLARPACT calculation engines."""

    from engines.roof import assess_roof
    from engines.solar import calculate_generation
    from engines.finance import calculate_finance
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

    # 2. Estimate solar yield per installed kWp
    reference_solar = calculate_generation(
        capacity_kw=1.0,
        monthly_ghi=monthly_ghi,
        performance_ratio=inputs["performance_ratio"],
    )

    annual_yield = reference_solar[
        "annual_yield_kwh_per_kw"
    ]

    # 3. Optimise system capacity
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

    # 4. Interactive installation priority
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

    # 5. Calculate solar generation
    solar = calculate_generation(
        capacity_kw=capacity,
        monthly_ghi=monthly_ghi,
        performance_ratio=inputs["performance_ratio"],
    )

    annual_generation = solar[
        "annual_generation_kwh"
    ]

    monthly_generation = solar[
        "average_monthly_generation_kwh"
    ]

    # 6. Financial analysis
    gross_cost = capacity * inputs["cost_per_kw"]

    subsidy = min(
        inputs["community_subsidy_inr"],
        gross_cost,
    )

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

    # 7. Environmental impact
    impact = calculate_impact(
        annual_generation_kwh=annual_generation,
        emission_factor=inputs["emission_factor"],
    )

    # 8. FairShare energy allocation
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

    # 9. Community versus individual solar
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
        individual_subsidy_inr=inputs[
            "individual_subsidy_inr"
        ],
        annual_maintenance_rate=inputs[
            "annual_maintenance_rate"
        ],
        credit_utilization=inputs[
            "credit_utilization"
        ],
    )

    # 10. Record assumptions for transparency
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
        "allocation_strategy": inputs["strategy"],
        "alpha": inputs["alpha"],
        "disclaimer": (
            "Preliminary feasibility estimates only. "
            "Shared solar credits are simulated. "
            "Actual eligibility, structural safety and "
            "utility approval require verification."
        ),
    }

    # 11. Return dashboard-ready results
    return {
        "roof": roof,
        "solar": solar,
        "finance": finance,
        "impact": impact,
        "fairshare": fairshare,
        "community": community,
        "optimization": optimization,
        "assumptions": assumptions,
    }


def main():
    """Launch the SOLARPACT application."""

    try:
        from ui.dashboard import (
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
