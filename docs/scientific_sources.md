
# SOLARPACT — Scientific and Financial Documentation

Team: HELIO X
Module owner: Irene
Project: Shared Solar Feasibility and Energy Allocation
Location: Bengaluru, Karnataka, India

## 1. Scientific Overview

SOLARPACT estimates rooftop solar generation,
seasonal structural shading, financial feasibility
and potential environmental benefits for shared
residential solar installations.

The scientific backend consists of:

- engines/shading.py
- engines/solar.py
- engines/finance.py
- engines/impact.py

All estimates are intended for preliminary
feasibility assessment rather than certified
engineering design or guaranteed financial returns.

## 2. Solar Irradiance Dataset

Source: NASA POWER
Website: https://power.larc.nasa.gov/

Location:
- Latitude: 12.9716
- Longitude: 77.5946
- City: Bengaluru

Dataset period:
January 1 to December 31, 2025.

Parameter:
ALLSKY_SFC_SW_DWN

Unit:
kWh/m2/day

Data processing:
1. Download daily solar irradiance observations.
2. Remove metadata headers.
3. Validate dates and numerical values.
4. Group observations by calendar month.
5. Calculate monthly mean daily irradiance.
6. Preserve the number of days in each month.

Dataset files:
- data/solar_bengaluru_raw.csv
- data/solar_bengaluru.csv
- data/process_solar_data.py

Annual horizontal irradiation:
1884.5701 kWh/m2/year.

Limitations:
The dataset represents one historical year.
Future weather and solar generation may vary.
NASA POWER provides gridded estimates rather
than rooftop-level instrument measurements.

## 3. Seasonal Structural Shading

File: engines/shading.py

Libraries:
- pvlib
- NumPy
- pandas
- Shapely

Methodology:

1. Calculate solar elevation and azimuth using
   pvlib for the 15th day of every month.

2. Sample solar positions at 30-minute intervals
   between 06:00 and 19:00 local time.

3. Exclude positions below the horizon.

4. Calculate relative building height:

   H = max(0, neighbour_height - target_height)

5. Calculate horizontal shadow length:

   L = H / tan(solar_elevation)

6. Determine shadow direction opposite to
   the solar azimuth.

7. Construct projected shadow polygons.

8. Combine overlapping shadows using geometric
   union to prevent double counting.

9. Intersect the combined shadows with the
   target rooftop polygon.

10. Calculate the shaded rooftop fraction.

11. Weight shading fractions using the sine
    of solar elevation.

12. Estimate monthly energy loss using an
    assumed direct sunlight fraction.

Monthly shading loss:

Loss = weighted_shaded_fraction
       * direct_sunlight_fraction

Default direct sunlight fraction: 0.75

Geometry requirements:
- Valid Shapely polygons.
- Projected coordinates in metres.
- Consistent coordinate reference system.
- Target and neighbouring building heights.

Limitations:
- Assumes flat rooftops and vertical walls.
- Assumes a common ground elevation.
- Uses representative monthly days.
- Direct sunlight fraction is assumed.
- Does not model detailed electrical mismatch.
- Does not model vegetation or small obstacles.
- Building heights may be estimated.
- Not a certified three-dimensional survey.

Real building geometry must be supplied by
the geospatial module for site-specific results.

## 4. Solar Generation Engine

File: engines/solar.py

Function:
calculate_generation()

Monthly generation formula:

E = P * GHI * D * PR * (1 - S)

Where:

- E = monthly generation in kWh
- P = installed capacity in kWp
- GHI = mean daily horizontal irradiation
- D = number of days in the month
- PR = performance ratio
- S = monthly shading loss fraction

Default performance ratio: 0.75

The performance ratio represents general
system losses excluding separately modelled
structural shading.

Annual generation is calculated by summing
the twelve monthly generation estimates.

Annual specific yield is calculated independently
of installed capacity.

Shading losses must not be counted twice.

Example without structural shading:

- Installed capacity: 10 kWp
- Performance ratio: 0.75
- Annual generation: 14134.28 kWh
- Annual specific yield: 1413.43 kWh/kWp

Limitations:
- Uses horizontal irradiance as a simplified
  proxy for panel-plane irradiance.
- Does not explicitly model panel orientation.
- Does not explicitly model temperature losses.
- Does not model inverter clipping or degradation.
- Actual generation depends on site conditions.

## 5. Financial Engine

File: engines/finance.py

Function:
calculate_finance()

Gross installation cost:

Gross cost = capacity * cost per kWp

Net investment:

Net cost = gross cost - eligible subsidy

Utilized energy:

Utilized energy = min(
    generation * credit utilization,
    annual electricity demand
)

Surplus energy:

Surplus = generation - utilized energy

Compensated export:

Exported energy = surplus * export fraction

Consumption savings:

Savings = utilized energy * electricity tariff

Export revenue:

Export revenue = exported energy * export tariff

Annual maintenance:

Maintenance = gross cost * maintenance rate

Annual net savings:

Net savings = consumption savings
              + export revenue
              - maintenance

Simple payback:

Payback = net investment / annual net savings

