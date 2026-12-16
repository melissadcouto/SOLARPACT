
from pathlib import Path

import streamlit as st

from engines.roof import assess_roof
from engines.geometry import load_building_geojson

from ui.dashboard import render_inputs, render_dashboard
from ui.map_view import render_building_map
from ui.results_view import render_extended_results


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

        # Locate building dataset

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

        # Determine rooftop area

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

        # Rooftop assessment

        roof_results = assess_roof(
            total_area_m2=total_area,
            usable_fraction=inputs["usable_fraction"],
            area_per_kw=inputs["area_per_kw"]
        )

        # Prepare results dictionary

        results = {
            "roof": roof_results,
            "assumptions": {
                "emission_factor": inputs["emission_factor"],
                "usable_fraction": inputs["usable_fraction"],
                "area_per_kw": inputs["area_per_kw"]
            }
        }

        # Dataset status

        if geojson_path == test_path:

            st.warning(
                "Demo mode: using sample building data."
            )

        elif geojson_path == real_path:

            st.success(
                "Building footprint dataset loaded."
            )

        else:

            st.info(
                "Manual rooftop assessment mode."
            )

        # Rooftop dashboard

        render_dashboard(results)

        # Building footprint analysis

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

            st.caption(
                "Building footprint area is used as a "
                "preliminary rooftop area estimate."
            )

        else:

            st.info(
                "Building dataset unavailable. "
                "Manual rooftop assessment remains available."
            )

        # Additional results dashboard

        render_extended_results(results)

        # Model assumptions

        st.divider()

        with st.expander("Model Assumptions"):

            st.write(
                "Total rooftop area:",
                total_area,
                "m²"
            )

            st.write(
                "Usable rooftop fraction:",
                inputs["usable_fraction"]
            )

            st.write(
                "Area required per kW:",
                inputs["area_per_kw"],
                "m²/kW"
            )

            st.write(
                "CEA national grid emission factor, FY 2023–24:",
                inputs["emission_factor"],
                "kg CO₂/kWh"
            )

            st.caption(
                "Emission estimates assume displacement "
                "of grid electricity."
            )

            st.caption(
                "Rooftop feasibility estimates do not replace "
                "professional structural assessments."
            )

        st.divider()

        st.caption(
            "SOLARPACT | Team HELIO X"
        )

    except (ValueError, OSError, KeyError) as error:

        st.error(f"Error: {error}")


if __name__ == "__main__":
    main()
