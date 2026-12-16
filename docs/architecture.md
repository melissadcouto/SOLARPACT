# SOLARPACT - Technical Architecture

## 1. Project
Team: HELIO X
Problem: Rooftop Solar Feasibility and Community Decision Support
Application: Python and Streamlit

## 2. Member Responsibilities
Melissa: backend-optimization
- FairShare energy allocation
- Community financial comparison
- Budget optimisation
- Application integration and testing

Irene: solar-analytics
- Solar generation
- Financial modelling
- Environmental impact
- Solar irradiance data

Aksa: frontend-roof
- Rooftop assessment
- Building geometry
- Streamlit dashboard
- Visualisations

## 3. Shared Units
Area: square metres
Capacity: kWp
Energy: kWh
Irradiance: kWh/m2/day
Currency: INR
Ratios: 0 to 1
Percentages: 0 to 100

## 4. Roof Engine
File: engines/roof.py

assess_roof(total_area_m2, usable_fraction=0.65, area_per_kw=8.0)

Returns:
- total_area_m2
- usable_area_m2
- max_capacity_kw

Support structural constraints and shading estimates.
Distinguish estimated roof area from verified usable area.

## 5. Solar Engine
File: engines/solar.py

calculate_generation(capacity_kw, monthly_ghi, performance_ratio=0.75)

monthly_ghi columns:
- month
- ghi_kwh_m2_day
- days

Monthly generation = capacity * GHI * days * performance ratio

Returns:
- monthly_generation
- annual_generation_kwh
- average_monthly_generation_kwh
- annual_yield_kwh_per_kw

monthly_generation is a DataFrame with generation_kwh added.
Annual specific yield must be independent of installed capacity.
Account for seasonal variation and documented shading losses.
Avoid counting shading losses twice.

## 6. Finance Engine
File: engines/finance.py

calculate_finance(capacity_kw, annual_generation_kwh, annual_demand_kwh, cost_per_kw, tariff, subsidy_inr=0.0, annual_maintenance_rate=0.01, credit_utilization=1.0)

Returns:
- gross_cost_inr
- subsidy_inr
- net_cost_inr
- annual_utilized_energy_kwh
- annual_gross_savings_inr
- annual_maintenance_inr
- annual_net_savings_inr
- monthly_net_savings_inr
- payback_years

Gross cost = capacity * cost per kW
Utilized energy = min(generation * credit utilization, demand)
Gross savings = utilized energy * tariff
Maintenance = gross cost * maintenance rate
Net savings = gross savings - maintenance
Payback = net investment / annual net savings
Return None for payback if savings are nonpositive.
Do not assume automatic subsidy eligibility.

## 7. Environmental Impact
File: engines/impact.py

calculate_impact(annual_generation_kwh, emission_factor)

Returns:
- annual_co2_avoided_kg
- annual_co2_avoided_tonnes

Document emission factor and grid displacement assumptions.

## 8. FairShare Engine
File: engines/fairshare.py

allocate_energy(households, monthly_generation_kwh, tariff, strategy="smart", alpha=0.5, credit_utilization=1.0)

Households DataFrame columns:
- household_id
- monthly_consumption_kwh

Strategies:
- equal: equal allocation
- demand: consumption proportional allocation
- smart: hybrid equal and demand allocation

Smart weight = (1-alpha)/N + alpha*demand/total_demand

If total demand is zero, use equal allocation.

Returns DataFrame:
- household_id
- monthly_consumption_kwh
- allocation_pct
- allocated_kwh
- utilized_kwh
- surplus_kwh
- monthly_savings_inr
- demand_coverage_pct

Utilized = min(allocated * credit_utilization, demand)
Surplus = allocated - utilized
Savings = utilized * tariff
Coverage = utilized / demand * 100
Zero demand gives zero coverage.
Total allocated energy must equal available generation.

## 9. Community Comparison
File: engines/community.py

compare_community(capacity_kw, households, annual_generation_kwh, cost_per_kw, tariff, individual_capacity_kw=3.0, community_subsidy_inr=0.0, individual_subsidy_inr=0.0, annual_maintenance_rate=0.01, credit_utilization=1.0)

