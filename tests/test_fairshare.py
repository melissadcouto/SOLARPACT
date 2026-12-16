import numpy as np
import pandas as pd
import pytest

from engines.fairshare import allocate_energy


@pytest.fixture
def households():
    return pd.DataFrame({
        "household_id": ["A", "B", "C"],
        "monthly_consumption_kwh": [200, 300, 500],
    })


def test_equal_allocation(households):
    result = allocate_energy(
        households, 600, 8, strategy="equal"
    )

    np.testing.assert_allclose(
        result["allocated_kwh"], [200, 200, 200]
    )


def test_demand_allocation(households):
    result = allocate_energy(
        households, 600, 8, strategy="demand"
    )

    np.testing.assert_allclose(
        result["allocated_kwh"], [120, 180, 300]
    )


def test_smart_allocation(households):
    result = allocate_energy(
        households, 600, 8,
        strategy="smart", alpha=0.5
    )

    np.testing.assert_allclose(
        result["allocated_kwh"], [160, 190, 250]
    )


@pytest.mark.parametrize(
    "strategy", ["equal", "demand", "smart"]
)
def test_energy_conservation(households, strategy):
    result = allocate_energy(
        households, 600, 8, strategy=strategy
    )

    assert result["allocated_kwh"].sum() == pytest.approx(600)
    assert result["allocation_pct"].sum() == pytest.approx(100)

    np.testing.assert_allclose(
        result["utilized_kwh"] + result["surplus_kwh"],
        result["allocated_kwh"],
    )


def test_savings(households):
    result = allocate_energy(households, 600, 8)

    assert result["monthly_savings_inr"].sum() == pytest.approx(4800)


def test_zero_generation(households):
    result = allocate_energy(households, 0, 8)

    assert result["allocated_kwh"].sum() == 0
    assert result["monthly_savings_inr"].sum() == 0


def test_zero_demand(households):
    households["monthly_consumption_kwh"] = 0

    result = allocate_energy(households, 600, 8)

    np.testing.assert_allclose(
        result["allocated_kwh"], [200, 200, 200]
    )

    assert result["utilized_kwh"].sum() == 0
    assert result["demand_coverage_pct"].sum() == 0
    assert result["surplus_kwh"].sum() == pytest.approx(600)


def test_surplus_energy(households):
    result = allocate_energy(
        households, 1500, 8, strategy="equal"
    )

    assert result["utilized_kwh"].sum() == pytest.approx(1000)
    assert result["surplus_kwh"].sum() == pytest.approx(500)


def test_credit_utilization(households):
    result = allocate_energy(
        households, 600, 8,
        credit_utilization=0.8
    )

    assert result["utilized_kwh"].sum() == pytest.approx(480)


def test_negative_generation(households):
    with pytest.raises(ValueError):
        allocate_energy(households, -100, 8)


def test_invalid_alpha(households):
    with pytest.raises(ValueError):
        allocate_energy(households, 600, 8, alpha=1.5)


def test_invalid_strategy(households):
    with pytest.raises(ValueError):
        allocate_energy(
            households, 600, 8, strategy="invalid"
        )


def test_duplicate_households(households):
    households["household_id"] = ["A", "A", "C"]

    with pytest.raises(ValueError):
        allocate_energy(households, 600, 8)


def test_negative_consumption(households):
    households.loc[0, "monthly_consumption_kwh"] = -200

    with pytest.raises(ValueError):
        allocate_energy(households, 600, 8)


def test_empty_households(households):
    with pytest.raises(ValueError):
        allocate_energy(households.iloc[0:0], 600, 8)
