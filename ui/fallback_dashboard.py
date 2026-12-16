
"""
SOLARPACT - Fallback Dashboard
Team HELIO X

Independent demonstration interface.
"""

from pathlib import Path

import pandas as pd
import streamlit as st

from ui.results_view import render_extended_results, format_value


DATA_DIR = Path(__file__).resolve().parent.parent / "data"


@st.cache_data(show_spinner=False)
def cached_buildings(path):
    from engines.geometry import load_building_geojson
    return load_building_geojson(path)


def render_inputs():

    st.markdown("""
<style>
.block-container {padding-top:4.5rem; max-width:1500px;}
[data-testid="stVerticalBlock"] {gap:0.8rem;}
.solar-hero {position:relative;overflow:hidden;}
.solar-hero::after {content:"";position:absolute;right:-35px;top:-85px;width:280px;height:280px;border:1px solid #ffffff35;border-radius:50%;box-shadow:0 0 0 28px #ffffff0c,0 0 0 56px #ffffff0a;pointer-events:none;}
.solar-hero h1,.solar-hero p,.solar-kicker {position:relative;z-index:1;}
.solar-hero {background:linear-gradient(115deg,#123b2d,#245a40);color:white;
 padding:24px 30px;border-radius:18px;margin-bottom:12px;}
.solar-hero h1 {color:white;font-size:clamp(30px,4vw,46px);padding:0;margin:4px 0;}
.solar-hero p {color:#e5eee5;margin:4px 0;}
.solar-kicker {color:#f5c86b;font-size:11px;letter-spacing:2px;font-weight:700;}
[data-testid="stMetric"] {background:#fffef9;border:1px solid #d6dfd5;border-radius:14px;padding:14px;min-height:100px;}
[data-testid="stMetricValue"] {font-size:clamp(20px,2.1vw,32px);}
[data-testid="stSidebar"] h2 {font-size:1.05rem;}
[data-testid="stTabs"] button {font-weight:600;}
 
.solar-hero {background:linear-gradient(90deg,#123b2d 0%,#123b2df5 35%,#123b2d55 100%),url("https://images.unsplash.com/photo-1509391366360-2e959784a276?auto=format&fit=crop&w=1600&q=85") center right/cover no-repeat,#123b2d;min-height:280px;display:flex;flex-direction:column;justify-content:center;padding:32px;isolation:isolate;}
.solar-hero::after {display:none;}
.solar-art {display:none;position:absolute;right:0;top:0;width:48%;height:100%;z-index:0;opacity:.95;pointer-events:none;}
.solar-hero p {max-width:55%;}
.solar-hero h1 {letter-spacing:-2px;}
.solar-kicker {margin-bottom:12px;}
[data-testid="stMetric"] {transition:transform .2s ease,box-shadow .2s ease;border-top:3px solid #b9c9be;}
[data-testid="stMetric"]:hover {transform:translateY(-3px);box-shadow:0 8px 24px #123b2d16;border-top-color:#e8a317;}
@keyframes solar-rise {from {opacity:0;transform:translateY(8px)} to {opacity:1;transform:translateY(0)}}
.solar-hero {animation:solar-rise .45s ease-out;}
@media(max-width:700px){.solar-art{opacity:.23;width:65%}.solar-hero p{max-width:100%}.solar-hero{padding:22px;min-height:180px}}
@media(prefers-reduced-motion:reduce){.solar-hero{animation:none}[data-testid="stMetric"]{transition:none}}
</style>
<section class="solar-hero">
<svg class="solar-art" viewBox="0 0 460 260" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
<defs><linearGradient id="panel" x2="1" y2="1"><stop stop-color="#417c83"/><stop offset="1" stop-color="#163d50"/></linearGradient><radialGradient id="glow"><stop stop-color="#f5c86b" stop-opacity=".4"/><stop offset="1" stop-color="#f5c86b" stop-opacity="0"/></radialGradient></defs>
<circle cx="320" cy="75" r="100" fill="url(#glow)"/><circle cx="320" cy="75" r="36" fill="#f5c86b"/>
<path d="M0 220 L100 125 190 210 290 125 460 220V260H0Z" fill="#32694e"/>
<path d="M0 240 L140 185 250 225 390 175 460 205V260H0Z" fill="#214d3b"/>
<g transform="translate(125 155) skewX(-24)"><rect width="220" height="82" rx="4" fill="url(#panel)" stroke="#a5d0c5" stroke-width="2"/><path d="M55 0V82M110 0V82M165 0V82M0 27H220M0 54H220" stroke="#a5d0c5" stroke-opacity=".75"/><path d="M40 82V100M180 82V100" stroke="#c4d5c8" stroke-width="5"/></g>
</svg>
<div class="solar-kicker">HELIO X / COMMUNITY ENERGY INTELLIGENCE</div>
<h1>SOLARPACT</h1>
<p>Shared solar. Shared opportunity. Plan clean energy that works for everyone.</p>
<p style="font-size:12px;color:#f5c86b;margin-top:18px">ROOFTOP INTELLIGENCE &nbsp; / &nbsp; FAIR ENERGY ACCESS</p>
</section>
""", unsafe_allow_html=True)



    st.sidebar.title("SOLARPACT")
    st.sidebar.caption("Shared Solar. Shared Opportunity.")

    st.sidebar.header("01 · Rooftop")

    mapped_area = None
    site_geometry = None
    cached_map = DATA_DIR / "christ_buildings.geojson"
    mode = st.sidebar.radio("Rooftop source", ["Manual assessment", "Building map"])
    if mode == "Building map":
        if cached_map.exists():
            try:
                from engines.geometry import load_building_geojson
                from ui.map_view import render_building_map
                buildings = cached_buildings(str(cached_map))
                areas = buildings.set_index("building_id")["footprint_area_m2"].to_dict()
                selected = st.selectbox("Select rooftop", buildings["building_id"].tolist(), format_func=lambda bid: f"{bid} · {areas[bid]:,.0f} m²")
                render_building_map(buildings, cached_map, selected_id=selected)
                mapped_area = float(buildings.loc[buildings["building_id"] == selected, "footprint_area_m2"].iloc[0])
                st.caption("Mapped footprint is an estimate of roof plan area, not a structural survey.")
                if st.checkbox("Estimate building-specific shading", value=False):
                    from engines.site_shading import load_site_shading
                    try:
                        site_geometry, height_source = load_site_shading(cached_map, selected)
                        st.caption(f"Target height: {site_geometry['target_height_m']:.1f} m — {height_source}. Neighbour heights may also be estimated. Missing buildings, trees and terrain are not modelled.")
                    except ValueError as exc:
                        st.warning(f"Site shading unavailable: {exc}")
            except (ValueError, OSError, ImportError) as exc:
                st.warning(f"Building map unavailable: {exc}. Use manual assessment.")
        else:
            st.info("No verified cached building footprints available. Manual assessment remains available.")

    total_area = st.sidebar.number_input(
        "Total rooftop area (m2)",
        min_value=0.0,
        value=300.0,
        step=50.0,
        disabled=mapped_area is not None,
    )
    if mapped_area is not None:
        total_area = mapped_area
        st.sidebar.metric("Mapped footprint", f"{mapped_area:,.1f} m²")

    usable_fraction = st.sidebar.slider(
        "Usable rooftop fraction",
        0.0, 1.0, 0.65, 0.05,
    )

    area_per_kw = st.sidebar.number_input(
        "Area required per kWp (m2)",
        min_value=1.0,
        value=8.0,
    )

    st.sidebar.header("02 · Community")

    households = pd.read_csv(
        DATA_DIR / "households.csv"
    )

    st.caption(("OpenStreetMap footprint estimate" if mapped_area is not None else "Manual rooftop estimate") + " · Editable demonstration household demand")

    with st.expander("Edit household consumption"):

        households = st.data_editor(
            households,
            hide_index=True,
            num_rows="dynamic",
            width="stretch",
            column_config={
                "household_id": st.column_config.TextColumn(
                    "Household ID",
                    required=True,
                ),
                "monthly_consumption_kwh":
                    st.column_config.NumberColumn(
                        "Monthly consumption (kWh)",
                        min_value=0.0,
                        required=True,
                    ),
            },
        )

    st.sidebar.metric(
        "Participating households",
        len(households),
    )

    st.sidebar.metric(
        "Monthly community demand",
        f"{households['monthly_consumption_kwh'].sum():,.0f} kWh",
    )

    st.sidebar.header("03 · Budget & electricity")

    budget = st.sidebar.number_input(
        "Installation budget (INR)",
        min_value=0.0,
        value=900000.0,
        step=50000.0,
    )

    cost_per_kw = st.sidebar.number_input(
        "Installation cost per kWp (INR)",
        min_value=1.0,
        value=60000.0,
        step=5000.0,
    )

    tariff = st.sidebar.number_input(
        "Electricity tariff (INR/kWh)",
        min_value=0.0,
        value=8.0,
        step=0.5,
    )

    st.sidebar.header("04 · Energy sharing")

    strategy = st.sidebar.selectbox(
        "Allocation strategy",
        ["smart", "equal", "demand"],
        format_func=lambda value: {
            "smart": "Smart FairShare",
            "equal": "Equal allocation",
            "demand": "Demand-based allocation",
        }[value],
    )

    alpha = st.sidebar.slider(
        "Demand-based allocation weight",
        0.0, 1.0, 0.5, 0.05,
        help="0 = equal allocation; 1 = demand-based.",
    )

    credit_utilization = st.sidebar.slider(
        "Credit utilization",
        0.0, 1.0, 1.0, 0.05,
    )

    with st.sidebar.expander("Advanced Assumptions"):

        performance_ratio = st.slider(
            "Performance ratio",
            0.0, 1.0, 0.75, 0.05,
        )

        maintenance = st.slider(
            "Annual maintenance (%)",
            0.0, 10.0, 1.0, 0.5,
        ) / 100

        community_subsidy = st.number_input(
            "Community subsidy (INR)",
            min_value=0.0,
            value=0.0,
        )

        individual_subsidy = st.number_input(
            "Individual subsidy (INR)",
            min_value=0.0,
            value=0.0,
        )

        st.caption(
            "Subsidies require verified eligibility."
        )

        individual_capacity = st.number_input(
            "Individual system capacity (kWp)",
            min_value=0.1,
            value=3.0,
        )

        target = st.number_input(
            "Annual generation target (kWh)",
            min_value=0.0,
            value=8000.0,
            step=1000.0,
        )

        horizon = st.slider(
            "Planning horizon (years)",
            1, 25, 10,
        )

        emission_factor = st.number_input(
            "Grid emission factor (kg CO2/kWh)",
            min_value=0.0,
            value=0.727,
            format="%.3f",
        )

        st.caption(
            "Historical CEA national reference, FY 2023-24."
        )

    with st.sidebar.expander("Shading Simulation"):

        enable_shading = st.checkbox(
            "Simulate structural shading",
            value=False,
        )

        shading_loss = st.slider(
            "Assumed shading loss (%)",
            0, 100, 15,
        )

        st.caption(
            "Used only when building-specific shading is not enabled. Illustrative uniform monthly loss, "
            "not measured building-specific shading."
        )

    with st.sidebar.expander("Financial Scenarios"):

        self_consumption = st.slider(
            "Self-consumption fraction",
            0.0, 1.0, 0.60, 0.05,
        )

        export_tariff = st.number_input(
            "Assumed export tariff (INR/kWh)",
            min_value=0.0,
            value=0.0,
            step=0.5,
        )

        export_fraction = st.slider(
            "Export fraction",
            0.0, 1.0, 1.0, 0.05,
        )

        vnm_utilization = st.slider(
            "Simulated VNM credit utilization",
            0.0, 1.0, 0.90, 0.05,
        )

    inputs = {
        "total_area_m2": total_area,
        "usable_fraction": usable_fraction,
        "area_per_kw": area_per_kw,
        "households": households,
        "budget_inr": budget,
        "cost_per_kw": cost_per_kw,
        "tariff": tariff,
        "performance_ratio": performance_ratio,
        "strategy": strategy,
        "alpha": alpha,
        "credit_utilization": credit_utilization,
        "community_subsidy_inr": community_subsidy,
        "individual_subsidy_inr": individual_subsidy,
        "individual_capacity_kw": individual_capacity,
        "annual_maintenance_rate": maintenance,
        "target_annual_generation_kwh": target,
        "horizon_years": horizon,
        "emission_factor": emission_factor,
        "self_consumption_fraction": self_consumption,
        "export_tariff": export_tariff,
        "export_fraction": export_fraction,
        "vnm_credit_utilization": vnm_utilization,
    }

    if site_geometry is not None:
        inputs["shading_geometry"] = site_geometry
    elif enable_shading:
        inputs["monthly_shading"] = pd.DataFrame({
            "month": list(range(1, 13)),
            "shading_loss_fraction": [
                shading_loss / 100
            ] * 12,
        })

    return inputs


