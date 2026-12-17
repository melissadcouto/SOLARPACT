from pathlib import Path
import json
import pandas as pd
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from typing import Literal
from pydantic import BaseModel, Field
from app import calculate_results, load_solar_data

ROOT = Path(__file__).parent
app = FastAPI(title="SOLARPACT")
app.add_middleware(CORSMiddleware, allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"], allow_methods=["GET","POST"], allow_headers=["*"])

class Plan(BaseModel):
    household_demands: list[float] | None = Field(None, min_length=1, max_length=100)
    total_area_m2: float = Field(300, ge=0)
    budget_inr: float = Field(900000, ge=0)
    tariff: float = Field(8, ge=0)
    cost_per_kw: float = Field(60000, gt=0)
    usable_fraction: float = Field(.65, ge=0, le=1)
    alpha: float = Field(.5, ge=0, le=1)
    strategy: Literal["equal", "demand", "smart"] = "smart"
    priority: Literal["Budget First", "Savings First", "Climate First"] = "Savings First"
    building_id: str | None = None
    shading: bool = False
    emission_factor: float = Field(.727, ge=0, le=3)
    export_tariff: float = Field(0, ge=0, le=50)
    target_annual_generation_kwh: float = Field(8000, ge=0)
    horizon_years: int = Field(10, ge=1, le=30)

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

@app.get("/api/health")
def health():
    return {"status": "ok", "project": "SOLARPACT", "engine": "Python", "frontend": (ROOT / "web/dist/index.html").exists()}

@app.get("/api/buildings")
def buildings():
    return json.loads((ROOT / "data/christ_buildings.geojson").read_text(encoding="utf-8"))

@app.post("/api/plan")
def plan(request: Plan):
    inputs = request.model_dump()
    inputs.update(households=pd.read_csv(ROOT / "data/households.csv"), area_per_kw=8, performance_ratio=.75, credit_utilization=1, community_subsidy_inr=0, individual_subsidy_inr=0, individual_capacity_kw=3, annual_maintenance_rate=.01)
    try:
        if request.household_demands is not None:
            import math
            if any(not math.isfinite(v) or v < 0 or v > 100000 for v in request.household_demands):
                raise ValueError('Invalid household consumption')
            inputs['households'] = pd.DataFrame({'household_id': [f'H{i+1}' for i in range(len(request.household_demands))], 'monthly_consumption_kwh': request.household_demands})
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

# Serve the production React demo on the same origin as the Python API.
# This is registered after the API routes; the existing Vite development flow still works.
WEB_DIST = ROOT / "web" / "dist"
if (WEB_DIST / "index.html").is_file():
    app.mount("/", StaticFiles(directory=WEB_DIST, html=True), name="solarpact-web")
