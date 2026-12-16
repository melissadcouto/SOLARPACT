"""Prepare Bengaluru building geometry for representative-day shading."""
import json
import math
from pyproj import Transformer
from shapely.geometry import shape
from shapely import transform

def estimate_height(properties):
    for key, multiplier, source in (("height", 1, "OSM height tag"),
                                    ("building:levels", 3, "Estimated 3 m per level")):
        try:
            value = float(str(properties.get(key, "")).strip().removesuffix(" m"))
            if math.isfinite(value) and value > 0:
                return value * multiplier, source
        except ValueError:
            pass
    return 9.0, "Assumed 9 m (height unknown)"

def load_site_shading(path, selected_id):
    with open(path, encoding="utf-8") as handle:
        data = json.load(handle)
    project = Transformer.from_crs(4326, 32643, always_xy=True).transform
    records = []
    for i, feature in enumerate(data["features"]):
        props = feature.get("properties") or {}
        geom = shape(feature["geometry"])
        if geom.is_empty or not geom.is_valid or geom.geom_type not in ("Polygon", "MultiPolygon"):
            continue
        height, source = estimate_height(props)
        records.append((props.get("building_id", f"building_{i+1}"), geom,
                        transform(geom, project, interleaved=False), height, source))
    target = next((r for r in records if r[0] == selected_id), None)
    if target is None:
        raise ValueError("Selected rooftop not found")
    _, geographic, polygon, height, source = target
    if polygon.geom_type != "Polygon":
        raise ValueError("Structural shading currently requires a single-polygon rooftop")
    neighbours = []
    for identifier, _, geom, neighbour_height, _ in records:
        if identifier == selected_id or neighbour_height <= height:
            continue
        for part in (geom.geoms if geom.geom_type == "MultiPolygon" else [geom]):
            neighbours.append({"polygon": part, "height_m": neighbour_height})
    return {"target_polygon": polygon, "target_height_m": height,
            "neighbours": neighbours, "latitude": geographic.centroid.y,
            "longitude": geographic.centroid.x}, source
