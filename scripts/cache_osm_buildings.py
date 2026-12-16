"""Fetch real OSM footprints near CHRIST Bengaluru; never synthesize data."""
import json
import time
import urllib.request
import urllib.parse
from pathlib import Path
from shapely.geometry import Polygon, mapping

DEST = Path(__file__).resolve().parents[1] / "data" / "christ_buildings.geojson"
QUERY = '[out:json][timeout:45];way["building"](around:500,12.9345,77.6066);out geom;'
ENDPOINTS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
)

def convert(payload):
    features = []
    for item in payload.get("elements", []):
        if item.get("type") != "way" or "building" not in item.get("tags", {}):
            continue
        coords = [(p["lon"], p["lat"]) for p in item.get("geometry", [])]
        if len(coords) < 4 or coords[0] != coords[-1]:
            continue
        polygon = Polygon(coords)
        if not polygon.is_valid or polygon.is_empty or polygon.area <= 0:
            continue
        tags = item["tags"]
        features.append({"type": "Feature", "geometry": mapping(polygon),
                         "properties": {**tags, "building_id": f"OSM-{item['id']}",
                                        "source": "OpenStreetMap"}})
    if not features:
        raise ValueError("No valid building polygons returned")
    return {"type": "FeatureCollection", "features": features,
            "attribution": "© OpenStreetMap contributors",
            "osm_timestamp": payload.get("osm3s", {}).get("timestamp_osm_base")}

def main():
    for endpoint in ENDPOINTS:
        try:
            request = urllib.request.Request(
                endpoint, data=urllib.parse.urlencode({"data": QUERY}).encode(),
                headers={"User-Agent": "SOLARPACT/1.0 community solar research",
                         "Accept": "application/json"})
            with urllib.request.urlopen(request, timeout=65) as response:
                data = convert(json.load(response))
            DEST.parent.mkdir(parents=True, exist_ok=True)
            temporary = DEST.with_suffix(".tmp")
            temporary.write_text(json.dumps(data), encoding="utf-8")
            temporary.replace(DEST)
            print(f"Cached {len(data['features'])} real OSM footprints at {DEST}")
            return
        except (OSError, ValueError, KeyError) as exc:
            print(f"{endpoint}: {exc}")
            time.sleep(3)
    raise SystemExit("All providers failed; existing cache left untouched.")

if __name__ == "__main__":
    main()
