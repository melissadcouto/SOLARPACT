# SOLARPACT — Scientific and Financial Documentation

Team: HELIO X
Module owner: Irene
Project: Shared Solar Feasibility and Energy Allocation
Location: Bengaluru, Karnataka, India

## 1\. Scientific Overview

SOLARPACT estimates rooftop solar generation,
seasonal structural shading, financial feasibility
and potential environmental benefits for shared
residential solar installations.

The scientific backend consists of:

* engines/shading.py
* engines/solar.py
* engines/finance.py
* engines/impact.py

All estimates are intended for preliminary
feasibility assessment rather than certified
engineering design or guaranteed financial returns.

## 2\. Solar Irradiance Dataset

Source: NASA POWER
Website: https://power.larc.nasa.gov/

Location:

* Latitude: 12.9716
* Longitude: 77.5946
* City: Bengaluru

Dataset period:
January 1 to December 31, 2025.

Parameter:
ALLSKY\_SFC\_SW\_DWN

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

* data/solar\_bengaluru\_raw.csv
* data/solar\_bengaluru.csv
* data/process\_solar\_data.py

Annual horizontal irradiation:
1884.5701 kWh/m2/year.

Limitations:
The dataset represents one historical year.
Future weather and solar generation may vary.
NASA POWER provides gridded estimates rather
than rooftop-level instrument measurements.

## 3\. Seasonal Structural Shading

File: engines/shading.py

Libraries:

* pvlib
* NumPy
* pandas
* Shapely

Methodology:

1. Calculate solar elevation and azimuth using
pvlib for the 15th day of every month.
2. Sample solar positions at 30-minute intervals
between 06:00 and 19:00 local time.
3. Exclude positions below the horizon.
4. Calculate relative building height:

   H = max(0, neighbour\_height - target\_height)

5. Calculate horizontal shadow length:

   L = H / tan(solar\_elevation)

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

Loss = weighted\_shaded\_fraction
\* direct\_sunlight\_fraction

Default direct sunlight fraction: 0.75

Geometry requirements:

* Valid Shapely polygons.
* Projected coordinates in metres.
* Consistent coordinate reference system.
* Target and neighbouring building heights.

Limitations:

* Assumes flat rooftops and vertical walls.
* Assumes a common ground elevation.
* Uses representative monthly days.
* Direct sunlight fraction is assumed.
* Does not model detailed electrical mismatch.
* Does not model vegetation or small obstacles.
* Building heights may be estimated.
* Not a certified three-dimensional survey.

Real building geometry must be supplied by
the geospatial module for site-specific results.

## 4\. Solar Generation Engine

File: engines/solar.py

Function:
calculate\_generation()

Monthly generation formula:

E = P \* GHI \* D \* PR \* (1 - S)

Where:

* E = monthly generation in kWh
* P = installed capacity in kWp
* GHI = mean daily horizontal irradiation
* D = number of days in the month
* PR = performance ratio
* S = monthly shading loss fraction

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

* Installed capacity: 10 kWp
* Performance ratio: 0.75
* Annual generation: 14134.28 kWh
* Annual specific yield: 1413.43 kWh/kWp

Limitations:

* Uses horizontal irradiance as a simplified
proxy for panel-plane irradiance.
* Does not explicitly model panel orientation.
* Does not explicitly model temperature losses.
* Does not model inverter clipping or degradation.
* Actual generation depends on site conditions.

## 5\. Financial Engine

File: engines/finance.py

Function:
calculate\_finance()

Gross installation cost:

Gross cost = capacity \* cost per kWp

Net investment:

Net cost = gross cost - eligible subsidy

Utilized energy:

Utilized energy = min(
generation \* credit utilization,
annual electricity demand
)

Surplus energy:

Surplus = generation - utilized energy

Compensated export:

Exported energy = surplus \* export fraction

Consumption savings:

Savings = utilized energy \* electricity tariff

Export revenue:

Export revenue = exported energy \* export tariff

Annual maintenance:

Maintenance = gross cost \* maintenance rate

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

## 6\. Financial Scenario Comparison

Function:
compare\_financial\_scenarios()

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

