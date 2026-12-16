"""
SOLARPACT - Application Integration Tests
Team HELIO X
"""

import importlib

import pandas as pd
import pytest


@pytest.fixture
def application(monkeypatch):
    """Check whether all required engines are available."""

    required_engines = {
        "engines.roof": "assess_roof",
        "engines.solar": "calculate_generation",
        "engines.finance": "calculate_finance",
        "engines.impact": "calculate_impact",
        "engines.fairshare": "allocate_energy",
        "engines.community": "compare_community",
        "engines.optimizer": "optimize_capacity",
    }

    for module_name, function_name in required_engines.items():
        module = importlib.import_module(module_name)

        if not hasattr(module, function_name):
            pytest.skip(
                f"Awaiting implementation: "
                f"{module_name}.{function_name}"
            )

    import app

    return app


@pytest.fixture
def monthly_ghi():
    """Synthetic irradiance data for repeatable tests."""

    return pd.DataFrame({
        "month": list(range(1, 13)),
        "ghi_kwh_m2_day": [
            5.0, 5.5, 6.0, 6.2,
            5.8, 4.5, 4.2, 4.3,
            4.8, 5.0, 4.8, 4.7,
        ],
        "days": [
            31, 28, 31, 30,
            31, 30, 31, 31,
            30, 31, 30, 31,
        ],
    })


@pytest.fixture
def inputs():
    """Standard community test configuration."""

    return {
        "total_area_m2": 300.0,
        "usable_fraction": 0.65,
        "area_per_kw": 8.0,

        "households": pd.DataFrame({
            "household_id": [
                "H01", "H02", "H03",
                "H04", "H05",
            ],
            "monthly_consumption_kwh": [
                200, 300, 400, 500, 600,
            ],
        }),

        "budget_inr": 900000.0,
        "cost_per_kw": 60000.0,
        "tariff": 8.0,
        "performance_ratio": 0.75,

        "strategy": "smart",
        "alpha": 0.5,
        "credit_utilization": 1.0,

        "community_subsidy_inr": 0.0,
        "individual_subsidy_inr": 0.0,
        "individual_capacity_kw": 3.0,

        "annual_maintenance_rate": 0.01,
        "target_annual_generation_kwh": 8000.0,
        "horizon_years": 10,
        "emission_factor": 0.7,
    }


def run_scenario(
    application,
    monkeypatch,
    inputs,
    monthly_ghi,
    scenario="Savings First",
):
    """Simulate a user's installation priority selection."""

    def select_scenario(*args, **kwargs):
        options = kwargs["options"]

        assert scenario in options

        return scenario

    monkeypatch.setattr(
        application.st.sidebar,
        "radio",
        select_scenario,
    )

    return application.calculate_results(
        inputs,
        monthly_ghi,
    )


@pytest.fixture
def results(
    application,
    monkeypatch,
    inputs,
    monthly_ghi,
):
    return run_scenario(
        application,
        monkeypatch,
        inputs,
        monthly_ghi,
    )


def test_dashboard_result_structure(results):
    required_keys = {
        "roof",
        "solar",
        "finance",
        "impact",
        "fairshare",
        "community",
        "optimization",
        "assumptions",
    }

    assert required_keys.issubset(results.keys())


def test_capacity_within_rooftop_limit(results):
    selected_capacity = results[
        "assumptions"
    ]["selected_capacity_kw"]

    roof_capacity = results[
        "roof"
    ]["max_capacity_kw"]

    assert 0 <= selected_capacity <= roof_capacity + 1e-8


def test_investment_within_budget(results, inputs):
    investment = results[
        "finance"
    ]["gross_cost_inr"]

    assert investment <= inputs["budget_inr"] + 1e-6


def test_generation_is_nonnegative(results):
    assert results[
        "solar"
    ]["annual_generation_kwh"] >= 0


def test_energy_allocation_conservation(results):
    generated = results[
        "solar"
    ]["average_monthly_generation_kwh"]

    allocated = results[
        "fairshare"
    ]["allocated_kwh"].sum()

    assert allocated == pytest.approx(generated)


def test_allocation_percentages(results):
    total = results[
        "fairshare"
    ]["allocation_pct"].sum()

    assert total == pytest.approx(100.0)


def test_all_households_receive_allocation(
    results,
    inputs,
):
    allocation = results["fairshare"]

    assert len(allocation) == len(inputs["households"])

    assert set(allocation["household_id"]) == set(
        inputs["households"]["household_id"]
    )


