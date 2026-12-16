
import streamlit as st
import plotly.express as px


def render_inputs():
    st.sidebar.header("Rooftop Details")

    total_area = st.sidebar.number_input(
        "Total rooftop area (m²)",
        min_value=0.0,
        value=1000.0,
        step=100.0
    )

    usable_fraction = st.sidebar.slider(
        "Usable rooftop fraction",
        min_value=0.0,
        max_value=1.0,
        value=0.65
    )

    area_per_kw = st.sidebar.number_input(
        "Area required per kW (m²)",
        min_value=1.0,
        value=8.0
    )

    with st.sidebar.expander("Advanced Assumptions"):
        emission_factor = st.number_input(
            "CEA national grid emission factor, FY 2023–24",
            min_value=0.0,
            value=0.727,
            step=0.001,
            format="%.3f",
            help="Historical grid emission factor in kg CO₂/kWh."
        )

    return {
        "total_area_m2": total_area,
        "usable_fraction": usable_fraction,
        "area_per_kw": area_per_kw,
        "emission_factor": emission_factor
    }


def render_dashboard(results):

    roof = results["roof"]

    st.header("Rooftop Solar Potential")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Roof Area",
        f"{roof['total_area_m2']:,.2f} m²"
    )

    col2.metric(
        "Usable Roof Area",
        f"{roof['usable_area_m2']:,.2f} m²"
    )

    col3.metric(
        "Maximum Solar Capacity",
        f"{roof['max_capacity_kw']:,.2f} kW"
    )

    st.divider()

    st.subheader("Rooftop Area Distribution")

    if roof["total_area_m2"] > 0:

        chart_data = {
            "Area Type": [
                "Usable Area",
                "Unused Area"
            ],
            "Area (m²)": [
                roof["usable_area_m2"],
                roof["total_area_m2"]
                - roof["usable_area_m2"]
            ]
        }

        fig = px.pie(
            chart_data,
            names="Area Type",
            values="Area (m²)",
            hole=0.45,
            color_discrete_sequence=[
                "#22C55E",
                "#CBD5E1"
            ]
        )

        st.plotly_chart(
            fig,
            width="stretch"
        )

    else:
        st.info("No rooftop area available.")

    st.caption(
        "Preliminary rooftop feasibility estimate. "
        "Structural suitability requires professional assessment."
    )
