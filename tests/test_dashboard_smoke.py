from pathlib import Path
from streamlit.testing.v1 import AppTest

def test_default_dashboard():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=60)
    app.run()
    assert not app.exception
    assert not app.error
    labels = [metric.label for metric in app.metric]
    assert "Selected capacity" in labels
    assert "Annual clean energy" in labels
    assert "Annual net savings" in labels


def test_cached_building_map():
    from engines.geometry import load_building_geojson
    from engines.site_shading import load_site_shading
    root = Path(__file__).resolve().parents[1]
    cache = root / "data" / "christ_buildings.geojson"
    buildings = load_building_geojson(cache)
    assert len(buildings) == 922
    selected = buildings.iloc[0]
    assert selected["footprint_area_m2"] > 0
    geometry, source = load_site_shading(cache, selected["building_id"])
    assert geometry["target_polygon"].area > 0
    assert source
    app = AppTest.from_file(str(root / "app.py"), default_timeout=90)
    app.run()
    mode = next(widget for widget in app.radio if widget.label == "Rooftop source")
    mode.set_value("Building map")
    app.run()
    assert not app.exception
    assert not app.error
    assert any(metric.label == "Mapped footprint" for metric in app.metric)


def test_analytics_navigation():
    app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=90)
    app.run()
    sections = {
        "Solar Analytics": "Annual Generation",
        "Financial Intelligence": "Net Investment",
        "Smart FairShare": "Households served",
        "Shared Solar": "Investment per Household",
        "Solar Optimizer": "System capacity",
        "Climate Impact": "Annual CO₂ Avoided",
    }
    for section, expected in sections.items():
        app.radio(key="analytics_section").set_value(section).run()
        assert not app.exception, section
        assert not app.error, section
        assert expected in [metric.label for metric in app.metric], section