def test_household_utilization_limits(results):
    allocation = results["fairshare"]

    assert (
        allocation["utilized_kwh"]
        <= allocation["monthly_consumption_kwh"] + 1e-8
    ).all()

    assert (
        allocation["utilized_kwh"]
        <= allocation["allocated_kwh"] + 1e-8
    ).all()


def test_household_savings_formula(results, inputs):
    allocation = results["fairshare"]

    expected = (
        allocation["utilized_kwh"]
        * inputs["tariff"]
    )

    assert allocation[
        "monthly_savings_inr"
    ].tolist() == pytest.approx(expected.tolist())


def test_energy_surplus_balance(results):
    allocation = results["fairshare"]

    expected = (
        allocation["allocated_kwh"]
        - allocation["utilized_kwh"]
    )

    assert allocation[
        "surplus_kwh"
    ].tolist() == pytest.approx(expected.tolist())


def test_annual_demand_calculation(results, inputs):
    expected = (
        inputs["households"][
            "monthly_consumption_kwh"
        ].sum() * 12
    )

    assert results[
        "assumptions"
    ]["annual_demand_kwh"] == pytest.approx(expected)


def test_environmental_impact(results, inputs):
    generation = results[
        "solar"
    ]["annual_generation_kwh"]

    expected_kg = (
        generation * inputs["emission_factor"]
    )

    assert results[
        "impact"
    ]["annual_co2_avoided_kg"] == pytest.approx(
        expected_kg
    )

    assert results[
        "impact"
    ]["annual_co2_avoided_tonnes"] == pytest.approx(
        expected_kg / 1000
    )


def test_community_household_count(results, inputs):
    assert results[
        "community"
    ]["household_count"] == len(inputs["households"])


@pytest.mark.parametrize(
    "scenario, optimizer_key",
    [
        ("Budget First", "budget_first"),
        ("Savings First", "savings_first"),
        ("Climate First", "climate_first"),
    ],
)
def test_installation_priorities(
    application,
    monkeypatch,
    inputs,
    monthly_ghi,
    scenario,
    optimizer_key,
):
    result = run_scenario(
        application,
        monkeypatch,
        inputs,
        monthly_ghi,
        scenario,
    )

    assert result[
        "assumptions"
    ]["selected_scenario"] == scenario

    expected_capacity = result[
        "optimization"
    ][optimizer_key]["capacity_kw"]

    assert result[
        "assumptions"
    ]["selected_capacity_kw"] == pytest.approx(
        expected_capacity
    )


@pytest.mark.parametrize(
    "zero_constraint",
    ["budget_inr", "total_area_m2"],
)
def test_zero_capacity_scenarios(
    application,
    monkeypatch,
    inputs,
    monthly_ghi,
    zero_constraint,
):
    inputs[zero_constraint] = 0.0

    result = run_scenario(
        application,
        monkeypatch,
        inputs,
        monthly_ghi,
    )

    assert result[
        "assumptions"
    ]["selected_capacity_kw"] == 0

    assert result[
        "solar"
    ]["annual_generation_kwh"] == 0

    assert result[
        "finance"
    ]["gross_cost_inr"] == 0

    assert result[
        "fairshare"
    ]["allocated_kwh"].sum() == 0

    assert result[
        "finance"
    ]["payback_years"] is None


def test_unavailable_budget_first(
    application,
    monkeypatch,
    inputs,
    monthly_ghi,
):
    inputs["target_annual_generation_kwh"] = 1000000000

    def check_options(*args, **kwargs):
        assert "Budget First" not in kwargs["options"]
        assert "Savings First" in kwargs["options"]

        return "Savings First"

    monkeypatch.setattr(
        application.st.sidebar,
        "radio",
        check_options,
    )

    result = application.calculate_results(
        inputs,
        monthly_ghi,
    )

    assert result[
        "optimization"
    ]["budget_first"] is None


def test_empty_households_rejected(
    application,
    monkeypatch,
    inputs,
    monthly_ghi,
):
    inputs["households"] = pd.DataFrame(
        columns=[
            "household_id",
            "monthly_consumption_kwh",
        ]
    )

    with pytest.raises(ValueError):
        run_scenario(
            application,
            monkeypatch,
            inputs,
            monthly_ghi,
        )
