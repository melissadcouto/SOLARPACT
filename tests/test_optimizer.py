"""
SOLARPACT - Budget Optimiser Tests
Team HELIO X
"""

import pytest

from engines.optimizer import optimize_capacity


@pytest.fixture
def inputs():
    return {
        "max_capacity_kw": 20,
        "budget_inr": 900000,
        "cost_per_kw": 60000,
        "annual_demand_kwh": 14000,
        "annual_yield_kwh_per_kw": 1400,
        "tariff": 8,
        "target_annual_generation_kwh": 8400,
    }


def test_budget_first(inputs):
    result = optimize_capacity(**inputs)

    assert result["budget_first"]["capacity_kw"] == pytest.approx(6)
    assert result["budget_first"]["investment_inr"] == pytest.approx(360000)


def test_savings_first(inputs):
    result = optimize_capacity(**inputs)

    assert result["savings_first"]["capacity_kw"] == pytest.approx(10)


def test_climate_first(inputs):
    result = optimize_capacity(**inputs)

    assert result["climate_first"]["capacity_kw"] == pytest.approx(15)


def test_budget_constraint(inputs):
    result = optimize_capacity(**inputs)

    assert (
        result["candidates"]["investment_inr"]
        <= inputs["budget_inr"] + 1e-6
    ).all()


def test_roof_constraint(inputs):
    inputs["max_capacity_kw"] = 8

    result = optimize_capacity(**inputs)

    assert (
        result["candidates"]["capacity_kw"] <= 8
    ).all()

    assert result["climate_first"]["capacity_kw"] == pytest.approx(8)


def test_zero_budget(inputs):
    inputs["budget_inr"] = 0

    result = optimize_capacity(**inputs)

    assert result["climate_first"]["capacity_kw"] == 0
    assert result["savings_first"]["capacity_kw"] == 0
    assert result["budget_first"] is None


def test_zero_roof_capacity(inputs):
    inputs["max_capacity_kw"] = 0

    result = optimize_capacity(**inputs)

    assert result["climate_first"]["capacity_kw"] == 0


def test_unreachable_target(inputs):
    inputs["target_annual_generation_kwh"] = 100000

    result = optimize_capacity(**inputs)

    assert result["budget_first"] is None


def test_missing_target(inputs):
    inputs["target_annual_generation_kwh"] = None

    result = optimize_capacity(**inputs)

    assert result["budget_first"] is None


def test_fractional_capacity(inputs):
    inputs["budget_inr"] = 620000

    result = optimize_capacity(**inputs)

    assert result["climate_first"]["capacity_kw"] == pytest.approx(
        620000 / 60000
    )


def test_zero_demand(inputs):
    inputs["annual_demand_kwh"] = 0

    result = optimize_capacity(**inputs)

    assert result["savings_first"]["capacity_kw"] == 0


def test_financial_calculation(inputs):
    result = optimize_capacity(**inputs)

    best = result["savings_first"]

    assert best["investment_inr"] == pytest.approx(600000)
    assert best["annual_generation_kwh"] == pytest.approx(14000)
    assert best["annual_net_savings_inr"] == pytest.approx(106000)
    assert best["horizon_net_benefit_inr"] == pytest.approx(460000)
    assert best["payback_years"] == pytest.approx(600000 / 106000)


@pytest.mark.parametrize("field,value", [
    ("budget_inr", -100),
    ("max_capacity_kw", -5),
    ("cost_per_kw", 0),
    ("tariff", -8),
    ("annual_yield_kwh_per_kw", -100),
    ("credit_utilization", 1.5),
    ("annual_maintenance_rate", -0.1),
    ("step_kw", 0),
    ("horizon_years", 0),
    ("budget_inr", float("nan")),
    ("target_annual_generation_kwh", -100),
])
def test_invalid_inputs(inputs, field, value):
    inputs[field] = value

    with pytest.raises(ValueError):
        optimize_capacity(**inputs)
