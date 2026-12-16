
import pandas as pd
import pytest

from pathlib import Path

from engines.solar import calculate_generation
from engines.seasonal_balance import calculate_seasonal_balance


ROOT = Path(__file__).resolve().parents[1]


def make_generation(value=1000):

    return pd.DataFrame({
        "month": range(1, 13),
        "generation_kwh": [value] * 12,
    })


def test_exact_demand_match():

    result = calculate_seasonal_balance(
        make_generation(), 1000
    )

    summary = result["summary"]

    assert summary["annual_generation_kwh"] == 12000
    assert summary["annual_demand_kwh"] == 12000
    assert summary["annual_utilized_kwh"] == 12000
    assert summary["annual_deficit_kwh"] == 0
    assert summary["annual_surplus_kwh"] == 0
    assert summary["annual_demand_coverage_pct"] == 100
    assert summary["months_fully_covered"] == 12


def test_generation_surplus():

    result = calculate_seasonal_balance(
        make_generation(1500), 1000
    )

    summary = result["summary"]

    assert summary["annual_surplus_kwh"] == 6000
    assert summary["annual_deficit_kwh"] == 0
    assert summary["months_with_surplus"] == 12


def test_generation_deficit():

    result = calculate_seasonal_balance(
        make_generation(500), 1000
    )

    summary = result["summary"]

    assert summary["annual_deficit_kwh"] == 6000
    assert summary["annual_demand_coverage_pct"] == 50
    assert summary["annual_grid_dependency_pct"] == 50
    assert summary["months_with_deficit"] == 12


def test_zero_generation():

    result = calculate_seasonal_balance(
        make_generation(0), 1000
    )

    summary = result["summary"]

    assert summary["annual_utilized_kwh"] == 0
    assert summary["annual_deficit_kwh"] == 12000
    assert summary["annual_grid_dependency_pct"] == 100
    assert summary["annual_gross_savings_inr"] == 0


def test_zero_demand():

    result = calculate_seasonal_balance(
        make_generation(), 0
    )

    summary = result["summary"]

    assert summary["annual_surplus_kwh"] == 12000
    assert summary["annual_utilized_kwh"] == 0
    assert summary["annual_demand_coverage_pct"] == 0
    assert summary["annual_grid_dependency_pct"] == 0


def test_credit_utilization():

    result = calculate_seasonal_balance(
        make_generation(),
        1000,
        credit_utilization=0.8,
    )

    summary = result["summary"]

    assert summary["annual_utilized_kwh"] == 9600
    assert summary["annual_deficit_kwh"] == 2400
    assert summary["annual_surplus_kwh"] == 2400


def test_export_compensation():

    result = calculate_seasonal_balance(
        make_generation(1500),
        1000,
        tariff=7,
        export_tariff=3,
        export_fraction=1,
    )

    summary = result["summary"]

    assert summary["annual_exported_kwh"] == 6000
    assert summary["annual_export_revenue_inr"] == 18000
    assert summary["annual_consumption_savings_inr"] == 84000
    assert summary["annual_gross_savings_inr"] == 102000


def test_partial_export():

    result = calculate_seasonal_balance(
        make_generation(1500),
        1000,
        export_tariff=3,
        export_fraction=0.5,
    )

    summary = result["summary"]

    assert summary["annual_exported_kwh"] == 3000
    assert summary["annual_uncompensated_kwh"] == 3000


def test_variable_monthly_demand():

    demand = pd.DataFrame({
        "month": range(1, 13),
        "demand_kwh": [500] * 6 + [1500] * 6,
    })

    result = calculate_seasonal_balance(
        make_generation(), demand
    )

    summary = result["summary"]

    assert summary["annual_demand_kwh"] == 12000
    assert summary["annual_utilized_kwh"] == 9000
    assert summary["annual_deficit_kwh"] == 3000
    assert summary["annual_surplus_kwh"] == 3000

    assert result["assumptions"]["demand_model"] == (
        "Monthly demand profile"
    )


def test_monthly_energy_conservation():

    result = calculate_seasonal_balance(
        make_generation(1500),
        1000,
        credit_utilization=0.8,
        export_fraction=0.5,
    )

    monthly = result["monthly_balance"]

    for _, row in monthly.iterrows():

        assert row["generation_kwh"] == pytest.approx(
            row["utilized_kwh"] + row["surplus_kwh"]
        )

        assert row["demand_kwh"] == pytest.approx(
            row["utilized_kwh"] + row["deficit_kwh"]
        )

        assert row["surplus_kwh"] == pytest.approx(
            row["exported_kwh"] + row["uncompensated_kwh"]
        )


def test_actual_nasa_solar_dataset():

    ghi = pd.read_csv(
        ROOT / "data" / "solar_bengaluru.csv"
    )

    solar = calculate_generation(10, ghi)

    result = calculate_seasonal_balance(
        solar["monthly_generation"],
        1200,
    )

    summary = result["summary"]

    assert summary["annual_generation_kwh"] == pytest.approx(
        14134.27575
    )

    assert summary["annual_demand_kwh"] == 14400
    assert summary["strongest_month"] == "Mar"
    assert summary["weakest_month"] == "Nov"
    assert summary["months_with_surplus"] == 5
    assert summary["months_with_deficit"] == 7

    assert summary["annual_demand_coverage_pct"] < 100


def test_input_dataframe_unchanged():

    generation = make_generation()

    original = generation.copy(deep=True)

    calculate_seasonal_balance(generation, 1000)

    pd.testing.assert_frame_equal(
        generation, original
    )


def test_unsorted_months():

    generation = make_generation().iloc[::-1]

    result = calculate_seasonal_balance(
        generation, 1000
    )

    assert result["monthly_balance"]["month"].tolist() == (
        list(range(1, 13))
    )


def test_missing_month():

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            make_generation().iloc[:-1], 1000
        )


def test_duplicate_month():

    generation = make_generation()

    generation.loc[11, "month"] = 11

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            generation, 1000
        )


def test_missing_generation_column():

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            pd.DataFrame({"month": range(1, 13)}),
            1000,
        )


@pytest.mark.parametrize(
    "value",
    [-100, float("nan"), float("inf")]
)
def test_invalid_generation(value):

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            make_generation(value), 1000
        )


@pytest.mark.parametrize(
    "value",
    [-100, float("nan"), float("inf")]
)
def test_invalid_demand(value):

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            make_generation(), value
        )


@pytest.mark.parametrize(
    "value",
    [-0.1, 1.1, float("nan")]
)
def test_invalid_credit_utilization(value):

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            make_generation(),
            1000,
            credit_utilization=value,
        )


@pytest.mark.parametrize(
    "value",
    [-0.1, 1.1, float("inf")]
)
def test_invalid_export_fraction(value):

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            make_generation(),
            1000,
            export_fraction=value,
        )


def test_negative_tariff():

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            make_generation(),
            1000,
            tariff=-7,
        )


def test_negative_export_tariff():

    with pytest.raises(ValueError):

        calculate_seasonal_balance(
            make_generation(),
            1000,
            export_tariff=-3,
        )


def test_model_assumptions():

    result = calculate_seasonal_balance(
        make_generation(), 1000
    )

    assumptions = result["assumptions"]

    assert assumptions["hourly_matching"] is False
    assert assumptions["battery_storage_modelled"] is False
    assert assumptions["inter_month_credit_carryover"] is False
    assert assumptions["maintenance_included"] is False
    assert assumptions["export_compensation_verified"] is False
