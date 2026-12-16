
import json
import math

import pandas as pd
from pyproj import Transformer
from shapely.geometry import shape
from shapely.ops import transform
from shapely.validation import explain_validity


def load_building_geojson(file_path):
    """
    Load building footprints from a GeoJSON file.

    GeoJSON coordinates must be in WGS84 (longitude, latitude).
    Areas are calculated using UTM Zone 43N for Bengaluru.
    """

    transformer = Transformer.from_crs(
        "EPSG:4326",
        "EPSG:32643",
        always_xy=True
    )

    with open(file_path, "r", encoding="utf-8") as file:
        geojson = json.load(file)

    if geojson.get("type") != "FeatureCollection":
        raise ValueError("Expected a GeoJSON FeatureCollection.")

    records = []
    seen_ids = set()

    for index, feature in enumerate(geojson.get("features", [])):
        properties = feature.get("properties") or {}
        geometry_data = feature.get("geometry")

        if not geometry_data:
            raise ValueError(f"Building {index} has no geometry.")

        building_id = properties.get(
            "building_id",
            f"building_{index + 1}"
        )

        if building_id in seen_ids:
            raise ValueError(f"Duplicate building ID: {building_id}")

        seen_ids.add(building_id)

        geometry = shape(geometry_data)

        if geometry.is_empty or not geometry.is_valid:
            raise ValueError(
                f"Invalid geometry for {building_id}: "
                f"{explain_validity(geometry)}"
            )

        if geometry.geom_type not in ("Polygon", "MultiPolygon"):
            raise ValueError(
                f"Building {building_id} must have polygon geometry."
            )

        projected_geometry = transform(
            transformer.transform,
            geometry
        )

        area = projected_geometry.area

        if not math.isfinite(area) or area <= 0:
            raise ValueError(
                f"Invalid footprint area for {building_id}."
            )

        centroid = geometry.centroid

        records.append({
            "building_id": building_id,
            "latitude": centroid.y,
            "longitude": centroid.x,
            "footprint_area_m2": area
        })

    if not records:
        raise ValueError("GeoJSON contains no building footprints.")

    return pd.DataFrame(records)

