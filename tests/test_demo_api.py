from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from api import app

client = TestClient(app)


def test_default_api_and_manual_demo():
    r = client.post("/api/plan", json={})
    assert r.status_code == 200, r.text
    assert r.json()["solar"]["annual_generation_kwh"] == pytest.approx(21201.413625)
    d = client.post("/api/plan", json={
        "total_area_m2": 1000, "budget_inr": 1650000, "cost_per_kw": 55000,
        "emission_factor": 0.727, "export_tariff": 3, "strategy": "smart",
    })
    assert d.status_code == 200, d.text
    data = d.json()
    assert data["assumptions"]["selected_capacity_kw"] <= 30
    assert len(data["solar"]["monthly_generation"]) == 12
    assert len(data["fairshare"]) == 15
    assert data["impact"]["annual_co2_avoided_tonnes"] == pytest.approx(
        data["solar"]["annual_generation_kwh"] * .727 / 1000
    )
    assert sum(x["allocated_kwh"] for x in data["fairshare"]) == pytest.approx(
        data["solar"]["average_monthly_generation_kwh"]
    )
    assert data["assumptions"]["export_tariff"] == 3


def test_rooftop_geometry_and_shading():
    data = client.get("/api/buildings")
    assert data.status_code == 200
    features = data.json()["features"]
    assert len(features) == 922
    bid = str(features[0]["properties"]["building_id"])
    r = client.post("/api/plan", json={"building_id": bid, "shading": True})
    assert r.status_code == 200, r.text
    value = r.json()
    assert value["roof"]["total_area_m2"] > 0
    assert value["shading"]["enabled"] is True
    assert value["shading"]["annual_shading_loss_kwh"] >= 0


def test_priority_and_invalid_inputs():
    r = client.post("/api/plan", json={"priority":"Climate First","strategy":"demand"})
    assert r.status_code == 200
    assert r.json()["assumptions"]["selected_scenario"] == "Climate First"
    assert r.json()["assumptions"]["allocation_strategy"] == "demand"
    assert client.post("/api/plan", json={"budget_inr":-1}).status_code == 422
    assert client.post("/api/plan", json={"building_id":"invalid"}).status_code == 422


def test_production_frontend_if_built():
    assert client.get("/api/health").json()["status"] == "ok"
    if not (Path(__file__).parents[1] / "web" / "dist" / "index.html").is_file():
        pytest.skip("Production frontend not built")
    response = client.get("/")
    assert response.status_code == 200
    assert "SOLARPACT" in response.text
