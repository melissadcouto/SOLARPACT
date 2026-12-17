
import math
from pathlib import Path

import pandas as pd
import pytest

from engines.solar import calculate_generation
from engines.finance import (
    calculate_finance,
    compare_financial_scenarios,
)
from engines.impact import calculate_impact
from engines.shading import calculate_shadow


ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture
def monthly_ghi():
    return pd.read_csv(
        ROOT / "data" / "solar_bengaluru.csv"
    )


# ==========================================
# SOLAR GENERATION TESTS
# ==========================================

def test_monthly_dataset(monthly_ghi):
    assert len(monthly_ghi) == 12
    assert monthly_ghi["days"].sum() == 365
    assert (monthly_ghi["ghi_kwh_m2_day"] >= 0).all()


def test_annual_generation(monthly_ghi):
    result = calculate_generation(10, monthly_ghi)

    assert result["annual_generation_kwh"] == pytest.approx(
        14134.27575
    )


def test_zero_capacity(monthly_ghi):
    result = calculate_generation(0, monthly_ghi)

    assert result["annual_generation_kwh"] == 0


def test_capacity_independent_yield(monthly_ghi):
    first = calculate_generation(5, monthly_ghi)
    second = calculate_generation(10, monthly_ghi)

    assert first["annual_yield_kwh_per_kw"] == pytest.approx(
        second["annual_yield_kwh_per_kw"]
    )


def test_generation_scaling(monthly_ghi):
    first = calculate_generation(5, monthly_ghi)
    second = calculate_generation(10, monthly_ghi)

    assert second["annual_generation_kwh"] == pytest.approx(
        2 * first["annual_generation_kwh"]
    )


def test_negative_capacity(monthly_ghi):
    with pytest.raises(ValueError):
        calculate_generation(-5, monthly_ghi)


@pytest.mark.parametrize("ratio", [-0.1, 1.1, math.nan])
def test_invalid_performance_ratio(monthly_ghi, ratio):
    with pytest.raises(ValueError):
        calculate_generation(10, monthly_ghi, ratio)


def test_missing_ghi_column(monthly_ghi):
    invalid = monthly_ghi.drop(columns=["ghi_kwh_m2_day"])

    with pytest.raises(ValueError):
        calculate_generation(10, invalid)


def test_complete_shading_loss(monthly_ghi):
    shading = pd.DataFrame({
        "month": range(1, 13),
        "shading_loss_fraction": [1.0] * 12,
    })

    result = calculate_generation(
        10,
        monthly_ghi,
        monthly_shading=shading,
    )

    assert result["annual_generation_kwh"] == pytest.approx(0)


# ==========================================
# STRUCTURAL SHADING TESTS
# ==========================================

def test_shadow_length():
    result = calculate_shadow(15, 25, 45, 90)

    assert result["shadow_length_m"] == pytest.approx(10)


def test_shadow_direction():
    result = calculate_shadow(15, 25, 45, 90)

    assert result["dx"] == pytest.approx(-10)
    assert result["dy"] == pytest.approx(0, abs=1e-9)


def test_shorter_neighbour():
    result = calculate_shadow(15, 10, 45, 90)

    assert result["shadow_length_m"] == 0


def test_invalid_solar_elevation():
    with pytest.raises(ValueError):
        calculate_shadow(15, 25, 0, 90)


# ==========================================
# FINANCIAL ENGINE TESTS
# ==========================================

def test_financial_baseline():
    result = calculate_finance(
        10, 14134.27575, 10000, 55000, 7
    )

    assert result["gross_cost_inr"] == pytest.approx(550000)
    assert result["annual_net_savings_inr"] == pytest.approx(64500)
    assert result["monthly_net_savings_inr"] == pytest.approx(5375)


def test_subsidy_reduces_investment():
    result = calculate_finance(
        10, 14000, 10000, 55000, 7,
        subsidy_inr=50000,
    )

    assert result["net_cost_inr"] == pytest.approx(500000)


def test_grid_export_revenue():
    result = calculate_finance(
        10, 14000, 10000, 55000, 7,
        export_tariff=3,
        export_fraction=1,
    )

    assert result["annual_exported_energy_kwh"] == pytest.approx(4000)
    assert result["annual_export_revenue_inr"] == pytest.approx(12000)


def test_energy_conservation():
    result = calculate_finance(
        10, 14000, 10000, 55000, 7,
        export_tariff=3,
        export_fraction=0.5,
    )

    total = (
        result["annual_utilized_energy_kwh"]
        + result["annual_exported_energy_kwh"]
        + result["annual_uncompensated_energy_kwh"]
    )

    assert total == pytest.approx(14000)


def test_zero_demand():
    result = calculate_finance(
        10, 14000, 0, 55000, 7
    )

    assert result["annual_utilized_energy_kwh"] == 0
    assert result["payback_years"] is None


def test_zero_generation():
    result = calculate_finance(
        10, 0, 10000, 55000, 7
    )

    assert result["annual_gross_savings_inr"] == 0
    assert result["payback_years"] is None


def test_invalid_tariff():
    with pytest.raises(ValueError):
        calculate_finance(
            10, 14000, 10000, 55000, -7
        )


def test_invalid_export_fraction():
    with pytest.raises(ValueError):
        calculate_finance(
            10, 14000, 10000, 55000, 7,
            export_fraction=1.5,
        )


def test_excessive_subsidy():
    with pytest.raises(ValueError):
        calculate_finance(
            10, 14000, 10000, 55000, 7,
            subsidy_inr=600000,
        )


def test_financial_scenarios():
    results = compare_financial_scenarios(
        10, 14000, 10000, 55000, 7,
        export_tariff=3,
    )

    assert "self_consumption" in results
    assert "grid_export" in results
    assert "virtual_net_metering" in results

    assert (
        results["grid_export"]["annual_net_savings_inr"]
        >= results["self_consumption"]["annual_net_savings_inr"]
    )


# ==========================================
# ENVIRONMENTAL IMPACT TESTS
# ==========================================

def test_environmental_impact():
    result = calculate_impact(10000, 0.727)

    assert result["annual_co2_avoided_kg"] == pytest.approx(7270)
    assert result["annual_co2_avoided_tonnes"] == pytest.approx(7.27)


def test_zero_environmental_impact():
    result = calculate_impact(0, 0.727)

    assert result["annual_co2_avoided_kg"] == 0
    assert result["annual_co2_avoided_tonnes"] == 0


@pytest.mark.parametrize(
    "generation,factor",
    [
        (-100, 0.727),
        (10000, -0.727),
        (math.nan, 0.727),
        (10000, math.inf),
    ],
)
def test_invalid_environmental_inputs(generation, factor):
    with pytest.raises(ValueError):
        calculate_impact(generation, factor)
