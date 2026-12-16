
import math


def calculate_impact(
    annual_generation_kwh,
    emission_factor
):
    """
    Estimate annual avoided grid CO2 emissions.

    Parameters
    ----------
    annual_generation_kwh : float
        Annual solar electricity generation in kWh.

    emission_factor : float
        Grid emission factor in kg CO2 per kWh.

    Assumptions
    -----------
    Solar generation displaces an equivalent
    amount of grid electricity.

    This estimates avoided operational emissions,
    not full lifecycle carbon savings.
    """

    inputs = {
        "annual_generation_kwh":
            annual_generation_kwh,
        "emission_factor":
            emission_factor
    }

    # Validate inputs
    for name, value in inputs.items():

        if not math.isfinite(value):
            raise ValueError(
                f"{name} must be finite."
            )

        if value < 0:
            raise ValueError(
                f"{name} cannot be negative."
            )

    # Calculate avoided emissions
    avoided_co2_kg = (
        annual_generation_kwh * emission_factor
    )

    avoided_co2_tonnes = avoided_co2_kg / 1000

    return {
        "annual_co2_avoided_kg":
            avoided_co2_kg,

        "annual_co2_avoided_tonnes":
            avoided_co2_tonnes
    }
