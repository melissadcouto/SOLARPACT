
import numpy as np
import pandas as pd
from shapely.geometry import Polygon, box
from shapely.affinity import translate
from shapely.ops import unary_union
import pvlib


def calculate_sun_positions(
    latitude=12.9716,
    longitude=77.5946,
    year=2025
):
    """
    Calculate representative solar positions
    for every month of the year.

    Returns a DataFrame containing:
    month, time, elevation and azimuth.
    """

    if not np.isfinite([latitude, longitude]).all():
        raise ValueError("Coordinates must be finite.")

    if not -90 <= latitude <= 90:
        raise ValueError("Invalid latitude.")

    if not -180 <= longitude <= 180:
        raise ValueError("Invalid longitude.")

    results = []

    for month in range(1, 13):

        # Sample the middle day of each month
        date = f"{year}-{month:02d}-15"

        # Calculate sun positions every 30 minutes
        times = pd.date_range(
            start=f"{date} 06:00",
            end=f"{date} 19:00",
            freq="30min",
            tz="Asia/Kolkata"
        )

        positions = pvlib.solarposition.get_solarposition(
            time=times,
            latitude=latitude,
            longitude=longitude
        )

        for timestamp, row in positions.iterrows():

            elevation = row["apparent_elevation"]
            azimuth = row["azimuth"]

            # Ignore times when the sun is below the horizon
            if elevation <= 0:
                continue

            results.append({
                "month": month,
                "time": timestamp,
                "elevation": float(elevation),
                "azimuth": float(azimuth)
            })

    return pd.DataFrame(results)


def calculate_shadow(
    target_height_m,
    neighbour_height_m,
    elevation,
    azimuth
):
    """
    Calculate a neighbouring building's shadow
    at the target rooftop's elevation.

    Azimuth is measured clockwise from north.
    All distances are in metres.
    """

    values = [
        target_height_m,
        neighbour_height_m,
        elevation,
        azimuth
    ]

    if not np.isfinite(values).all():
        raise ValueError("Inputs must be finite.")

    if target_height_m < 0 or neighbour_height_m < 0:
        raise ValueError("Building heights cannot be negative.")

    if not 0 < elevation <= 90:
        raise ValueError("Solar elevation must be above 0 and at most 90.")

    if not 0 <= azimuth < 360:
        raise ValueError("Azimuth must be between 0 and 360 degrees.")

    # Height extending above the target rooftop
    relative_height = max(
        0,
        neighbour_height_m - target_height_m
    )

    # Calculate shadow length
    elevation_rad = np.radians(elevation)

    shadow_length = (
        relative_height / np.tan(elevation_rad)
    )

    # Shadows point away from the sun
    shadow_direction = (azimuth + 180) % 360

    direction_rad = np.radians(shadow_direction)

    # East-west and north-south displacement
    dx = shadow_length * np.sin(direction_rad)
    dy = shadow_length * np.cos(direction_rad)

    return {
        "relative_height_m": float(relative_height),
        "shadow_length_m": float(shadow_length),
        "shadow_direction_deg": float(shadow_direction),
        "dx": float(dx),
        "dy": float(dy)
    }


def create_shadow_polygon(
    building_polygon,
    target_height_m,
    neighbour_height_m,
    elevation,
    azimuth
):
    """
    Create the shadow cast by a neighbouring
    building at the target rooftop level.

    Polygon coordinates must be in metres.
    """

    if (
        building_polygon.is_empty
        or not building_polygon.is_valid
        or building_polygon.geom_type != "Polygon"
        or building_polygon.area <= 0
    ):
        raise ValueError("Invalid building polygon.")

    shadow = calculate_shadow(
        target_height_m,
        neighbour_height_m,
        elevation,
        azimuth
    )

    if shadow["relative_height_m"] == 0:
        return Polygon()

    dx = shadow["dx"]
    dy = shadow["dy"]

    # Move the building footprint in the
    # direction of the shadow
    shifted_polygon = translate(
        building_polygon,
        xoff=dx,
        yoff=dy
    )

    # Connect original and shifted edges
    shadow_parts = [
        building_polygon,
        shifted_polygon
    ]

    coordinates = list(
        building_polygon.exterior.coords
    )

    for start, end in zip(
        coordinates[:-1],
        coordinates[1:]
    ):
        x1, y1 = start
        x2, y2 = end

        swept_edge = Polygon([
            (x1, y1),
            (x2, y2),
            (x2 + dx, y2 + dy),
            (x1 + dx, y1 + dy)
        ])

        if swept_edge.is_valid and swept_edge.area > 0:
            shadow_parts.append(swept_edge)

    return unary_union(shadow_parts)