## 7\. Environmental Impact

File: engines/impact.py

Function:
calculate\_impact()

Avoided CO2 in kilograms:

CO2 = displaced grid electricity \* emission factor

Avoided CO2 in tonnes:

CO2\_tonnes = CO2\_kg / 1000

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

* Uses a historical national grid factor.
* Not a Bengaluru-specific emission factor.
* Does not calculate lifecycle emissions.
* Curtailed electricity should not be counted.
* Actual displacement may vary over time.
* Latest CEA factor requires confirmation.

## 8\. Model Assumptions

|Parameter|Example value|Status|
|-|-:|-|
|Performance ratio|0.75|Assumed|
|Direct sunlight fraction|0.75|Assumed|
|Installation cost|INR 55000/kWp|Illustrative|
|Retail electricity tariff|INR 7/kWh|Illustrative|
|Export tariff|INR 3/kWh|Illustrative|
|Annual maintenance rate|1%|Assumed|
|Self-consumption fraction|0.60|Assumed|
|VNM credit utilization|0.90|Simulated|
|Grid emission factor|0.727 kg/kWh|Historical reference|
|Default subsidy|INR 0|Conservative default|

These values are configurable modelling inputs,
not guaranteed market prices or utility rates.

## 9\. Regulatory References

Relevant authorities:

* Karnataka Electricity Regulatory Commission
* Bangalore Electricity Supply Company
* Ministry of New and Renewable Energy
* Central Electricity Authority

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

* Applicable residential electricity tariff.
* Applicable solar export compensation.
* Current VNM eligibility and settlement rules.
* PM Surya Ghar subsidy eligibility.
* Installation cost benchmarks.

No regulatory approval or subsidy entitlement
is guaranteed by SOLARPACT.

## 10\. Validation and Testing

Initial validation performed:

* Monthly irradiance dataset processing.
* Twelve-month solar generation calculation.
* Solar position calculations.
* Shadow direction and length calculations.
* Rooftop shadow intersection.
* Zero shading without neighbouring buildings.
* Generation reduction under simulated shading.
* Zero-capacity solar generation.
* Capacity-independent annual specific yield.
* Financial savings and payback calculations.
* Grid-export revenue calculations.
* Three financial scenario comparisons.
* Environmental impact calculations.
* Zero-generation environmental impact.
* Rejection of negative environmental inputs.

Automated integration test:

tests/test\_solar\_integration.py

Run using:

python -m pytest tests/test\_solar\_integration.py -v

Full team integration and comprehensive edge-case
testing remain necessary.

## 11\. Integration Requirements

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

## 12\. Scientific Disclaimer

SOLARPACT is a preliminary decision-support
prototype.

It does not replace:

* Professional rooftop structural assessment.
* Detailed solar engineering simulations.
* Electricity utility approval.
* Official tariff and subsidy verification.
* Certified environmental impact assessment.

All financial and environmental results depend
on the supplied data and modelling assumptions.

## 13\. PM Surya Ghar Subsidy Reference

Authority:
Ministry of New and Renewable Energy (MNRE)

Scheme:
PM Surya Ghar: Muft Bijli Yojana

Published individual residential CFA:

* First 2 kWp: INR 30000/kWp
* Additional capacity from 2 to 3 kWp:
INR 18000/kWp
* Capacity beyond 3 kWp:
No additional subsidy
* Maximum individual CFA: INR 78000

Group housing and RWA common facilities:

* CFA: INR 18000/kWp
* Maximum supported capacity: 500 kWp
* Subject to 3 kWp per household
* Existing individual rooftop installations
count towards the applicable capacity limit.

Official sources:

https://mnre.gov.in/static/uploads/2025/07/5307df6a2e5fa7bdf8a5efa80a5ab29c.pdf

https://mnre.gov.in/static/uploads/2025/07/fa89c9df8a171d9bfb30e3c7124fd12e.pdf

National portal:
https://www.pmsuryaghar.gov.in/

SOLARPACT implementation policy:

