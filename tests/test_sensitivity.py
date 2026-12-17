
import pytest

from engines.sensitivity import analyze_sensitivity
from engines.finance import calculate_finance


def run_analysis(**overrides):

    inputs = {
        "capacity_kw": 10,
        "annual_generation_kwh": 14134.27575,
        "annual_demand_kwh": 10000,
        "cost_per_kw": 55000,
        "tariff": 7,
    }

    inputs.update(overrides)

    return analyze_sensitivity(**inputs)


def test_baseline_matches_finance_engine():

    result = run_analysis()

    expected = calculate_finance(
        10, 14134.27575, 10000, 55000, 7
    )

    assert result["baseline"][
        "annual_net_savings_inr"
    ] == pytest.approx(
        expected["annual_net_savings_inr"]
    )

    assert result["baseline"][
        "payback_years"
    ] == pytest.approx(
        expected["payback_years"]
    )


def test_scenario_payback_order():

    result = run_analysis()

    assert (
        result["optimistic"]["payback_years"]
        < result["baseline"]["payback_years"]
        < result["conservative"]["payback_years"]
    )


def test_scenario_savings_order():

    result = run_analysis()

    assert (
        result["optimistic"]["annual_net_savings_inr"]
        > result["baseline"]["annual_net_savings_inr"]
        > result["conservative"]["annual_net_savings_inr"]
    )


def test_expected_financial_values():

    result = run_analysis()

    assert result["optimistic"][
        "annual_net_savings_inr"
    ] == pytest.approx(72050)

    assert result["baseline"][
        "annual_net_savings_inr"
    ] == pytest.approx(64500)

    assert result["conservative"][
        "annual_net_savings_inr"
    ] == pytest.approx(56675)


def test_most_sensitive_parameter():

    result = run_analysis()

    assert result["summary"][
        "most_sensitive_parameter"
    ] == "electricity_tariff"


def test_generation_sensitivity_with_surplus():

    result = run_analysis()

    generation = next(
        item for item in result["sensitivity"]
        if item["parameter"] == "solar_generation"
    )

    assert generation[
        "savings_impact_inr"
    ] == pytest.approx(0)


def test_generation_sensitivity_with_deficit():

    result = run_analysis(
        annual_generation_kwh=5000
    )

    generation = next(
        item for item in result["sensitivity"]
        if item["parameter"] == "solar_generation"
    )

    assert generation["savings_impact_inr"] > 0


def test_export_revenue_increases_savings():

    baseline = run_analysis()

    exported = run_analysis(
        export_tariff=3,
        export_fraction=1
    )

    assert exported["baseline"][
        "annual_net_savings_inr"
    ] > baseline["baseline"][
        "annual_net_savings_inr"
    ]


def test_zero_generation_has_no_payback():

    result = run_analysis(
        annual_generation_kwh=0
    )

    assert result["baseline"]["payback_years"] is None

    assert len(
        result["summary"]["scenarios_without_payback"]
    ) == 3


def test_zero_capacity():

    result = run_analysis(
        capacity_kw=0,
        annual_generation_kwh=0
    )

    assert result["baseline"][
        "gross_cost_inr"
    ] == 0

    assert result["baseline"][
        "annual_net_savings_inr"
    ] == 0

    assert result["baseline"]["payback_years"] is None


def test_zero_sensitivity_range():

    result = run_analysis(
        sensitivity_range=0
    )

    assert all(
        item["savings_impact_inr"] == 0
        for item in result["sensitivity"]
    )


def test_constant_subsidy():

    result = run_analysis(
        subsidy_inr=78000
    )

    for scenario in result["scenarios"].values():

        assert scenario["subsidy_inr"] == 78000

        assert scenario["net_cost_inr"] == pytest.approx(
            scenario["gross_cost_inr"] - 78000
        )


@pytest.mark.parametrize(
    "value",
    [-0.1, 1.0, float("nan"), float("inf")]
)
def test_invalid_sensitivity_range(value):

    with pytest.raises(ValueError):

        run_analysis(sensitivity_range=value)


def test_invalid_capacity():

    with pytest.raises(ValueError):

        run_analysis(capacity_kw=-10)


def test_invalid_tariff():

    with pytest.raises(ValueError):

        run_analysis(tariff=-7)


def test_missing_scenarios():

    with pytest.raises(ValueError):

        run_analysis(scenarios={"baseline": {}})


def test_modified_baseline_rejected():

    with pytest.raises(ValueError):

        run_analysis(scenarios={
            "optimistic": {},
            "baseline": {"cost_change": 0.10},
            "conservative": {},
        })


def test_invalid_scenario_change():

    with pytest.raises(ValueError):

        run_analysis(scenarios={
            "optimistic": {"cost_change": -1.5},
            "baseline": {},
            "conservative": {},
        })


def test_excessive_scenario_subsidy():

    with pytest.raises(ValueError):

        run_analysis(subsidy_inr=500000)
