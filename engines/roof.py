
import math


def assess_roof(total_area_m2, usable_fraction=0.65, area_per_kw=8.0):
    """
    Estimate usable rooftop area and maximum solar capacity.

    This is an estimate and not a certified structural assessment.
    """

    values = {
        "total_area_m2": total_area_m2,
        "usable_fraction": usable_fraction,
        "area_per_kw": area_per_kw
    }

    # Validate inputs
    for name, value in values.items():
        if (
            isinstance(value, bool)
            or not isinstance(value, (int, float))
            or not math.isfinite(value)
        ):
            raise ValueError(f"{name} must be a finite number.")

    # Total roof area cannot be negative
    if total_area_m2 < 0:
        raise ValueError("Total roof area cannot be negative.")

    # Usable fraction must be between 0 and 1, including 0
    if not 0 <= usable_fraction <= 1:
        raise ValueError("Usable fraction must be between 0 and 1.")

    # Area required per kW must be positive
    if area_per_kw <= 0:
        raise ValueError("Area per kW must be positive.")

    # Calculate usable area and installation capacity
    usable_area_m2 = total_area_m2 * usable_fraction
    max_capacity_kw = usable_area_m2 / area_per_kw

    return {
        "total_area_m2": total_area_m2,
        "usable_area_m2": usable_area_m2,
        "max_capacity_kw": max_capacity_kw
    }
