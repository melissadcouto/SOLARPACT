
# SOLARPACT - Demonstration and Acceptance Testing

Team: HELIO X
Event: CODE4CLIMATE - AAVARTAN 2026
Problem Statement: PS10
Technical Lead: Melissa

## 1. Purpose

This document defines the demonstration assumptions,
expected application behaviour and final acceptance
criteria for SOLARPACT.

Automated computational validation and interactive
application validation are recorded separately.

## 2. Verified Backend Status

| Metric | Result |
|---|---:|
| Tests passed | 118 |
| Tests failed | 0 |
| Tests skipped | 0 |
| Execution time | 8.27 seconds |
| Integration commit | 06c071b |

These results do not establish complete frontend
functionality or real-world engineering accuracy.

## 3. Baseline Demonstration Inputs

| Parameter | Value |
|---|---:|
| Participating households | 15 |
| Monthly community demand | 4700 kWh |
| Annual community demand | 56400 kWh |
| Total rooftop area | 300 m2 |
| Usable rooftop fraction | 0.65 |
| Area required per kWp | 8 m2 |
| Installation budget | INR 900000 |
| Installation cost per kWp | INR 60000 |
| Electricity tariff | INR 8/kWh |
| Performance ratio | 0.75 |
| Allocation strategy | smart |
| Alpha | 0.5 |
| Credit utilisation | 1.0 |
| Community subsidy | INR 0 |
| Individual subsidy | INR 0 |
| Individual capacity | 3 kWp |
| Annual maintenance rate | 0.01 |
| Annual generation target | 8000 kWh |
| Planning horizon | 10 years |
| Grid emission factor | 0.727 kg CO2/kWh |

Household demand is synthetic.

Financial parameters are illustrative assumptions,
not verified installation quotations or tariffs.

The emission factor is a historical national
reference reported by the scientific team.

## 4. Expected Rooftop Results

Usable rooftop area:

    300 * 0.65 = 195 m2

Maximum rooftop capacity:

    195 / 8 = 24.375 kWp

Maximum affordable capacity:

    900000 / 60000 = 15 kWp

Maximum feasible installation:

    min(24.375, 15) = 15 kWp

The selected capacity depends on the chosen
installation priority.

## 5. Installation Priority Tests

| Test | Expected Behaviour | Status |
|---|---|---|
| OPT-01 Budget First | Lowest-cost capacity satisfying generation target | Pending |
| OPT-02 Savings First | Maximum modelled horizon net benefit | Pending |
| OPT-03 Climate First | Maximum feasible generation | Pending |
| OPT-04 Zero budget | Zero installed capacity | Pending |
| OPT-05 Unreachable target | Budget First unavailable | Pending |
| OPT-06 Budget constraint | Gross investment does not exceed budget | Pending |
| OPT-07 Rooftop constraint | Capacity does not exceed rooftop potential | Pending |

## 6. FairShare Allocation Tests

| Test | Expected Behaviour | Status |
|---|---|---|
| FS-01 Equal | Equal allocation weights | Pending |
| FS-02 Demand-based | Weights proportional to demand | Pending |
| FS-03 Smart | Hybrid allocation weights | Pending |
| FS-04 Alpha zero | Equivalent to equal allocation | Pending |
| FS-05 Alpha one | Equivalent to demand-based allocation | Pending |
| FS-06 Conservation | Allocated energy equals generated energy | Pending |
| FS-07 Demand constraint | Utilised energy does not exceed demand | Pending |
| FS-08 Savings | Household credits equal utilised energy times tariff | Pending |

### Controlled Allocation Example

Household A demand: 100 kWh/month.
Household B demand: 500 kWh/month.
Monthly generation: 600 kWh.
Tariff: INR 8/kWh.
Credit utilisation: 100%.

| Strategy | Utilised Energy | Monthly Gross Savings |
|---|---:|---:|
| Equal | 400 kWh | INR 3200 |
| Smart, alpha 0.5 | 500 kWh | INR 4000 |
| Demand-based | 600 kWh | INR 4800 |

This is an illustrative controlled example,
not the result of the baseline community dataset.

## 7. Solar and Shading Tests

| Test | Expected Behaviour | Status |
|---|---|---|
| SOL-01 Solar dataset | Twelve monthly irradiance records | Pending |
| SOL-02 Generation | Monthly and annual generation displayed | Pending |
| SOL-03 Shading | Shading reduces estimated generation | Pending |
| SOL-04 No shading | Unshaded model clearly identified | Pending |
| SOL-05 Zero capacity | Zero solar generation | Pending |
| SOL-06 Consistency | Optimiser uses shading-adjusted solar yield | Pending |

Shading calculations require suitable projected
building geometry and building height assumptions.

