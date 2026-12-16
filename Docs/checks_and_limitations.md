# Checks and limitations: green hydrogen model

What was verified, what was caught and fixed, and what the model cannot do yet. A line is added every time something is checked, caught or found missing.
Becomes the README section "Validation and limitations" and the limitations page of the dashboard.
Choices and their reasons, and the version history, live in `decision_log.md`.

## 1. Validation checks: what was verified, and against what
| # | Date | Check | Result |
|---|---|---|---|
| V1 | 6 Nov 2026 | Cost parts add up to the total LCOH (automatic check in the model) | Passes |
| V2 | 6 Nov | Without economies of scale (exponent 1.0), LCOH does not depend on plant size (automatic check) | Passes |
| V3 | 6 Nov | LCOH rises €0.055/kg per €1/MWh of electricity = MWh needed per kg (54.6 kWh), independent of capacity factor | Matches hand calculation |
| V4 | 6 Nov | Stack cost is zero when the stack outlives the plant (automatic check); 60,000 h stack gives one replacement in year ~13.7 | Passes |
| V5 | 7 Nov | Each new cost predicted by hand before running (water ~€0.01/kg, grid €1.5M/yr ÷ ~0.8 million kg ≈ €1.87/kg) | Matches predictions |
| V6 | 7 Nov | Grid tariff contribution (€1.87/kg) vs TNO 2024 (grid tariffs add > €2/kg in Dutch projects) | Consistent |
| V7 | 9 Nov | Every base value lies inside its sourced (low, high) range (automatic check; since 28 Nov in `run_checks()` of `h2_model.py`) | Passes |
| V8 | 9 Nov | LCOH almost exactly proportional to efficiency: 10.07 × 47/54.6 = €8.67 by hand vs €8.70 from the model | Matches |
| V9 | 9 Nov | TNO capex scenario (€13.16/kg, 10 MW plant, see C13) vs TNO's own base case for Dutch projects (€13.69/kg) | Close, but the comparison mixed plant sizes (C13); redo in A4 |
| V10 | 10 Nov | Hourly price data: 8,760 hours, no missing hours | Passes |
| V11 | 10 Nov | 2025 average day-ahead price vs published figure (Electricity Maps: €86.8/MWh) | Matches: €86.8 |
| V12 | 11 Nov | Negative-price hours 2025 vs published figure (Synertics: 584) | Matches: 584 |
| V13 | 11 Nov | Shared module at 100 MW reproduces earlier results (€10.07 base, €7.48 at CF 0.9, €6.40 at €1,000/kW) | Matches |
| V14 | 11 Nov | Offshore wind capacity factor 2025 from ENTSO-E (0.377) vs typical values (~0.40–0.50) | Plausible |
| V15 | 11 Nov | ENTSO-E average production vs installed capacity: solar 57 MW vs 29,282 MW; onshore 807 vs 7,178 MW; offshore 1,787 vs 4,739 MW | Confirms C7 |
| V16 | 28 Nov | Capex input checked against IEA's own text (not a news article): $1,900–2,500/kW alkaline outside China, 2025; midpoint $2,200 ÷ 1.130 = €1,947/kW ≈ old €1,950 | Base value confirmed; scope label corrected (C12) |
| V17 | 28 Nov | A1 effect on LCOH: indirect 5% on capex €2.48/kg → +€0.12/kg; model €10.07 → €10.18. Capex range €1,681–2,212/kW moves capex + O&M together → €9.73–10.64/kg | Matches hand calculation |
| V18 | 28 Nov | Notebooks 01–02 now import `h2_model.py` and give €10.18/kg; notebook-03 results recomputed from the published average prices (CF 0.9 at €77.4/MWh; 1,211 h at −€1.6/MWh): with the old inputs this reproduces €7.47 (notebook: €7.48) and €18.93 | Matches; new values €7.54 and €19.36/kg, to confirm when notebook 03 is rerun |
| V19 | 16 Dec | Stack model (A2a) against the prototype in `v2_plan.md`: calibrated ohmic term r = 0.2721 Ω·cm²; system 54.6 kWh/kg at full load; best efficiency at 31% load, 51.35 kWh/kg (prototype 51.4 at 30%); 25% load gives 26.5% of rated H2; voltage never below 1.229 V and rising with current; energy per kg always above the LHV (33.33 kWh/kg). Five tests in `tests/test_my_stack.py` pass | Matches |

