"""
SOLARPACT - Financial Reconciliation Tests
Team HELIO X
"""

import pandas as pd
import pytest

from app import reconcile_finance, reconcile_community


@pytest.fixture
def finance():
    return {
        "gross_cost_inr": 360000.0,
        "subsidy_inr": 0.0,
        "net_cost_inr": 360000.0,
        "annual_utilized_energy_kwh": 7200.0,
        "annual_gross_savings_inr": 57600.0,
        "annual_maintenance_inr": 3600.0,
        "annual_net_savings_inr": 54000.0,
        "monthly_net_savings_inr": 4500.0,
        "payback_years": 360000 / 54000,
    }


@pytest.fixture
def fairshare():
    return pd.DataFrame({
        "household_id": ["H01", "H02"],
        "allocated_kwh": [300.0, 300.0],
        "utilized_kwh": [100.0, 300.0],
        "surplus_kwh": [200.0, 0.0],
        "monthly_savings_inr": [800.0, 2400.0],
    })


@pytest.fixture
def adjusted(finance, fairshare):
    return reconcile_finance(
        finance,
        fairshare,
        7200.0,
    )


def test_annual_utilized_energy(adjusted):
    assert adjusted[
        "annual_utilized_energy_kwh"
    ] == pytest.approx(4800.0)


def test_annual_gross_savings(adjusted):
    assert adjusted[
        "annual_gross_savings_inr"
    ] == pytest.approx(38400.0)


def test_annual_net_savings(adjusted):
    assert adjusted[
        "annual_net_savings_inr"
    ] == pytest.approx(34800.0)


def test_monthly_net_savings(adjusted):
    assert adjusted[
        "monthly_net_savings_inr"
    ] == pytest.approx(2900.0)


def test_potential_savings_preserved(adjusted):
    assert adjusted[
        "potential_annual_gross_savings_inr"
    ] == pytest.approx(57600.0)

    assert adjusted[
        "potential_annual_net_savings_inr"
    ] == pytest.approx(54000.0)


def test_annual_savings_gap(adjusted):
    assert adjusted[
        "annual_savings_gap_inr"
    ] == pytest.approx(19200.0)


def test_unutilized_energy(adjusted):
    assert adjusted[
        "annual_unutilized_energy_kwh"
    ] == pytest.approx(2400.0)


def test_allocation_efficiency(adjusted):
    assert adjusted[
        "allocation_efficiency_pct"
    ] == pytest.approx(66.6666667)


def test_adjusted_payback(adjusted):
    assert adjusted[
        "payback_years"
    ] == pytest.approx(360000 / 34800)


def test_original_finance_unchanged(finance, fairshare):
    original = finance.copy()

    reconcile_finance(
        finance,
        fairshare,
        7200.0,
    )

    assert finance == original


def test_zero_generation(finance, fairshare):
    fairshare["utilized_kwh"] = 0.0
    fairshare["monthly_savings_inr"] = 0.0

    result = reconcile_finance(
        finance,
        fairshare,
        0.0,
    )

    assert result["allocation_efficiency_pct"] == 0
    assert result["annual_gross_savings_inr"] == 0
    assert result["payback_years"] is None


def test_no_positive_net_savings(finance, fairshare):
    finance["annual_maintenance_inr"] = 50000.0

    result = reconcile_finance(
        finance,
        fairshare,
        7200.0,
    )

    assert result["annual_net_savings_inr"] < 0
    assert result["payback_years"] is None


def test_full_energy_utilization(finance, fairshare):
    fairshare["utilized_kwh"] = [300.0, 300.0]
    fairshare["monthly_savings_inr"] = [2400.0, 2400.0]

    result = reconcile_finance(
        finance,
        fairshare,
        7200.0,
    )

    assert result["allocation_efficiency_pct"] == 100
    assert result["annual_savings_gap_inr"] == 0
    assert result["annual_unutilized_energy_kwh"] == 0


def test_community_savings_consistency(adjusted):
    community = {
        "household_count": 2,
        "shared": {
            "annual_net_savings_per_household_inr": 27000,
            "monthly_net_savings_per_household_inr": 2250,
            "payback_years": 6.67,
        },
        "individual": {
            "investment_per_household_inr": 180000,
        },
    }

    result = reconcile_community(
        community,
        adjusted,
    )

    assert result["shared"][
        "annual_net_savings_per_household_inr"
    ] == pytest.approx(17400.0)

    assert result["shared"][
        "monthly_net_savings_per_household_inr"
    ] == pytest.approx(1450.0)

    assert result["shared"][
        "payback_years"
    ] == pytest.approx(adjusted["payback_years"])

    assert result["individual"] == community["individual"]


def test_zero_capacity_community(adjusted):
    community = {
        "household_count": 2,
        "shared": None,
        "individual": None,
        "upfront_reduction_pct": None,
    }

    result = reconcile_community(
        community,
        adjusted,
    )

    assert result == community