* Default subsidy remains zero.
* Subsidies are configurable financial inputs.
* Individual and community subsidies are separate.
* Group housing subsidy must not automatically
be applied to household VNM arrangements.
* Eligibility requires official confirmation.
* Subsidy approval is not guaranteed.

Verification status:
Published central subsidy structure sourced.
Project-specific eligibility and subsequent
regulatory amendments require confirmation.

## 14\. Electricity Tariff and Export References

Research date: 2026-12-17

### Residential Electricity Tariff

Authority: KERC
Reference: Combined Tariff Order 2025
Applicable financial year: 2026-27
Consumer category: LT-1 Domestic

Reference base energy tariff:
INR 5.80/kWh

Reference fixed charge:
INR 150/kW/month

Status:
Corroborated through secondary tariff references.
Direct primary tariff schedule confirmation pending.

Source:
https://www.energymap.in/tariffs

Additional charges, taxes, fuel adjustments
and government electricity benefits may apply.

### Solar Export Tariff

Authority: KERC
Order date: 25 August 2026
Reference: KERC/S/F-32/V-29/2407

Control period:
25 August 2026 to 30 June 2029,
unless superseded earlier.

Published tariff categories:

* Domestic 1-10 kW without subsidy:
INR 3.89/kWh
* Subsidized domestic 1-2 kW:
INR 1.96/kWh
* Subsidized domestic above 2-3 kW:
INR 2.14/kWh
* Subsidized domestic above 3 kW:
INR 2.58/kWh
* Other eligible DSPV, DCR category:
INR 3.11/kWh
* Other eligible DSPV, non-DCR category:
INR 2.34/kWh

Source transcription:
https://studylib.net/doc/29192758/kerc-tarrif-order-for-solar

Official BESCOM portal:
https://srtpv.bescom.org/SRTPV/

### Virtual Net Metering Compensation

BESCOM Common SOP:
12 May 2026

Eligible net exported energy is compensated
at 75 percent of the applicable generic tariff.

Calculated reference rates:

DCR category:
3.11 \* 0.75 = INR 2.3325/kWh

Non-DCR category:
2.34 \* 0.75 = INR 1.755/kWh

Official SOP:
https://srtpv.bescom.org/SRTPV/document/Common%20SOP%20VNM\_GNM%2012.05.2026.pdf

### Implementation Policy

* Tariffs remain configurable inputs.
* Subsidies remain zero unless eligibility
is established.
* Published tariffs are not universally
applicable to all solar installations.
* Export compensation depends on metering
arrangement, commissioning date, applicable
regulations and utility approval.
* Annual energy balance does not reproduce
monthly utility settlement.
* Fixed charges and additional levies are
not explicitly modelled.
* SOLARPACT provides indicative estimates,
not official electricity bill predictions.

Verification status:
Regulatory framework and published reference
rates identified. Primary tariff order review,
subsequent amendments and project-specific
eligibility require confirmation.









\## 15. Real Building Geometry Validation



Validation date: 2026-12-17



Dataset:

Cached OpenStreetMap building footprints

from the automated-completion branch.



Dataset inspection:

\- Total building footprints: 922

\- Valid polygons: 922

\- Buildings with floor-count tags: 18

\- Buildings with explicit height tags: 0



Validation site:

Christ School

OSM building ID: OSM-115832813

Footprint area: 1676.32 m2



Controlled simulation assumptions:

\- Target building height: 9 m

\- Neighbouring building height: 18 m

\- Number of neighbouring buildings: 2

\- Demonstration solar capacity: 10 kWp

\- Performance ratio: 0.75

\- Direct solar fraction: 0.75

\- Solar data year: 2025

\- Projection: EPSG:32643



Annual results:

\- Unshaded generation: 14134.28 kWh

\- Shaded generation: 14081.77 kWh

\- Annual shading loss: 52.50 kWh

\- Annual shading loss percentage: 0.37%



Seasonal results:

\- Highest monthly energy loss:

&#x20; August, 0.59 percent

\- Lowest monthly energy loss:

&#x20; November, 0.14 percent

\- Highest sampled rooftop shading:

&#x20; April, 98.15 percent



Validation checks:

\- Twelve monthly shading records generated.

\- Shading fractions remained within 0 and 1.

