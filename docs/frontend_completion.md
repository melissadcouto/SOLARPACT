# SOLARPACT — Enhanced dashboard
Team HELIO X | PS10 | Community rooftop solar decision support

## Demonstration
Run `python -m streamlit run app.py` from the repository root in the configured Python 3.12 environment. No deployment or paid API is required.
Start with manual assessment and the included synthetic household consumption dataset. Set rooftop area, budget, tariff and allocation strategy. Review the selected installation priority, energy, savings, FairShare, shared versus individual solar, optimizer and climate impact tabs.

## Map and shading
The map mode uses the committed data/christ_buildings.geojson cache containing 922 real OSM building footprints (recovered from successful run 49875699953 and committed as fb007a9). No download is required for the included demonstration. Generate this using `python scripts/cache_osm_buildings.py`, or obtain the verified-osm-footprints artifact from a successful GitHub Actions run and extract the GeoJSON to data/. The downloader queries OSM building ways within 500 m of the configured Bengaluru campus reference coordinates. It does not include all building relations. Verify the mapped site before relying on it.
Select a building from the dropdown; the selected footprint supplies estimated roof plan area. The usable fraction remains adjustable. If no cache is present, use manual mode.
Optional structural shading uses projected UTM geometry, representative monthly solar positions and OSM height tags where available. Missing heights use 3 m per level or an assumed 9 m. MultiPolygon targets are not supported; trees, terrain, roof equipment and missing buildings are excluded. Uniform shading remains an illustrative alternative.

## Scientific and financial caveats
Footprint area is not a structural survey. Tariffs, costs, credit utilization and subsidies are editable assumptions. Virtual net metering is hypothetical, not guaranteed eligibility. Shared and individual systems may differ in capacity per household. Avoided CO2 assumes grid displacement. See scientific_sources.md for methodology.

## Validation
GitHub Actions run 49875197835 verified 134 passing tests and 10 nonblocking deprecation warnings on commit ab4110485470db0ac22cf10ebc2cec81e6c340b1. Run 49875699953 subsequently verified 135 passing tests, including manual dashboard startup, and retrieved 922 real OSM footprints. Run 49877212760 verified 136 passing tests including map-mode startup on the committed cache. It reported 2776 deprecation warnings; projection calls were subsequently modernized, pending revalidation. Real OSM retrieval and browser appearance are not certified by that earlier run.

## Integration
All enhancements are on automated-completion, based on integration. Review and test before merging. Main and member branches are not changed by this work.
