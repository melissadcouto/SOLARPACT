
import pandas as pd
import pytest

from pathlib import Path
from shapely.geometry import box
from engines.shading import calculate_monthly_shading
from engines.solar import calculate_generation


def test_shading_generation_integration():

    root = Path(__file__).resolve().parents[1]

    ghi = pd.read_csv(
        root / "data" / "solar_bengaluru.csv"
    )

    # Simulated target rooftop
    target = box(0, 0, 20, 10)

    # Simulated neighbouring building
    neighbours = [
        {
            "polygon": box(-15, 0, -5, 10),
            "height_m": 25
        }
    ]

    # Calculate seasonal shading
    shading = calculate_monthly_shading(
        target_polygon=target,
        target_height_m=15,
        neighbours=neighbours
    )

    # Generation without shading
    baseline = calculate_generation(
        capacity_kw=10,
        monthly_ghi=ghi
    )

    # Generation with shading
    shaded = calculate_generation(
        capacity_kw=10,
        monthly_ghi=ghi,
        monthly_shading=shading
    )

    before = baseline["annual_generation_kwh"]
    after = shaded["annual_generation_kwh"]
    loss = before - after

    print("\nMONTHLY SHADING RESULTS")
    print(shading.to_string(index=False))

    print("\nSOLARPACT - INTEGRATION RESULTS")
    print(f"Without shading: {before:.2f} kWh")
    print(f"With shading: {after:.2f} kWh")
    print(f"Annual energy lost: {loss:.2f} kWh")
    print(f"Annual loss: {loss / before * 100:.2f}%")

    assert len(shading) == 12

    assert shading[
        "shading_loss_fraction"
    ].between(0, 1).all()

    assert 0 <= after < before

    assert shaded["annual_shading_loss_kwh"] == (
        pytest.approx(loss)
    )

    # Verify zero installed capacity
    zero = calculate_generation(0, ghi)

    assert zero["annual_generation_kwh"] == 0

    assert zero["annual_yield_kwh_per_kw"] == (
        pytest.approx(
            baseline["annual_yield_kwh_per_kw"]
        )
    )

    print("\nSUCCESS: Integration tests passed.")