## 2. Problems caught and fixed
| # | Date | Problem | How it was caught | Fix |
|---|---|---|---|---|
| C8 | 6 Nov | Changelog lines added to the notebook before the changes themselves: the notebook claimed sourced values and stack replacement that were not in the code yet | Review of the notebook: base LCOH still €5.73 | Changes made first, changelog filled in with the real result afterwards |
| C1 | 9 Nov | Efficiency range 47–73 kWh/kg: the high end came from an old (2017) survey including outdated systems, and made efficiency look dominant | Tornado chart dominated by one bar; source critique | Range 50.5–57.6 from recent sources |
| C2 | 9 Nov | Electricity price range 77–87 €/MWh too narrow, with the base at the top edge | One-sided tornado bar, although electricity is ~47% of the cost | 77–96 €/MWh (three post-crisis years); 2022 as stress test |
| C9 | 9 Nov | Outdated text after the base case changed (section 5 still quoted €4.63 vs €5.73/kg) | Review of text cells against outputs | Text updated to current results |
| C10 | 9 Nov | TNO scenario: setting the reference size to 100 MW with a 10 MW plant scaled TNO's price up to ~€3,830/kW | Review of the scenario inputs | Intended (smaller plants cost more per kW), explained in the notebook; size issue removed by the 100 MW base (D7) |
| C11 | 9 Nov | Tornado legend showed both colours as blue (empty bars carry no colour) | Visual check of the chart | Labels put on the first real bar of each colour |
| C3 | 10 Nov | ENTSO-E download included the first value of 2026 (8,761 hours) | Hour count ≠ 8,760 | Filter `index < end` (placed after the download, not before) |
| C4 | 10 Nov | From 1 Oct 2025 prices are 15-minute values: a plain average over-weights Oct–Dec (€87.3 vs €86.8) | 15,386 values; time stamps 15 minutes apart | Resample to hourly means |
| C5 | 11 Nov | Green-hours rule applied as ≤ €20/MWh only; the EU rule is ≤ €20 OR < 0.36 × ETS price (≈ €26.6 in 2025) | Rereading the regulation during the project review | `rfnbo_price_threshold()`: 1,144 → 1,211 hours; €19.96 → €18.93/kg |
| C6 | 11 Nov | Wrong hydrogen output figures in an explanation (10× too low) | Recalculated during the review | 10 MW makes ~160,000 kg/yr at CF 0.1 and ~1.44 million at CF 0.9 |
| C7 | 11 Nov | ENTSO-E under-reports Dutch solar (CF 0.002) and onshore wind (CF 0.113): most of it is connected to regional grids, while installed capacity counts everything | Capacity factors compared with typical values (~0.10 and ~0.25–0.30); confirmed by V15 | 3b uses offshore wind only (D16); solar/onshore later from a weather-based source |
| C12 | 28 Nov | Capex labelled "equipment only" and the IEA–TNO gap blamed on missing indirect costs. IEA says EPC and contingency are more than half of its installed capex, so adding them on top would have double-counted (~+€0.5/kg wrongly) | Reading the IEA source itself during A1 | Label corrected to installed incl. EPC + contingency; indirect costs = owner's costs only (5%); TNO gap left open for A4 |
| C13 | 28 Nov | The TNO capex scenario (€13.16/kg) was still quoted after the base moved to 100 MW, but it had been calculated for a 10 MW plant with TNO's 100 MW price scaled up (C10). At 100 MW, with no extra owner's costs (TNO's figure is a full-project cost), it is €11.53/kg: the IEA–TNO gap is €1.35/kg, not ~€3/kg | Rerunning notebook 02 on the shared model | Notebook 02, brief and decision log corrected; V9 to be redone in A4 |
| C14 | 28 Nov | Notebooks 01 and 02 kept their own copy of the model (10 MW, old inputs) and still printed €10.07 after the shared model changed | The A1 result did not show up in notebook 01 | Both notebooks import `h2_model.py` from GitHub; ranges moved into the module (`RANGES`) |

## 3. Known limitations
**Scope: cost side only (added 12 Nov)**
- The model calculates what hydrogen costs to produce, not what it is worth to a buyer. Research question 3 needs the comparison.
- Not yet modelled: what a Dutch buyer avoids or gains by switching: grey hydrogen cost including the CO2 price (≈ €0.75/kg at €74/t × 10.13 kg CO2/kg), RED III penalties for missing the renewable-hydrogen quota, and renewable-fuel credits (HBE/ERE) for refineries.
- Until then, the results (€10.18/kg base, €7.54/kg grid optimum, €19.36/kg certified green in low-price hours) show cost only and cannot say whether a project is competitive.

**Data and sources**
- One year of prices and production (2025); other years may give different results.
- 15-minute prices averaged to hourly: slightly understates the value of flexibility.
- Solar and onshore wind profiles not yet usable (C7).
- Installed capacity taken at the start of 2025: capacity added during the year makes the offshore capacity factor slightly too high.
- Some inputs rest on weak or second-hand sources: efficiency via a manufacturer citing BNEF; stack replacement cost (48%) from a single study on PEM; compressor capex is an EU programme target, not a market price; owner's costs (5%) from one US study (EPRI 2022). Capex now checked against IEA's own text (V16), but IEA does not state the plant scale.

**Costs not (yet) included or not yet sourced**
- Hydrogen network entry tariff (input exists, value 0 until sourced).
- Supplier and balancing fees on electricity (not modelled). Energy tax resolved: electrolysis is exempt (D26).
- Land, permits, development and interest during construction beyond the 5% owner's costs (D27). These do not close the IEA–TNO gap (C12, C13); the gap is for A4.
- Hydrogen storage for steady delivery to a buyer (research questions 1–2, task A2).
- Standby energy and restart costs; Guarantees of Origin for green routes.
- Possible revenues: oxygen, waste heat.

**Policy context not yet modelled**
- Dutch grid tariffs apply in full to electrolysers, while Germany and Belgium exempt them; a Dutch exemption is under discussion.

**Physics and operation**
- Minimum load (20%) and hot standby (2% of rated power) are modelled in `h2nl/stack.py` (A2a); start-up time and restart costs are not.
- Part-load efficiency modelled with the Ulleberg (2003) curve (A2a). No degradation over stack life. Simplifications: reversible voltage at 25 °C (1.229 V) instead of ~1.18 V at 80 °C (only shifts the calibrated r); Ulleberg parameters s, t, f1, f2 still to verify against Table 1 of the paper.
- Availability assumed at 95% (not yet sourced).

**Method**
- Levelised cost with a constant-price annuity (CRF), not a year-by-year cash flow; strictly, the discount rate should be a real rate.
- One-at-a-time sensitivity: inputs that move together (gas price → power price and grey hydrogen cost) are not captured.
- Perfect knowledge of day-ahead prices (realistic for the day-ahead market, not for longer horizons).
- Capex scope: IEA installed cost incl. EPC + contingency (D6, resolved 28 Nov); plant scale not stated by IEA, assumed large-scale. In the code the variable is still called `capex_equipment`: rename to `capex_installed` at release.
- Emissions use the average grid factor; the marginal (gas plant) factor only as a stress test.