def calculate_rooftop_shading(
    target_polygon,
    target_height_m,
    neighbours,
    elevation,
    azimuth
):
    """
    Calculate the fraction of a rooftop
    covered by neighbouring building shadows.

    neighbours is a list of dictionaries
    containing polygon and height_m.
    """

    if (
        target_polygon.is_empty
        or not target_polygon.is_valid
        or target_polygon.geom_type != "Polygon"
        or target_polygon.area <= 0
    ):
        raise ValueError("Invalid rooftop polygon.")

    # Validate height and solar angles
    calculate_shadow(
        target_height_m,
        target_height_m,
        elevation,
        azimuth
    )

    shadows = []

    for neighbour in neighbours:

        shadow = create_shadow_polygon(
            building_polygon=neighbour["polygon"],
            target_height_m=target_height_m,
            neighbour_height_m=neighbour["height_m"],
            elevation=elevation,
            azimuth=azimuth
        )

        if not shadow.is_empty:
            shadows.append(shadow)

    total_roof_area = target_polygon.area

    if shadows:

        # Combine shadows to avoid double counting
        combined_shadow = unary_union(shadows)

        # Find the area where shadows touch the roof
        shaded_region = target_polygon.intersection(
            combined_shadow
        )

        shaded_area = shaded_region.area

    else:
        shaded_area = 0.0

    shaded_fraction = float(
        np.clip(shaded_area / total_roof_area, 0, 1)
    )

    return {
        "total_roof_area_m2": float(total_roof_area),
        "shaded_area_m2": float(shaded_area),
        "unshaded_area_m2": float(
            total_roof_area - shaded_area
        ),
        "shaded_fraction": shaded_fraction,
        "shaded_percentage": shaded_fraction * 100
    }



def calculate_monthly_shading(
    target_polygon,
    target_height_m,
    neighbours,
    latitude=12.9716,
    longitude=77.5946,
    year=2025,
    direct_fraction=0.75
):
    """
    Estimate monthly structural shading losses.

    direct_fraction represents the assumed fraction
    of solar energy affected by direct shadows.

    Returns a DataFrame with 12 monthly records.
    """

    if not np.isfinite(direct_fraction):
        raise ValueError("Direct fraction must be finite.")

    if not 0 <= direct_fraction <= 1:
        raise ValueError("Direct fraction must be between 0 and 1.")

    sun_positions = calculate_sun_positions(
        latitude=latitude,
        longitude=longitude,
        year=year
    )

    records = []

    for month in range(1, 13):

        monthly_positions = sun_positions[
            sun_positions["month"] == month
        ]

        weighted_shading = 0.0
        total_weight = 0.0
        shading_samples = []

        for _, position in monthly_positions.iterrows():

            elevation = position["elevation"]
            azimuth = position["azimuth"]

            shading = calculate_rooftop_shading(
                target_polygon=target_polygon,
                target_height_m=target_height_m,
                neighbours=neighbours,
                elevation=elevation,
                azimuth=azimuth
            )

            shaded_fraction = shading["shaded_fraction"]

            # Approximate horizontal sunlight weighting
            weight = np.sin(np.radians(elevation))

            weighted_shading += shaded_fraction * weight
            total_weight += weight

            shading_samples.append(shaded_fraction)

        if total_weight <= 0:
            raise ValueError(
                f"No valid daylight samples for month {month}."
            )

        average_shading = weighted_shading / total_weight

        # Approximate direct solar energy loss
        shading_loss = average_shading * direct_fraction

        records.append({
            "month": month,
            "weighted_shaded_fraction": round(
                average_shading, 6
            ),
            "peak_shaded_percentage": round(
                max(shading_samples) * 100, 2
            ),
            "shading_loss_fraction": round(
                shading_loss, 6
            ),
            "shading_loss_pct": round(
                shading_loss * 100, 2
            ),
            "solar_access_pct": round(
                (1 - shading_loss) * 100, 2
            )
        })

    return pd.DataFrame(records)




# Run a demonstration when executed directly
if __name__ == "__main__":

    sun_positions = calculate_sun_positions()

    print("\nSOLARPACT - Solar Position Engine")
    print("\nFirst 10 solar position records:")
    print(sun_positions.head(10).to_string(index=False))

    print("\nMonthly maximum sampled solar elevation:")

    print(
        sun_positions.groupby("month")["elevation"]
        .max()
        .round(2)
        .to_string()
    )

    print("\nTotal daylight samples:", len(sun_positions))
    print("\nSUCCESS: Solar position engine working.")
