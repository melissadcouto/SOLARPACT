from pathlib import Path
import json
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from app import calculate_results, load_solar_data

ROOT = Path(__file__).parent
app = FastAPI(title="SOLARPACT")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET","POST"], allow_headers=["*"])

class Plan(BaseModel):
    total_area_m2: float = Field(300, ge=0)
    budget_inr: float = Field(900000, ge=0)
    tariff: float = Field(8, ge=0)
    cost_per_kw: float = Field(60000, gt=0)
    usable_fraction: float = Field(.65, ge=0, le=1)
    alpha: float = Field(.5, ge=0, le=1)
    strategy: str = "smart"
    priority: str = "Savings First"
    building_id: str | None = None
    shading: bool = False

def serial(value):
    if isinstance(value, pd.DataFrame):
        return json.loads(value.to_json(orient="records"))
    if isinstance(value, dict):
        return {k: serial(v) for k,v in value.items()}
    if isinstance(value, list):
        return [serial(v) for v in value]
    if hasattr(value, "item"):
        return value.item()
    return value

@app.get("/api/buildings")
def buildings():
    return json.loads((ROOT / "data/christ_buildings.geojson").read_text(encoding="utf-8"))

@app.post("/api/plan")
def plan(request: Plan):
    inputs = request.model_dump()
    inputs.update(households=pd.read_csv(ROOT / "data/households.csv"), area_per_kw=8, performance_ratio=.75, credit_utilization=1, community_subsidy_inr=0, individual_subsidy_inr=0, individual_capacity_kw=3, annual_maintenance_rate=.01, target_annual_generation_kwh=8000, horizon_years=10, emission_factor=.727)
    try:
        if request.building_id:
            from engines.geometry import load_building_geojson
            path = ROOT / "data/christ_buildings.geojson"
            rows = load_building_geojson(path)
            selected = rows[rows.building_id == request.building_id]
            if selected.empty:
                raise ValueError("Unknown building")
            inputs["total_area_m2"] = float(selected.iloc[0].footprint_area_m2)
            if request.shading:
                from engines.site_shading import load_site_shading
                inputs["shading_geometry"], _ = load_site_shading(path, request.building_id)
        return serial(calculate_results(inputs, load_solar_data(), selected_priority=request.priority))
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
