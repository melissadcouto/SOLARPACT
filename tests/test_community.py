"""
SOLARPACT - Community Comparison Tests
Team HELIO X
"""

import sys
from types import ModuleType

import pandas as pd
import pytest

from engines.community import compare_community


@pytest.fixture
def mock_finance(monkeypatch):
    module = ModuleType("engines.finance")

    def calculate_finance(
        capacity_kw,
        annual_generation_kwh,
        annual_demand_kwh,
        cost_per_kw,
        tariff,
        subsidy_inr=0,
        annual_maintenance_rate=0.01,
        credit_utilization=1.0,
    ):
        gross_cost = capacity_kw * cost_per_kw
        net_cost = max(0, gross_cost - subsidy_inr)

        utilized = min(
            annual_generation_kwh * credit_utilization,
            annual_demand_kwh,
        )

        savings = (
            utilized * tariff
            - gross_cost * annual_maintenance_rate
        )

        return {
            "net_cost_inr": net_cost,
            "annual_net_savings_inr": savings,
            "payback_years":
                net_cost / savings if savings > 0 else None,
        }

    module.calculate_finance = calculate_finance

    monkeypatch.setitem(
        sys.modules, "engines.finance", module
    )


@pytest.fixture
def inputs(mock_finance):
    return {
        "capacity_kw": 10,
        "households": pd.DataFrame({
            "household_id": [
                f"H{i:02d}" for i in range(1, 11)
            ],
            "monthly_consumption_kwh": [400] * 10,
        }),
        "annual_generation_kwh": 14000,
        "cost_per_kw": 60000,
        "tariff": 8,
    }


def test_household_count(inputs):
    result = compare_community(**inputs)
    assert result["household_count"] == 10


def test_shared_investment(inputs):
    result = compare_community(**inputs)

    assert result["shared"][
        "investment_per_household_inr"
    ] == pytest.approx(60000)


def test_individual_investment(inputs):
    result = compare_community(**inputs)

    assert result["individual"][
        "investment_per_household_inr"
    ] == pytest.approx(180000)


def test_upfront_reduction(inputs):
    result = compare_community(**inputs)

    assert result["upfront_reduction_pct"] == pytest.approx(
        66.6666667
    )


def test_shared_capacity(inputs):
    result = compare_community(**inputs)

    assert result["shared"][
        "capacity_per_household_kw"
    ] == pytest.approx(1)


def test_equivalent_capacity_cost(inputs):
    result = compare_community(**inputs)

    assert result["shared"][
        "cost_per_equivalent_kw_inr"
    ] == pytest.approx(60000)

    assert result["individual"][
        "cost_per_equivalent_kw_inr"
    ] == pytest.approx(60000)


def test_shared_generation(inputs):
    result = compare_community(**inputs)

    assert result["shared"][
        "annual_generation_per_household_kwh"
    ] == pytest.approx(1400)


def test_shared_savings(inputs):
    result = compare_community(**inputs)

    assert result["shared"][
        "annual_net_savings_per_household_inr"
    ] == pytest.approx(10600)


def test_shared_payback(inputs):
    result = compare_community(**inputs)

    assert result["shared"][
        "payback_years"
    ] == pytest.approx(600000 / 106000)


def test_zero_capacity(inputs):
    inputs["capacity_kw"] = 0
    inputs["annual_generation_kwh"] = 0

    result = compare_community(**inputs)

    assert result["shared"] is None
    assert result["upfront_reduction_pct"] is None


def test_community_subsidy(inputs):
    inputs["community_subsidy_inr"] = 100000

    result = compare_community(**inputs)

    assert result["shared"][
        "investment_per_household_inr"
    ] == pytest.approx(50000)


def test_empty_households(inputs):
    inputs["households"] = inputs["households"].iloc[0:0]

    with pytest.raises(ValueError):
        compare_community(**inputs)


def test_negative_capacity(inputs):
    inputs["capacity_kw"] = -10

    with pytest.raises(ValueError):
        compare_community(**inputs)


def test_invalid_cost(inputs):
    inputs["cost_per_kw"] = 0

    with pytest.raises(ValueError):
        compare_community(**inputs)


def test_duplicate_households(inputs):
    inputs["households"]["household_id"] = "H01"

    with pytest.raises(ValueError):
        compare_community(**inputs)
