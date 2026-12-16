
import json
import pytest

from engines.geometry import load_building_geojson


@pytest.fixture
def sample_geojson(tmp_path):

    data = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "building_id": "B001"
                },
                "geometry": {
                    "type": "Polygon",
                    "coordinates": [[
                        [77.5940, 12.9710],
                        [77.5942, 12.9710],
                        [77.5942, 12.9712],
                        [77.5940, 12.9712],
                        [77.5940, 12.9710]
                    ]]
                }
            }
        ]
    }

    path = tmp_path / "buildings.geojson"

    path.write_text(
        json.dumps(data),
        encoding="utf-8"
    )

    return path


def test_building_loading(sample_geojson):

    buildings = load_building_geojson(
        str(sample_geojson)
    )

    assert len(buildings) == 1


def test_required_columns(sample_geojson):

    buildings = load_building_geojson(
        str(sample_geojson)
    )

    required = {
        "building_id",
        "latitude",
        "longitude",
        "footprint_area_m2"
    }

    assert required.issubset(buildings.columns)


def test_positive_building_area(sample_geojson):

    buildings = load_building_geojson(
        str(sample_geojson)
    )

    assert buildings["footprint_area_m2"].iloc[0] > 0


def test_building_coordinates(sample_geojson):

    buildings = load_building_geojson(
        str(sample_geojson)
    )

    assert buildings["latitude"].iloc[0] == pytest.approx(
        12.9711,
        abs=0.0002
    )

    assert buildings["longitude"].iloc[0] == pytest.approx(
        77.5941,
        abs=0.0002
    )
