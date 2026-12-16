
import pytest

from engines.roof import assess_roof


def test_normal_rooftop():
    result = assess_roof(1000, 0.65, 8)

    assert result["total_area_m2"] == 1000
    assert result["usable_area_m2"] == pytest.approx(650)
    assert result["max_capacity_kw"] == pytest.approx(81.25)


def test_zero_rooftop():
    result = assess_roof(0, 0.65, 8)

    assert result["usable_area_m2"] == 0
    assert result["max_capacity_kw"] == 0


def test_zero_usable_fraction():
    result = assess_roof(1000, 0, 8)

    assert result["usable_area_m2"] == 0
    assert result["max_capacity_kw"] == 0


def test_negative_area():
    with pytest.raises(ValueError):
        assess_roof(-100, 0.65, 8)


def test_invalid_usable_fraction():
    with pytest.raises(ValueError):
        assess_roof(1000, 1.5, 8)


def test_invalid_area_per_kw():
    with pytest.raises(ValueError):
        assess_roof(1000, 0.65, 0)


def test_full_usable_area():
    result = assess_roof(1000, 1, 8)

    assert result["usable_area_m2"] == 1000
    assert result["max_capacity_kw"] == 125