Estimated building heights must be clearly labelled.

## 8. Financial Validation

| Test | Expected Behaviour | Status |
|---|---|---|
| FIN-01 Installation cost | Capacity multiplied by cost per kWp | Pending |
| FIN-02 Maintenance | Gross installation cost multiplied by maintenance rate | Pending |
| FIN-03 Reconciliation | Annual gross savings equal household monthly savings multiplied by 12 | Pending |
| FIN-04 Net savings | Gross savings minus maintenance | Pending |
| FIN-05 Payback | Net investment divided by positive annual net savings | Pending |
| FIN-06 Nonpositive savings | Payback unavailable | Pending |
| FIN-07 Subsidy safeguard | Applied subsidy does not exceed gross cost | Pending |
| FIN-08 Export separation | Export revenue is not added to FairShare savings | Pending |

## 9. Community Affordability Tests

| Test | Expected Behaviour | Status |
|---|---|---|
| COM-01 Shared investment | Net community cost divided by household count | Pending |
| COM-02 Individual investment | Individual installation expenditure displayed | Pending |
| COM-03 Upfront reduction | Relative investment reduction calculated correctly | Pending |
| COM-04 Capacity comparison | Capacity per household displayed | Pending |
| COM-05 Normalised comparison | Investment per equivalent kWp displayed | Pending |
| COM-06 Savings consistency | Shared average savings match reconciled financial results | Pending |

Lower upfront investment alone does not prove
that shared solar has a lower cost per kWp.

## 10. Alternative Financial Scenarios

| Test | Expected Behaviour | Status |
|---|---|---|
| SCN-01 Self-consumption | Separate hypothetical results displayed | Pending |
| SCN-02 Grid export | Export compensation modelled separately | Pending |
| SCN-03 Virtual Net Metering | Simulated shared credits displayed | Pending |
| SCN-04 Revenue separation | Scenario savings not added together | Pending |
| SCN-05 Assumptions | Tariff and credit assumptions clearly identified | Pending |

Actual billing arrangements and VNM eligibility
require utility and regulatory verification.

## 11. Environmental Impact Tests

| Test | Expected Behaviour | Status |
|---|---|---|
| ENV-01 Carbon estimate | Annual generation multiplied by emission factor | Pending |
| ENV-02 Unit conversion | Kilograms divided by 1000 for tonnes | Pending |
| ENV-03 Zero generation | Zero potential avoided emissions | Pending |
| ENV-04 Shading effect | Reduced generation reduces potential avoided emissions | Pending |

Carbon estimates represent potential operational
grid emissions avoided, not lifecycle emissions.

## 12. Geospatial and Dashboard Tests

| Test | Expected Behaviour | Status |
|---|---|---|
| UI-01 Application launch | No startup errors | Pending |
| UI-02 Household dataset | Fifteen synthetic households loaded | Pending |
| UI-03 Manual inputs | Rooftop area can be entered manually | Pending |
| UI-04 Building map | Building footprints displayed | Pending |
| UI-05 Building selection | Selected area updates calculations | Pending |
| UI-06 Missing map data | Manual assessment remains available | Pending |
| UI-07 Input changes | Results update correctly | Pending |
| UI-08 Zero rooftop | No invalid chart or division errors | Pending |
| UI-09 Financial display | Unavailable payback handled gracefully | Pending |
| UI-10 Assumptions | Scientific and financial limitations visible | Pending |

## 13. Deployment Acceptance

- [ ] Complete dashboard integrated.
- [ ] Real neighbourhood dataset integrated.
- [ ] Scientific source documentation integrated.
- [ ] Full regression suite passes.
- [ ] Local Streamlit application launches.
- [ ] Interactive acceptance tests completed.
- [ ] No unresolved critical errors.
- [ ] README updated with final test results.
- [ ] Integration branch merged into main.
- [ ] Cloud deployment successful.
- [ ] Deployed application tested.
- [ ] Offline demonstration fallback prepared.

## 14. Demonstration Sequence

1. Introduce the rooftop ownership and affordability problem.
2. Present the SOLARPACT community-based approach.
3. Display rooftop geometry and feasible installation capacity.
4. Explain solar irradiance and seasonal shading.
5. Compare the three installation priorities.
6. Demonstrate FairShare allocation strategies.
7. Compare shared and individual investment.
8. Present financial and environmental outcomes.
9. Explain scientific assumptions and limitations.
10. Conclude with community accessibility and future scope.

## 15. Final Validation Record

Final integration commit: Pending
Final automated test count: Pending
Browser validation: Pending
Deployment URL: Pending
Critical issues: Pending review
Release approval: Pending

No pending acceptance test should be marked as
passed without actual verification.

---

SOLARPACT - Shared Solar. Shared Opportunity.
