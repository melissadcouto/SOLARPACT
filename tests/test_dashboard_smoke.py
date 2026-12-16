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
