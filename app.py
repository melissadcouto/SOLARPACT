
import streamlit as st

from engines.roof import assess_roof
from engines.geometry import load_building_geojson
from ui.dashboard import render_inputs, render_dashboard


st.set_page_config(
    page_title="SOLARPACT",
    page_icon="☀️",
    layout="wide"
)


def main():
    st.title("☀️ SOLARPACT")
    st.caption("Shared Rooftop Solar Feasibility Dashboard")

    # Collect rooftop inputs
    inputs = render_inputs()

    try:
        # Rooftop assessment
        roof_results = assess_roof(
            total_area_m2=inputs["total_area_m2"],
            usable_fraction=inputs["usable_fraction"],
            area_per_kw=inputs["area_per_kw"]
        )

        results = {
            "roof": roof_results
        }

        # Display rooftop dashboard
        render_dashboard(results)

        # Building footprint analysis
        st.divider()
        st.header("Building Footprint Analysis")

        buildings = load_building_geojson(
            "data/test_buildings.geojson"
        )

        st.success("Building footprint data loaded successfully!")

        st.dataframe(
            buildings,
            use_container_width=True
        )

        total_building_area = buildings[
            "footprint_area_m2"
        ].sum()

        st.metric(
            "Total Building Footprint Area",
            f"{total_building_area:,.2f} m²"
        )

        st.caption(
            "Note: Building footprint area is an estimate, "
            "not a certified rooftop structural assessment."
        )

    except (ValueError, OSError) as error:
        st.error(f"Error: {error}")


if __name__ == "__main__":
    main()
