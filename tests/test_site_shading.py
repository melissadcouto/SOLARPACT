import json
import pytest
from engines.site_shading import estimate_height, load_site_shading
from ui.results_view import format_value

@pytest.mark.parametrize("props,expected", [
    ({"height": "12 m"}, 12),
    ({"building:levels": "4"}, 12),
    ({"height": "invalid"}, 9),
    ({"height": "nan"}, 9),
    ({"height": "-5"}, 9),
    ({}, 9),
])
def test_height(props, expected):
    assert estimate_height(props)[0] == expected

@pytest.mark.parametrize("value,expected", [
    (900000, "₹9,00,000.00"),
    (12345678.5, "₹1,23,45,678.50"),
    (-1000, "-₹1,000.00"),
    (0, "₹0.00"),
    (None, "N/A"),
])
def test_currency(value, expected):
    assert format_value(value, " INR") == expected

def test_site_geometry(tmp_path):
    def feature(identifier, longitude, height):
        x, y, d = longitude, 12.9345, 0.0001
        return {"type": "Feature", "properties": {"building_id": identifier, "height": height},
                "geometry": {"type": "Polygon", "coordinates": [[[x,y],[x+d,y],[x+d,y+d],[x,y+d],[x,y]]]}}
    path = tmp_path / "test.geojson"
    path.write_text(json.dumps({"type": "FeatureCollection", "features": [
        feature("target", 77.6066, 9), feature("tall", 77.6068, 15),
        feature("short", 77.6064, 6)]}))
    geometry, source = load_site_shading(path, "target")
    assert geometry["target_polygon"].area > 0
    assert geometry["target_height_m"] == 9
    assert source == "OSM height tag"
    assert len(geometry["neighbours"]) == 1
    assert geometry["neighbours"][0]["height_m"] == 15
    with pytest.raises(ValueError):
        load_site_shading(path, "missing")