Returns:
- household_count
- shared
- individual
- upfront_reduction_pct

Shared and individual dictionaries contain:
- capacity_per_household_kw
- investment_per_household_inr
- annual_generation_per_household_kwh
- monthly_generation_per_household_kwh
- annual_net_savings_per_household_inr
- monthly_net_savings_per_household_inr
- payback_years
- cost_per_equivalent_kw_inr

Use equal investment sharing and the same specific solar yield.
Reuse the finance engine.
Return None for unavailable comparisons.

## 10. Budget Optimizer
File: engines/optimizer.py

optimize_capacity(max_capacity_kw, budget_inr, cost_per_kw, annual_demand_kwh, annual_yield_kwh_per_kw, tariff, target_annual_generation_kwh=None, annual_maintenance_rate=0.01, credit_utilization=1.0, horizon_years=10, step_kw=0.5)

Returns:
- budget_first
- savings_first
- climate_first
- candidates
- warnings

Candidate fields:
- capacity_kw
- investment_inr
- annual_generation_kwh
- annual_net_savings_inr
- horizon_net_benefit_inr
- payback_years

Budget first: lowest investment meeting energy target.
Savings first: maximum horizon net benefit.
Climate first: maximum generation.
Include zero and maximum feasible capacity.
Never exceed roof capacity or budget.
Return None when target is missing or infeasible.
Recommendations may coincide.
Net benefit is undiscounted.

## 11. Dashboard
File: ui/dashboard.py

render_inputs()
render_dashboard(results)

Input dictionary:
- total_area_m2
- usable_fraction
- area_per_kw
- households
- budget_inr
- cost_per_kw
- tariff
- performance_ratio
- strategy
- alpha
- credit_utilization
- community_subsidy_inr
- individual_subsidy_inr
- individual_capacity_kw
- annual_maintenance_rate
- target_annual_generation_kwh
- horizon_years
- emission_factor

Results dictionary:
- roof
- solar
- finance
- impact
- community
- fairshare
- optimization
- assumptions

## 12. Application Integration
File: app.py

Collect inputs.
Assess rooftop.
Calculate solar generation.
Calculate finances and environmental impact.
Allocate household energy.
Compare shared and individual solar.
Optimise system capacity.
Render dashboard.

## 13. Data
data/households.csv:
household_id,monthly_consumption_kwh

data/solar_bengaluru.csv:
month,ghi_kwh_m2_day,days

data/buildings.csv:
building_id,latitude,longitude,footprint_area_m2

data/buildings.geojson:
Building polygons in WGS84.

data/assumptions.json:
Sources, units and verification details.

Label simulated household data clearly.

## 14. Data Sources
NASA POWER: solar irradiance.
OpenStreetMap: building footprints.
Official government and DISCOM sources: tariff and subsidy rules.
Record sources in docs/sources.md.
Cache data for offline demonstrations.

## 15. Validation
Reject negative values, NaN and infinity.
Reject invalid ratios and unknown strategies.
Reject empty households and duplicate household IDs.
Reject missing required columns.
Cost per kW, area per kW and optimisation step must be positive.
Use ValueError for invalid inputs.

## 16. Testing
File: tests/test_engines.py

Test energy conservation.
Test zero demand and zero generation.
Test invalid inputs.
Test roof and budget constraints.
Test financial calculations.
Test allocation strategies.

## 17. GitHub Workflow
main: stable integrated application.
solar-analytics: Irene.
frontend-roof: Aksa.
backend-optimization: Melissa.

Work only on assigned branches.
Commit and push regularly.
Merge through reviewed pull requests.
Do not commit virtual environments or credentials.

## 18. Scientific and Regulatory Limitations
Roof footprints are approximate.
Shading estimates are not certified engineering assessments.
Virtual net metering is a simulated scenario unless eligibility is verified.
Tariffs and subsidies must be documented.
SmartShare is a proposed allocation model, not an approved utility mechanism.
Financial results are estimates, not guarantees.