\- Shaded generation did not exceed baseline.

\- Annual energy loss reconciled correctly.



Independent integration testing:

137 automated tests passed in 28.59 seconds

on the tested automated-completion snapshot.



Conclusion:

The structural shading and solar generation

engines successfully process real geographic

building polygons with assumed building heights.



Limitations:

Building heights were not physically measured.

Only selected nearby buildings were included.

The demonstration capacity was not optimized.

Monthly shading uses representative daylight

samples rather than continuous measurements.



This validates numerical and geographic

compatibility, not measured physical accuracy.



Frontend map-to-shading integration remains

subject to end-to-end verification.




## 16. Scientific Reference Verification Update

Review date: 2026-12-17

### NASA POWER Dataset Reproducibility

Original dataset download:

https://power.larc.nasa.gov/api/temporal/daily/point?parameters=ALLSKY_SFC_SW_DWN,T2M,WS10M&community=RE&longitude=77.5946&latitude=12.9716&start=20250101&end=20251231&format=CSV

The original raw dataset and processing script
are retained in the repository.

The dataset represents historical gridded estimates,
not direct rooftop instrument measurements.

### Central Electricity Authority Emission Factor

Source: CEA Annual Report 2025-26.

https://www.cea.nic.in/api/dashboardReports/view-pdf/en/26d6859e-8a21-4d90-a537-0f37d7919a89#page=31

Confirmed historical national grid emission factors:

- FY 2023-24: 0.727 kg CO2/kWh.
- FY 2024-25: 0.710 kg CO2/kWh.

The existing demonstration retains 0.727 for
consistency with earlier validation results.

The emission factor remains configurable.

Neither value represents a site-specific or
hourly marginal emission factor.

### PM Surya Ghar Subsidy Verification

Official government announcement:

https://www.pib.gov.in/PressReleasePage.aspx?PRID=2010133&lang=2&reg=48

Official MNRE guidelines:

https://mnre.gov.in/static/uploads/2025/07/fa89c9df8a171d9bfb30e3c7124fd12e.pdf

The published central subsidy structure has been
confirmed against government references.

Group housing common-facility assistance must
not automatically be applied to shared household
electricity allocation or VNM arrangements.

The eligible common-facility connection is
restricted to common-facility electricity supply
under the reviewed guidelines.

Project-specific eligibility and subsequent
amendments require confirmation.

Default subsidy remains zero.

### Karnataka Electricity Regulations

Official BESCOM distributed solar portal:

https://srtpv.bescom.org/

The portal lists:

- KERC tariff order dated 25 August 2026.
- Common SOP for VNM and GNM.
- KERC distributed solar regulations, 2026.

The export tariff figures in Section 14 are
corroborated by an available order transcription.

Complete primary tariff order review and
project-specific applicability remain pending.

The residential retail tariff schedule also
requires primary-source confirmation.

SOLARPACT continues to use configurable,
illustrative retail and export tariffs.

### Installation Cost Reference

The original PM Surya Ghar operational guidelines
provide historical benchmark installation costs.

Reference:

https://www.meecl.nic.in/wp-content/uploads/2024/08/Annexure-C-Operational-Guidelines-for-the-Implementation-of-PM-Surya-Ghar-Muft-Bijli-Yojana.pdf#page=6

These historical benchmarks are not current
vendor quotations.

The SOLARPACT demonstration assumption of
INR 55000/kWp remains illustrative.

### Final Scientific Backend Verification

Branch: solar-analytics

Test command:

    python -m pytest -q

Observed result:

    85 passed in 3.54s

Dependency check:

    python -m pip check

Observed result:

    No broken requirements found.

The remote branch contains both advanced
analytics engines, their automated tests
and integration documentation.

No unpushed local commits were reported.

### Remaining Validation Requirements

- Redesigned frontend integration.
- Final combined application testing.
- Python 3.12 compatibility confirmation.
- Physical building height verification.
- Project-specific tariff and subsidy eligibility.
- Utility approval for shared solar arrangements.

Automated tests establish software correctness
against tested expectations, not certified
engineering or regulatory accuracy.
