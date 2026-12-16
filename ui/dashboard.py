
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
        min_value=0.1,
        max_value=1.0,
        value=0.65
    )

    area_per_kw = st.sidebar.number_input(
        "Area required per kW (m²)",
        min_value=1.0,
        value=8.0
    )

    return {
        "total_area_m2": total_area,
        "usable_fraction": usable_fraction,
        "area_per_kw": area_per_kw
    }


def render_dashboard(results):
    st.title("☀️ SOLARPACT")
    st.subheader("Shared Rooftop Solar Feasibility Dashboard")

    st.write(
        "Estimate rooftop solar potential using building area."
    )

    roof = results["roof"]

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
    st.subheader("Rooftop Area Analysis")

    chart_data = {
        "Area Type": ["Usable Area", "Unused Area"],
        "Area (m²)": [
            roof["usable_area_m2"],
            roof["total_area_m2"] - roof["usable_area_m2"]
        ]
    }

    fig = px.pie(
        chart_data,
        names="Area Type",
        values="Area (m²)",
        title="Rooftop Area Distribution",
        hole=0.45
    )

    st.plotly_chart(fig, width="stretch")

    st.info(
        "This is an initial rooftop feasibility estimate, "
        "not a certified structural assessment."
    )
