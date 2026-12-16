
from pathlib import Path

import pandas as pd
import numpy as np

# Locate the NASA dataset
DATA_DIR = Path(__file__).resolve().parent
RAW_FILE = DATA_DIR / "solar_bengaluru_raw.csv"
OUTPUT_FILE = DATA_DIR / "solar_bengaluru.csv"

# Find where the NASA metadata ends
with RAW_FILE.open(encoding="utf-8-sig") as file:
    for index, line in enumerate(file):
        if line.strip() == "-END HEADER-":
            header_rows = index + 1
            break
    else:
        raise ValueError("NASA header not found.")

# Read the actual daily data
df = pd.read_csv(RAW_FILE, skiprows=header_rows)

# Select the required columns
df = df[["YEAR", "MO", "DY", "ALLSKY_SFC_SW_DWN"]].copy()

# Rename columns
df.columns = ["year", "month", "day", "ghi"]

# Check for invalid irradiance readings
df["ghi"] = pd.to_numeric(df["ghi"], errors="coerce")

if (~np.isfinite(df["ghi"]) | (df["ghi"] < 0)).any():
    raise ValueError("Invalid or missing irradiance values found.")

# Construct dates and verify complete daily coverage
dates = pd.to_datetime(df[["year", "month", "day"]])
expected = pd.date_range("2025-01-01", "2025-12-31")

if not pd.DatetimeIndex(dates).sort_values().equals(expected):
    raise ValueError("Missing, duplicate or unexpected dates.")

# Calculate monthly average irradiance
monthly = df.groupby("month", as_index=False).agg(
    ghi_kwh_m2_day=("ghi", "mean"),
    days=("ghi", "count")
)

# Round irradiance values
monthly["ghi_kwh_m2_day"] = monthly["ghi_kwh_m2_day"].round(4)

# Save the processed dataset
monthly.to_csv(OUTPUT_FILE, index=False)

# Display results
print("\nDaily records:", len(df))
print("Monthly records:", len(monthly))
print("\nMonthly solar irradiance:")
print(monthly.to_string(index=False))

print("\nAnnual irradiation:")
print(round(df["ghi"].sum(), 2), "kWh/m2/year")

print("\nSUCCESS: Processed dataset saved.")
print(OUTPUT_FILE)
