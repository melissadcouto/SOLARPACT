"""Integration checks for advanced analytics returned by the React API."""

import pytest
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)


def test_api_exposes_advanced_analytics_with_consistent_totals():
    response = client.post("/api/plan", json={})
    assert response.status_code == 200, response.text
    data = response.json()
    annual = data["solar"]["annual_generation_kwh"]

    seasonal = data["seasonal_balance"]
    monthly = seasonal["monthly_balance"]
    summary = seasonal["summary"]

    assert len(monthly) == 12
    assert [m["month"] for m in monthly] == list(range(1, 13))
    assert summary["annual_generation_kwh"] == pytest.approx(annual)
    assert sum(m["generation_kwh"] for m in monthly) == pytest.approx(annual)
    assert summary["annual_utilized_kwh"] + summary["annual_surplus_kwh"] == pytest.approx(annual)
    assert summary["annual_utilized_kwh"] + summary["annual_deficit_kwh"] == pytest.approx(summary["annual_demand_kwh"])
    assert seasonal["assumptions"]["inter_month_credit_carryover"] is False

    sensitivity = data["sensitivity"]
    assert sensitivity["available"] is True
    assert set(sensitivity["scenarios"]) == {"optimistic", "baseline", "conservative"}
    baseline = sensitivity["baseline"]
    assert baseline["annual_generation_kwh"] == pytest.approx(annual)
    assert baseline["capacity_kw"] == pytest.approx(data["assumptions"]["selected_capacity_kw"])
    assert baseline["net_cost_inr"] == pytest.approx(data["finance"]["net_cost_inr"])
    assert len(sensitivity["sensitivity"]) == 3


def test_shaded_api_solar_matches_seasonal_and_sensitivity():
    buildings = client.get("/api/buildings")
    assert buildings.status_code == 200
    building_id = buildings.json()["features"][0]["properties"]["building_id"]
    response = client.post("/api/plan", json={"building_id": str(building_id), "shading": True})
    assert response.status_code == 200, response.text
    data = response.json()
    annual = data["solar"]["annual_generation_kwh"]
    assert data["shading"]["enabled"] is True
    assert data["seasonal_balance"]["summary"]["annual_generation_kwh"] == pytest.approx(annual)
    assert data["sensitivity"]["baseline"]["annual_generation_kwh"] == pytest.approx(annual)


def test_zero_budget_has_no_positive_payback():
    response = client.post("/api/plan", json={"budget_inr": 0})
    assert response.status_code == 200, response.text
    data = response.json()
    assert data["solar"]["annual_generation_kwh"] == 0
    assert data["seasonal_balance"]["summary"]["annual_generation_kwh"] == 0
    assert data["sensitivity"]["baseline"]["payback_years"] is None