def render_dashboard(results):

    roof = results["roof"]
    assumptions = results["assumptions"]

    st.header("Community Solar Overview")

    st.caption("Recommended plan · " + assumptions["selected_scenario"])

    st.subheader("Your community at a glance")
    a, b, c = st.columns(3)
    a.metric("Annual clean energy", format_value(results["solar"]["annual_generation_kwh"], " kWh"))
    b.metric("Annual net savings", format_value(results["finance"]["annual_net_savings_inr"], " INR"))
    c.metric("Annual CO₂ avoided", format_value(results["impact"]["annual_co2_avoided_tonnes"], " tonnes"))

    st.subheader("Rooftop capacity")
    col1, col2, col3, col4 = st.columns(4)

    col1.metric(
        "Total rooftop area",
        f"{roof['total_area_m2']:,.1f} m²",
    )

    col2.metric(
        "Usable rooftop area",
        f"{roof['usable_area_m2']:,.1f} m2",
    )

    col3.metric(
        "Maximum capacity",
        f"{roof['max_capacity_kw']:,.2f} kWp",
    )

    col4.metric(
        "Selected capacity",
        f"{assumptions['selected_capacity_kw']:,.2f} kWp",
    )

    st.caption(
        "Estimated rooftop potential, subject to "
        "professional structural assessment."
    )

    st.markdown("""
<style>
.solar-section-label {font-size:11px;font-weight:700;letter-spacing:2px;color:#28704d;margin-top:12px;}
[data-testid="stRadio"] div[role="radiogroup"] {flex-wrap:wrap;gap:8px;}
[data-testid="stRadio"] div[role="radiogroup"] label {border:1px solid #d6dfd5;border-radius:10px;padding:8px 12px;background:#fffef9;transition:background .2s,border-color .2s;}
[data-testid="stRadio"] div[role="radiogroup"] label:hover {border-color:#28704d;background:#eaf0e8;}
.solar-story {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:12px;margin:8px 0 16px;}
.solar-story article {border:1px solid #d6dfd5;border-radius:14px;background:#fffef9;padding:16px;}
.solar-story strong {display:block;color:#123b2d;font-size:17px;margin:6px 0;}
.solar-story span {font-size:13px;color:#476354;}
.solar-story svg {width:32px;height:32px;stroke:#28704d;fill:none;stroke-width:1.6;}
@media(max-width:700px){.solar-story{grid-template-columns:1fr;}}
</style>
<div class="solar-section-label">THE COMMUNITY ADVANTAGE</div>
<div class="solar-story">
<article><svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="23" cy="7" r="4"/><path d="M3 14H24L29 26H1Z M9 14L7 26M16 14V26M22 14L25 26M3 20H27"/></svg><strong>Unlock rooftop potential</strong><span>Turn available roof space into a practical clean energy plan.</span></article>
<article><svg viewBox="0 0 32 32" aria-hidden="true"><circle cx="16" cy="8" r="4"/><circle cx="5" cy="14" r="3"/><circle cx="27" cy="14" r="3"/><path d="M9 28V22Q16 14 23 22V28M1 26V23Q5 17 9 23M23 23Q27 17 31 23V26"/></svg><strong>Share the opportunity</strong><span>Allocate modeled energy credits across participating households.</span></article>
<article><svg viewBox="0 0 32 32" aria-hidden="true"><path d="M4 4V28H29M8 22L15 15L20 19L29 7M22 7H29V14"/></svg><strong>Invest with confidence</strong><span>Compare budget, savings and climate priorities before deciding.</span></article>
</div>
""", unsafe_allow_html=True)
    st.subheader("Explore your energy plan")
    sections = {"Solar Analytics":"solar", "Financial Intelligence":"finance", "Smart FairShare":"fairshare", "Shared Solar":"community", "Solar Optimizer":"optimization", "Climate Impact":"impact"}
    section = st.radio("Explore a topic", list(sections), horizontal=True, label_visibility="collapsed", key="analytics_section")
    render_extended_results({sections[section]: results[sections[section]]})

    st.divider()
    st.header("Structural Shading")

    shading = results["shading"]

    if shading["enabled"]:

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Unshaded generation",
            f"{shading['annual_unshaded_generation_kwh']:,.0f} kWh",
        )

        col2.metric(
            "Annual energy loss",
            f"{shading['annual_shading_loss_kwh']:,.0f} kWh",
        )

        col3.metric(
            "Shading loss",
            f"{shading['annual_shading_loss_pct']:.1f}%",
        )

        st.bar_chart(
            shading["monthly_shading"].set_index("month")[
                "shading_loss_fraction"
            ] * 100
        )

        st.caption(
            "Shading chart shows monthly energy loss "
            "as a percentage."
        )

    else:
        st.info("Shading is currently off. Enable Shading Simulation in the sidebar for an illustrative loss, or choose Building map and enable building-specific shading.")

    st.divider()
    st.header("Alternative Financial Scenarios")

    scenario_rows = []

    scenario_names = {
        "self_consumption": "Self-consumption",
        "grid_export": "Grid export",
        "virtual_net_metering": "Virtual Net Metering",
    }

    for key, scenario in results[
        "financial_scenarios"
    ].items():

        scenario_rows.append({
            "Scenario": scenario_names.get(key, key),
            "Annual net savings (INR)": round(
                scenario["annual_net_savings_inr"], 2
            ),
            "Annual export revenue (INR)": round(
                scenario["annual_export_revenue_inr"], 2
            ),
            "Payback (years)": (
                round(scenario["payback_years"], 2)
                if scenario["payback_years"] is not None
                else None
            ),
        })

    scenario_table = pd.DataFrame(scenario_rows)

    display_table = scenario_table.copy()
    for column in ["Annual net savings (INR)", "Annual export revenue (INR)"]:
        display_table[column] = display_table[column].map(lambda value: format_value(value, " INR"))
    st.dataframe(display_table, hide_index=True, width="stretch")

    st.bar_chart(
        scenario_table.set_index("Scenario")[
            "Annual net savings (INR)"
        ], color="#28704D"
    )

    st.caption(
        "Separate hypothetical pooled-demand scenarios. "
        "These savings are not added to FairShare savings."
    )

    st.divider()

    st.header("Methodology & data confidence")
    st.markdown("**Roof geometry:** OpenStreetMap building footprints or manual inputs.  "
                "**Solar resource:** cached NASA POWER monthly irradiance for Bengaluru.  "
                "**Demand:** editable demonstration household data.  "
                "**Finance:** user-entered tariff and costs; subsidies and virtual net metering are conditional scenarios.")
    st.caption("This is a planning tool, not a structural survey, engineering certification or utility approval.")
    with st.expander("Model assumptions and limitations"):

        st.dataframe(pd.DataFrame([{"Assumption": key.replace("_", " ").capitalize(), "Value": str(value)} for key, value in assumptions.items() if key != "disclaimer"]), hide_index=True, width="stretch")

    st.warning(assumptions["disclaimer"])

    st.caption(
        "SOLARPACT | Team HELIO X | "
        "Shared Solar. Shared Opportunity."
    )
