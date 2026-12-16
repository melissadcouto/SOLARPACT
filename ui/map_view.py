
import json
import folium
import streamlit as st

from html import escape
from streamlit_folium import st_folium


def render_building_map(buildings, geojson_path=None, selected_id=None):

    st.subheader("Interactive Building Map")

    if buildings.empty:
        st.warning("No building data available.")
        return

    center_lat = float(buildings["latitude"].mean())
    center_lon = float(buildings["longitude"].mean())

    building_map = folium.Map(
        location=[center_lat, center_lon],
        zoom_start=17,
        tiles="OpenStreetMap"
    )

    if geojson_path is not None:

        with open(
            geojson_path,
            "r",
            encoding="utf-8"
        ) as file:
            geojson_data = json.load(file)

        areas = buildings.set_index('building_id')['footprint_area_m2'].to_dict()
        for feature in geojson_data['features']:
            props = feature['properties']
            props['display_area'] = f"{areas.get(props['building_id'], 0):,.2f} m²"

        footprint_layer = folium.GeoJson(
            geojson_data,
            name="Building Footprints",
            tooltip=folium.GeoJsonTooltip(fields=["building_id", "display_area"], aliases=["Building:", "Footprint:"]),
            popup=folium.GeoJsonPopup(fields=["building_id", "display_area"], aliases=["Building:", "Footprint:"]),
            style_function=lambda feature: {
                "fillColor": "#E8A317" if selected_id is not None and feature.get("properties", {}).get("building_id") == selected_id else "#22C55E",
                "color": "#15803D",
                "weight": 1,
                "fillOpacity": 0.28
            }
        ).add_to(building_map)

        bounds = footprint_layer.get_bounds()

        if bounds and all(
            value is not None
            for point in bounds
            for value in point
        ):
            building_map.fit_bounds(bounds)

    for _, building in buildings.iterrows():

        if geojson_path is not None and building["building_id"] != selected_id:
            continue

        building_id = escape(
            str(building["building_id"])
        )

        popup_text = (
            f"Building ID: {building_id}<br>"
            f"Footprint Area: "
            f"{building['footprint_area_m2']:,.2f} m²"
        )

        folium.CircleMarker(
            location=[
                float(building["latitude"]),
                float(building["longitude"])
            ],
            radius=6,
            popup=folium.Popup(
                popup_text,
                max_width=250
            ),
            tooltip=building_id,
            color="#E8A317" if building["building_id"] == selected_id else "#15803D",
            fill=True,
            fill_opacity=0.8
        ).add_to(building_map)

    folium.LayerControl().add_to(building_map)

    st_folium(
        building_map,
        width=None,
        height=500,
        returned_objects=[],
        key="building_map"
    )

    st.caption(
        "Building footprint boundaries and estimated locations. Gold marks the selected rooftop. Map data © OpenStreetMap contributors."
    )
