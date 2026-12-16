
"""Advanced integration tests for SOLARPACT."""

import pandas as pd
import pytest

from app import (
    calculate_results,
    reconcile_finance,
    resolve_shading,
)


@pytest.fixture
def monthly_ghi():
    return pd.DataFrame({
        "month": list(range(1, 13)),
        "ghi_kwh_m2_day": [5.0] * 12,
        "days": [
            31, 28, 31, 30, 31, 30,
            31, 31, 30, 31, 30, 31,
        ],
    })


@pytest.fixture
def inputs(monkeypatch):
    monkeypatch.setattr(
        "app.st.sidebar.radio",
        lambda *args, **kwargs: "Climate First",
    )

    return {
        "total_area_m2": 300.0,
        "usable_fraction": 0.65,
        "area_per_kw": 8.0,
        "households": pd.DataFrame({
            "household_id": ["H01", "H02", "H03"],
            "monthly_consumption_kwh": [
                100.0, 300.0, 600.0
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


@pytest.fixture
def shading():
    return pd.DataFrame({
        "month": list(range(1, 13)),
        "shading_loss_fraction": [0.20] * 12,
    })


def test_shading_disabled_by_default(inputs, monthly_ghi):
    results = calculate_results(inputs, monthly_ghi)

    assert results["shading"]["enabled"] is False
    assert results["shading"][
        "annual_shading_loss_kwh"
    ] == pytest.approx(0)


def test_shading_enabled(inputs, monthly_ghi, shading):
    inputs["monthly_shading"] = shading

    results = calculate_results(inputs, monthly_ghi)

    assert results["shading"]["enabled"] is True
    assert results["shading"][
        "annual_shading_loss_pct"
    ] == pytest.approx(20)


def test_shading_reduces_generation(
    inputs, monthly_ghi, shading
):
    baseline = calculate_results(inputs, monthly_ghi)

    inputs["monthly_shading"] = shading
    shaded = calculate_results(inputs, monthly_ghi)

    assert shaded["solar"][
        "annual_generation_kwh"
    ] == pytest.approx(
        baseline["solar"]["annual_generation_kwh"]
        * 0.8
    )


def test_optimizer_uses_shaded_generation(
    inputs, monthly_ghi, shading
):
    inputs["monthly_shading"] = shading

    results = calculate_results(inputs, monthly_ghi)

    assert results["optimization"]["climate_first"][
        "annual_generation_kwh"
    ] == pytest.approx(
        results["solar"]["annual_generation_kwh"]
    )


def test_shading_energy_balance(
    inputs, monthly_ghi, shading
):
    inputs["monthly_shading"] = shading

    solar = calculate_results(
        inputs, monthly_ghi
    )["solar"]

    assert solar[
        "annual_unshaded_generation_kwh"
    ] == pytest.approx(
        solar["annual_generation_kwh"]
        + solar["annual_shading_loss_kwh"]
    )


def test_shading_reduces_emissions_avoided(
    inputs, monthly_ghi, shading
):
    baseline = calculate_results(inputs, monthly_ghi)

    inputs["monthly_shading"] = shading
    shaded = calculate_results(inputs, monthly_ghi)

    assert shaded["impact"][
        "annual_co2_avoided_kg"
    ] == pytest.approx(
        baseline["impact"]["annual_co2_avoided_kg"]
        * 0.8
    )


def test_financial_scenarios_available(
    inputs, monthly_ghi
):
    results = calculate_results(inputs, monthly_ghi)

    assert set(results["financial_scenarios"]) == {
        "self_consumption",
        "grid_export",
        "virtual_net_metering",
    }


def test_export_revenue_is_separate(
    inputs, monthly_ghi
):
    inputs["export_tariff"] = 3.0
    inputs["export_fraction"] = 1.0

    results = calculate_results(inputs, monthly_ghi)

    assert results["financial_scenarios"][
        "grid_export"
    ]["annual_export_revenue_inr"] > 0

    assert results["finance"][
        "annual_export_revenue_inr"
    ] == 0


def test_export_does_not_change_fairshare_savings(
    inputs, monthly_ghi
):
    baseline = calculate_results(inputs, monthly_ghi)

    inputs["export_tariff"] = 5.0
    alternative = calculate_results(inputs, monthly_ghi)

    assert alternative["finance"][
        "annual_net_savings_inr"
    ] == pytest.approx(
        baseline["finance"]["annual_net_savings_inr"]
    )


def test_primary_finance_energy_balance(
    inputs, monthly_ghi
):
    results = calculate_results(inputs, monthly_ghi)

    finance = results["finance"]
    generation = results["solar"][
        "annual_generation_kwh"
    ]

    assert generation == pytest.approx(
        finance["annual_utilized_energy_kwh"]
        + finance["annual_exported_energy_kwh"]
        + finance["annual_uncompensated_energy_kwh"]
    )


def test_primary_finance_revenue_balance(
    inputs, monthly_ghi
):
    finance = calculate_results(
        inputs, monthly_ghi
    )["finance"]

    assert finance[
        "annual_gross_savings_inr"
    ] == pytest.approx(
        finance["annual_consumption_savings_inr"]
        + finance["annual_export_revenue_inr"]
    )


def test_household_savings_reconciled(
    inputs, monthly_ghi
):
    results = calculate_results(inputs, monthly_ghi)

    assert results["finance"][
        "annual_consumption_savings_inr"
    ] == pytest.approx(
        results["fairshare"][
            "monthly_savings_inr"
        ].sum() * 12
    )


def test_community_subsidy_cap(inputs, monthly_ghi):
    inputs["community_subsidy_inr"] = 10000000.0

    finance = calculate_results(
        inputs, monthly_ghi
    )["finance"]

    assert finance["subsidy_inr"] == pytest.approx(
        finance["gross_cost_inr"]
    )

    assert finance["net_cost_inr"] == pytest.approx(0)


def test_individual_subsidy_cap(inputs, monthly_ghi):
    inputs["individual_subsidy_inr"] = 10000000.0

    results = calculate_results(inputs, monthly_ghi)

    assert results["assumptions"][
        "individual_subsidy_inr"
    ] == pytest.approx(
        inputs["individual_capacity_kw"]
        * inputs["cost_per_kw"]
    )


@pytest.mark.parametrize(
    "field",
    [
        "community_subsidy_inr",
        "individual_subsidy_inr",
    ],
)
def test_negative_subsidy_rejected(
    inputs, monthly_ghi, field
):
    inputs[field] = -100.0

    with pytest.raises(ValueError):
        calculate_results(inputs, monthly_ghi)


def test_zero_capacity_with_shading(
    inputs, monthly_ghi, shading
):
    inputs["budget_inr"] = 0.0
    inputs["monthly_shading"] = shading

    results = calculate_results(inputs, monthly_ghi)

    assert results["solar"][
        "annual_generation_kwh"
    ] == 0

    assert results["shading"][
        "annual_shading_loss_kwh"
    ] == 0

    assert results["finance"]["net_cost_inr"] == 0
    assert results["finance"]["payback_years"] is None


def test_invalid_shading_rejected(
    inputs, monthly_ghi, shading
):
    shading["shading_loss_fraction"] = 1.5
    inputs["monthly_shading"] = shading

    with pytest.raises(ValueError):
        calculate_results(inputs, monthly_ghi)


def test_geometry_shading_integration(
    inputs, monthly_ghi
):
    from shapely.geometry import box

    inputs["shading_geometry"] = {
        "target_polygon": box(0, 0, 20, 10),
        "target_height_m": 15.0,
        "neighbours": [
            {
                "polygon": box(-15, 0, -5, 10),
                "height_m": 25.0,
            }
        ],
        "latitude": 12.9716,
        "longitude": 77.5946,
        "year": 2025,
    }

    results = calculate_results(inputs, monthly_ghi)

    assert results["shading"]["enabled"] is True

    assert results["shading"][
        "annual_shading_loss_kwh"
    ] > 0


def test_shared_savings_match_primary_finance(
    inputs, monthly_ghi
):
    results = calculate_results(inputs, monthly_ghi)

    community = results["community"]
    finance = results["finance"]

    assert community["shared"][
        "annual_net_savings_per_household_inr"
    ] * community["household_count"] == pytest.approx(
        finance["annual_net_savings_inr"]
    )
