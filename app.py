
from pathlib import Path

import streamlit as st

from engines.roof import assess_roof
from engines.geometry import load_building_geojson
from ui.dashboard import render_inputs, render_dashboard
from ui.map_view import render_building_map


st.set_page_config(
    page_title="SOLARPACT",
    page_icon="☀️",
    layout="wide"
)

DATA_DIR = Path(__file__).resolve().parent / "data"


def main():

    st.title("☀️ SOLARPACT")

    st.caption(
        "Shared Solar Feasibility and Energy Allocation Platform"
    )

    inputs = render_inputs()

    try:

        real_path = DATA_DIR / "buildings.geojson"
        test_path = DATA_DIR / "test_buildings.geojson"

        buildings = None
        geojson_path = None

        if real_path.exists():
            geojson_path = real_path

        elif test_path.exists():
            geojson_path = test_path

        if geojson_path is not None:

            buildings = load_building_geojson(
                str(geojson_path)
            )

        total_area = inputs["total_area_m2"]

        if buildings is not None and not buildings.empty:

            use_building_area = st.sidebar.checkbox(
                "Use building footprint area",
                value=True
            )

            if use_building_area:

                total_area = float(
                    buildings["footprint_area_m2"].sum()
                )

        roof_results = assess_roof(
            total_area_m2=total_area,
            usable_fraction=inputs["usable_fraction"],
            area_per_kw=inputs["area_per_kw"]
        )

        results = {
            "roof": roof_results,
            "assumptions": {
                "emission_factor": inputs["emission_factor"]
            }
        }

        if geojson_path == test_path:

            st.warning(
                "Demo mode: using sample building data."
            )

        render_dashboard(results)

        st.divider()

        st.header("Building Footprint Analysis")

        if buildings is not None and not buildings.empty:

            col1, col2 = st.columns(2)

            col1.metric(
                "Number of Buildings",
                len(buildings)
            )

            col2.metric(
                "Total Building Footprint",
                f"{buildings['footprint_area_m2'].sum():,.2f} m²"
            )

            st.dataframe(
                buildings,
                width="stretch"
            )

            render_building_map(
                buildings,
                geojson_path
            )

        else:

            st.info(
                "Building dataset is not available. "
                "Manual rooftop assessment remains available."
            )

        with st.expander("Model Assumptions"):

            st.write(
                "Usable rooftop fraction:",
                inputs["usable_fraction"]
            )

            st.write(
                "Area required per kW:",
                inputs["area_per_kw"],
                "m²"
            )

            st.write(
                "Grid emission factor:",
                inputs["emission_factor"],
                "kg CO₂/kWh"
            )

        st.divider()

        st.caption(
            "SOLARPACT | Team HELIO X"
        )

    except (ValueError, OSError, KeyError) as error:

        st.error(f"Error: {error}")


if __name__ == "__main__":
    main()