Payback is unavailable when annual net savings
are zero or negative.

The default subsidy is zero unless an eligible
subsidy amount is explicitly provided.

## 6. Financial Scenario Comparison

Function:
compare_financial_scenarios()

Three scenarios are supported.

### Self-consumption

Solar electricity offsets eligible household
electricity consumption.

Uncompensated surplus earns no export revenue.

### Grid export

Eligible utilized energy offsets consumption.

A configurable fraction of surplus electricity
earns revenue at an assumed export tariff.

### Virtual Net Metering

Shared generation is represented through
simplified energy credit utilization.

The FairShare module handles household-level
allocation separately.

Important:
These are indicative annual financial scenarios.
They do not reproduce actual utility billing,
hourly consumption or monthly credit settlement.

Actual export and VNM eligibility require
confirmation from the electricity utility.

## 7. Environmental Impact

File: engines/impact.py

Function:
calculate_impact()

Avoided CO2 in kilograms:

CO2 = displaced grid electricity * emission factor

Avoided CO2 in tonnes:

CO2_tonnes = CO2_kg / 1000

Historical reference emission factor:

0.727 kg CO2/kWh

Reference:
Central Electricity Authority
Annual Report 2024-25
Section 2.11.1, page 23
Reference year: FY 2023-24

Website:
https://cea.nic.in/

Example:

Annual solar generation: 14134.28 kWh

Estimated avoided emissions:
Approximately 10.28 tonnes CO2/year.

Assumption:
All generated electricity displaces equivalent
grid electricity in this example.

Limitations:
- Uses a historical national grid factor.
- Not a Bengaluru-specific emission factor.
- Does not calculate lifecycle emissions.
- Curtailed electricity should not be counted.
- Actual displacement may vary over time.
- Latest CEA factor requires confirmation.

## 8. Model Assumptions

| Parameter | Example value | Status |
|---|---:|---|
| Performance ratio | 0.75 | Assumed |
| Direct sunlight fraction | 0.75 | Assumed |
| Installation cost | INR 55000/kWp | Illustrative |
| Retail electricity tariff | INR 7/kWh | Illustrative |
| Export tariff | INR 3/kWh | Illustrative |
| Annual maintenance rate | 1% | Assumed |
| Self-consumption fraction | 0.60 | Assumed |
| VNM credit utilization | 0.90 | Simulated |
| Grid emission factor | 0.727 kg/kWh | Historical reference |
| Default subsidy | INR 0 | Conservative default |

These values are configurable modelling inputs,
not guaranteed market prices or utility rates.

## 9. Regulatory References

Relevant authorities:

- Karnataka Electricity Regulatory Commission
- Bangalore Electricity Supply Company
- Ministry of New and Renewable Energy
- Central Electricity Authority

Official websites:

https://kerc.karnataka.gov.in/
https://bescom.karnataka.gov.in/
https://mnre.gov.in/
https://www.pmsuryaghar.gov.in/
https://cea.nic.in/

Preliminary research indicates that Karnataka
has provisions addressing virtual and group
net metering.

Exact applicability to a selected residential
community must be verified.

Pending verification:

- Applicable residential electricity tariff.
- Applicable solar export compensation.
- Current VNM eligibility and settlement rules.
- PM Surya Ghar subsidy eligibility.
- Installation cost benchmarks.

No regulatory approval or subsidy entitlement
is guaranteed by SOLARPACT.

## 10. Validation and Testing

Initial validation performed:

- Monthly irradiance dataset processing.
- Twelve-month solar generation calculation.
- Solar position calculations.
- Shadow direction and length calculations.
- Rooftop shadow intersection.
- Zero shading without neighbouring buildings.
- Generation reduction under simulated shading.
- Zero-capacity solar generation.
- Capacity-independent annual specific yield.
- Financial savings and payback calculations.
- Grid-export revenue calculations.
- Three financial scenario comparisons.
- Environmental impact calculations.
- Zero-generation environmental impact.
- Rejection of negative environmental inputs.

Automated integration test:

tests/test_solar_integration.py

Run using:

python -m pytest tests/test_solar_integration.py -v

Full team integration and comprehensive edge-case
testing remain necessary.

## 11. Integration Requirements

The application should:

1. Obtain rooftop geometry and building heights.
2. Estimate monthly structural shading.
3. Calculate usable installed capacity.
4. Calculate monthly and annual generation.
5. Evaluate financial scenarios.
6. Allocate energy among participating households.
7. Calculate potential avoided grid emissions.
8. Display assumptions and limitations.

The shading engine requires pvlib to be included
in the shared project dependencies.

The scientific modules were initially tested
using Python 3.13.15.

Compatibility with the team's target Python 3.12
environment requires confirmation.

## 12. Scientific Disclaimer

SOLARPACT is a preliminary decision-support
prototype.

It does not replace:

- Professional rooftop structural assessment.
- Detailed solar engineering simulations.
- Electricity utility approval.
- Official tariff and subsidy verification.
- Certified environmental impact assessment.

All financial and environmental results depend
on the supplied data and modelling assumptions.
