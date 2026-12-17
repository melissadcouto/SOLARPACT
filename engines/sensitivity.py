
"""
SOLARPACT Financial Risk and Sensitivity Engine.

Evaluates financial outcomes under configurable
changes in cost, solar generation and electricity tariff.

Scenario assumptions are illustrative stress tests,
not statistical forecasts.
"""

import math

from engines.finance import calculate_finance


DEFAULT_SCENARIOS = {
    "optimistic": {
        "cost_change": -0.10,
        "generation_change": 0.10,
        "tariff_change": 0.10,
    },
    "baseline": {
        "cost_change": 0.0,
        "generation_change": 0.0,
        "tariff_change": 0.0,
    },
    "conservative": {
        "cost_change": 0.15,
        "generation_change": -0.15,
        "tariff_change": -0.10,
    },
}


def analyze_sensitivity(
    capacity_kw,
    annual_generation_kwh,
    annual_demand_kwh,
    cost_per_kw,
    tariff,
    subsidy_inr=0.0,
    annual_maintenance_rate=0.01,
    credit_utilization=1.0,
    export_tariff=0.0,
    export_fraction=0.0,
    scenarios=None,
    sensitivity_range=0.10,
):
    """
    Calculate financial stress-test scenarios and
    individual parameter sensitivity.

    Returns:
        baseline
        optimistic
        conservative
        scenarios
        sensitivity
        summary
        assumptions
    """

    if not math.isfinite(sensitivity_range):
        raise ValueError(
            "Sensitivity range must be finite."
        )

    if not 0 <= sensitivity_range < 1:
        raise ValueError(
            "Sensitivity range must be between 0 and 1."
        )

    if scenarios is None:
        scenarios = DEFAULT_SCENARIOS

    required = {
        "optimistic",
        "baseline",
        "conservative",
    }

    if not required.issubset(scenarios):
        raise ValueError(
            "Optimistic, baseline and conservative "
            "scenarios are required."
        )

    def evaluate(
        cost_change=0.0,
        generation_change=0.0,
        tariff_change=0.0,
    ):

        changes = [
            cost_change,
            generation_change,
            tariff_change,
        ]

        if not all(
            math.isfinite(value)
            for value in changes
        ):
            raise ValueError(
                "Scenario changes must be finite."
            )

        if any(value <= -1 for value in changes):
            raise ValueError(
                "Scenario changes must exceed -100%."
            )

        adjusted_cost = (
            cost_per_kw * (1 + cost_change)
        )

        adjusted_generation = (
            annual_generation_kwh
            * (1 + generation_change)
        )

        adjusted_tariff = (
            tariff * (1 + tariff_change)
        )

        gross_cost = capacity_kw * adjusted_cost

        if subsidy_inr > gross_cost:
            raise ValueError(
                "Subsidy exceeds scenario gross cost."
            )

        result = calculate_finance(
            capacity_kw=capacity_kw,
            annual_generation_kwh=adjusted_generation,
            annual_demand_kwh=annual_demand_kwh,
            cost_per_kw=adjusted_cost,
            tariff=adjusted_tariff,
            subsidy_inr=subsidy_inr,
            annual_maintenance_rate=annual_maintenance_rate,
            credit_utilization=credit_utilization,
            export_tariff=export_tariff,
            export_fraction=export_fraction,
        )

        return {
            **result,
            "capacity_kw": capacity_kw,
            "annual_generation_kwh": adjusted_generation,
            "cost_per_kw": adjusted_cost,
            "tariff": adjusted_tariff,
            "cost_change_pct": cost_change * 100,
            "generation_change_pct": generation_change * 100,
            "tariff_change_pct": tariff_change * 100,
        }

    # 1. Calculate the unchanged baseline

    baseline = evaluate()

    baseline_savings = baseline[
        "annual_net_savings_inr"
    ]

    baseline_payback = baseline["payback_years"]

    # 2. Calculate combined financial scenarios

    scenario_results = {}

    for name, changes in scenarios.items():

        if name == "baseline":

            if any(
                changes.get(key, 0.0) != 0.0
                for key in (
                    "cost_change",
                    "generation_change",
                    "tariff_change",
                )
            ):
                raise ValueError(
                    "Baseline scenario must be unchanged."
                )

        result = evaluate(
            cost_change=changes.get(
                "cost_change", 0.0
            ),
            generation_change=changes.get(
                "generation_change", 0.0
            ),
            tariff_change=changes.get(
                "tariff_change", 0.0
            ),
        )

        result["savings_change_inr"] = (
            result["annual_net_savings_inr"]
            - baseline_savings
        )

        result["savings_change_pct"] = (
            result["savings_change_inr"]
            / baseline_savings * 100
            if baseline_savings > 0
            else None
        )

        result["payback_change_years"] = (
            result["payback_years"]
            - baseline_payback
            if result["payback_years"] is not None
            and baseline_payback is not None
            else None
        )

        scenario_results[name] = result

    # 3. Change one parameter at a time

    sensitivity = []

    parameters = {
        "installation_cost": "cost_change",
        "solar_generation": "generation_change",
        "electricity_tariff": "tariff_change",
    }

    for parameter, argument in parameters.items():

        low = evaluate(
            **{argument: -sensitivity_range}
        )

        high = evaluate(
            **{argument: sensitivity_range}
        )

        low_savings = low["annual_net_savings_inr"]
        high_savings = high["annual_net_savings_inr"]

        sensitivity.append({
            "parameter": parameter,
            "change_pct": sensitivity_range * 100,
            "low_annual_savings_inr": low_savings,
            "high_annual_savings_inr": high_savings,
            "low_payback_years": low["payback_years"],
            "high_payback_years": high["payback_years"],
            "savings_impact_inr": abs(
                high_savings - low_savings
            ),
        })

    sensitivity.sort(
        key=lambda item: item["savings_impact_inr"],
        reverse=True,
    )

    # 4. Summarize financial uncertainty

    paybacks = [
        result["payback_years"]
        for result in scenario_results.values()
        if result["payback_years"] is not None
    ]

    savings = [
        result["annual_net_savings_inr"]
        for result in scenario_results.values()
    ]

    conservative = scenario_results["conservative"]

    summary = {
        "minimum_payback_years": (
            min(paybacks) if paybacks else None
        ),
        "maximum_finite_payback_years": (
            max(paybacks) if paybacks else None
        ),
        "scenarios_without_payback": [
            name
            for name, result in scenario_results.items()
            if result["payback_years"] is None
        ],
        "minimum_annual_savings_inr": min(savings),
        "maximum_annual_savings_inr": max(savings),
        "most_sensitive_parameter": (
            sensitivity[0]["parameter"]
            if sensitivity[0]["savings_impact_inr"] > 0
            else None
        ),
        "positive_conservative_savings": (
            conservative["annual_net_savings_inr"] > 0
        ),
    }

    return {
        "baseline": scenario_results["baseline"],
        "optimistic": scenario_results["optimistic"],
        "conservative": conservative,
        "scenarios": scenario_results,
        "sensitivity": sensitivity,
        "summary": summary,
        "assumptions": {
            "scenario_type": "Illustrative stress test",
            "sensitivity_range_pct": (
                sensitivity_range * 100
            ),
            "constant_capacity": True,
            "constant_demand": True,
            "constant_subsidy": True,
            "constant_export_tariff": True,
            "probabilistic_forecast": False,
        },
    }
