# Decision log and changelog: green hydrogen model

Part 1 lists every important choice: what, why, and what would change it. Part 2 lists every change to the model in date order, with its effect on the LCOH.
Add a line at the moment a choice or change is made.
Becomes the README sections "Method and assumptions" and "Version history", and the answer to "what was your hardest decision?".
Verified results, caught errors and limitations live in `checks_and_limitations.md`.

# Part 1: Decisions

## Scope and question
| # | Date | Decision | Why | What would change it |
|---|---|---|---|---|
| D1 | 5 Nov 2026 | Country: the Netherlands, grid-connected plant | Where I study; strong data (ENTSO-E, TNO); active hydrogen policy | Other countries can be added via a country dictionary (D14) |
| D17 | 5–6 Nov | Build the model structure first with placeholder inputs, then replace them one by one with sourced values | A working, checked structure first; each sourced change can then be measured on its own | – |
| D10 | 10–11 Nov | Two production routes: cost-optimal grid hydrogen vs certified green (RFNBO) | The cheapest operation is not certified green and is partly fossil-powered | – |
| D13 | 11 Nov (superseded by D30) | Research question reframed: from "cheaper than grey?" to "what is renewable hydrogen worth to a Dutch buyer, and does that cover its cost?" | Buyers face RED III mandates, penalties and credits, so grey hydrogen is not their only alternative | – |
| D30 | 28 Nov (superseded by D31) | Research question: lowest cost of a constant 1 t/h of certified renewable hydrogen for a Dutch factory, and the wind, electrolyser and storage sizes. Bioprocess project parked until Feb | Design question; one deep project | Superseded: overlaps with the TU Delft baseload thesis and hourly-matching studies |
| D31 | 28 Nov | **Research question (Version 2): how much offshore wind should a Dutch alkaline electrolyser contract per MW of electrolyser to make certified renewable hydrogen at the lowest cost, and how does the answer change if the EU postpones hourly matching?** Sub-questions: optimal ratio (0.5–4.0, surplus sold); hourly vs hourly + low-price rule vs monthly; effect of part-load physics. Built on another AI's plan with its errors fixed (see `v2_plan.md`). Alternative considered: cost curve against green share applied to the Dutch 4% vs 42% gap (more original, less engineering) | Jeremías's choice: strongest engineering content (electrochemical part-load model, minimum load, standby) and a live EU decision (2026 review of hourly matching) | Sizing is well studied (TU Delft 2025, 2026): the project must show what is new (Dutch 2025 data, grid tariff, surplus revenue, value of postponement) and cite prior work |
| D32 | 29 Nov | Sub-question 3 becomes **robustness**: Monte Carlo over costs, PPA price, wind yield and stack behaviour (physics stays the method underneath). Every step uses an industry-standard method: H2A-style discounted cash flow (replaces CRF), AACE 18R-97 Class 4 capex range, AACE 41R-08/118R-21 Monte Carlo range estimating with P10/P50/P90, HOMER-style enumeration for sizing, P50/P90 wind yield, EU DA 2023/1184 + 2023/1185 (3.38 kgCO2e/kg) for certification. Price-forecasting idea rejected | Adds a quantitative signal without losing engineering; standard methods make every step defensible to engineers, financiers and admissions tutors; Monte Carlo is cheap because dispatch is stored once per case | If the cost curve is flat near the optimum, robustness becomes a one-line result → use multi-year weather (spring) as the main robustness test |
| D33 | 14 Dec | Robustness of the optimum tested on **three real weather years (2023, 2024, 2025)** of ENTSO-E offshore wind and day-ahead prices, replacing the ±6% scaling of 2025 annual yield | Scaling changes how much wind there is, not when it blows or how it lines up with prices, and timing drives the optimal ratio; same data source and API as notebook 03, about 2 h extra, mostly Claude's data plumbing | 2023 prices still elevated after the crisis (caveat in write-up); more years in spring if a research group asks |
| D34 | 14 Dec | **Jeremías writes all Version 2 code himself**, tests included. Claude tutors, challenges the plan, sources and verifies inputs, reviews code and keeps the docs | So that the AI-use statement can say truthfully: AI was used to learn, shape the direction and plan, and review code; every line of the model can be defended in an interview | Time: ~40–45 h left instead of ~26 h → see D35 |
| D35 | 14 Dec | Full scope stays for v2.0 on 3 Jan 2027. Checkpoint: if the DCF cost function and ratio sweep (A3) are not done by 23 Dec, the Monte Carlo moves to a v2.1 in February | Jeremías's choice; the checkpoint protects a finished release before the January exams | Missing the 23 Dec checkpoint |

## Project and technology
| # | Date | Decision | Why | What would change it |
|---|---|---|---|---|
| D2 | 6 Nov | Base technology: alkaline | Slightly cheaper and more efficient (54.6 vs 55.1 kWh/kg); longer claimed stack life | PEM may win under variable operation |
| D3 | 6 Nov | Discount rate 8% (WACC) | Sources: 7% low-risk, 10% high-risk, 4% with policy support; a Dutch project still carries technology and offtake risk | Strictly a real rate fits constant prices (~6%) |
| D18 | 6 Nov | Stack lifetime 90,000 h as base (manufacturer claim); 50,000 h as low value | Base follows the technology claim; IEA uses 50,000 h as the economic optimum given degradation | Field data on real stack life |
| D6 | 11 Nov, resolved 28 Nov | Capex €1,947/kW = midpoint of IEA GHR 2026 range for alkaline outside China, 2025 ($1,900–2,500/kW) at the ECB 2025 average 1.130 USD/EUR; range €1,681–2,212/kW. Scope: **installed cost incl. EPC and contingency** (IEA: these are more than half of total capex), not equipment only. Applied at the 100 MW reference size | Checked against IEA's own text instead of a news article quoting it | IEA states a plant scale or scope that differs; a European project-level dataset |
| D7 | 11 Nov | Base size 100 MW (was 10 MW) | Typical Dutch project size; TNO reference size; matches TenneT high-voltage tariff. LCOH unchanged (€10.07/kg) because all costs scale linearly with size at these inputs | A smaller, regionally connected project needs a different grid tariff |
| D8 | 9–11 Nov, updated 28 Nov | IEA installed capex as base; TNO full-project capex as a scenario (€3,050 × 0.93 = €2,840/kW, excluding the compressor modelled separately; no extra owner's costs). Indirect costs on top of IEA = owner's costs only (D27) | TNO costs are higher: €11.53/kg at 100 MW (the earlier €13.16 was for a 10 MW plant, C13). The gap of €1.35/kg is NOT explained by EPC or contingency, since IEA already includes them | Resolve in A4 (benchmark vs TNO) |
| D19 | 7 Nov | Water: buy demineralised water (10 L/kg) instead of purifying on site (~15 L/kg) | Simplest for a first model; the cost is tiny either way (~€0.01/kg) | Water availability (permits, scarcity) rather than price |
| D20 | 7 Nov | Compression into the Dutch hydrogen network (~30 → 50 bar); compressor sized on peak output, replaced once (14-year life) | Network delivery is the realistic Dutch route; Gasunie network pressure ~50 bar | Delivery to a specific buyer or to storage at higher pressure (up to ~2.5 kWh/kg at 200 bar) |
| D24 | 7 Nov | Restart/cycling costs deferred until the model runs hour by hour | With a flat capacity factor the model cannot see how often the plant starts | Count starts × cost per start, or a minimum run time, in the hourly supply model (A2) |

## Data and inputs
| # | Date | Decision | Why | What would change it |
|---|---|---|---|---|
| D4 | 6 Nov | Data year 2025 | Latest full year; after the energy crisis | Repeat with 2023/2024 |
| D21 | 6–9 Nov | Capacity factor kept as an unsourced placeholder (0.5) until Milestone 3 | It is an operating decision, not a fixed input: it must come from real prices | Set from hourly prices (Milestone 3: optimum 0.9) |
| D22 | 7–9 Nov | Grid tariff: TenneT HV €150k/MW/yr as base; EHV €116k as low; non-firm contract (€57k, ~15% curtailment) as a scenario, not part of the range | The non-firm contract is a commercial choice and also cuts running hours | Regional tariffs for smaller plants; Dutch policy changes (Germany and Belgium exempt electrolysers) |
| D5 | 9 Nov | Sourced (low, high) ranges instead of ±20% in the sensitivity analysis; since 28 Nov defined once in `h2_model.py` (`RANGES`) | Equal % changes are not equally realistic | Better sources narrow or widen the ranges |
| D23 | 9 Nov | Tornado chart: hours per year excluded (fixed fact), plant size excluded (design choice), lifetime kept (choice and uncertainty), scale exponent skipped at reference size, bars below €0.05/kg not drawn | Show only real uncertainties that matter | – |
| D9 | 10 Nov | 15-minute prices (from 1 Oct 2025) averaged to hourly | One consistent time step for the whole year | Slightly understates the value of flexibility |
| D25 | 10 Nov | Operating strategy for grid hydrogen: run in the cheapest hours, with day-ahead prices known in advance | Day-ahead prices are published the day before, so scheduling on them is realistic | Profit-based dispatch with a hydrogen price (break-even power price) |
| D16 | 11 Nov | Milestone 3b uses offshore wind only | ENTSO-E under-reports Dutch solar and onshore wind production (see C7); offshore data is complete and matches the typical Dutch hydrogen PPA | Add solar/onshore from a weather-based source (e.g. Renewables.ninja) |
| D26 | 28 Nov | Electricity energy tax = €0/MWh | Dutch energy tax exempts electricity used directly to produce hydrogen by electrolysis, incl. demineralisation, purification and compression (Wbm art. 64, Wet fiscale klimaatmaatregelen industrie en elektriciteit, Kamerstuk 36432-3). Admin and office loads are taxed but negligible | Exemption repealed or narrowed; supplier and balancing fees still unsourced |
| D27 | 28 Nov | Indirect costs = 5% of capex (owner's costs only), range 3–8% | IEA capex already contains EPC and contingency, so adding them again would double-count; EPRI (2022) owner's costs = 4.5–6% of total plant cost. Applied to the capex line only, not to O&M or stack replacement | A European source for owner's costs; development and land costs from a Dutch project |

## Rules and regulation
| # | Date | Decision | Why | What would change it |
|---|---|---|---|---|
| D11 | 11 Nov | Green-hours limit = max(€20, 0.36 × ETS price), using the yearly ETS average (€74/t → €26.64/MWh) | The EU rule allows either condition; the yearly average is a simplification | Hourly ETS prices would be more exact |
| D12 | 11 Nov | Emissions at the AVERAGE grid factor (262 g/kWh, 2025); marginal (gas plant) factor only as a stress test | The average is the standard reporting basis; the marginal factor shows the effect on the power system | – |

## Model structure and workflow
| # | Date | Decision | Why | What would change it |
|---|---|---|---|---|
| D14 | 11 Nov | Model split into PROJECT / TECHNOLOGY / COUNTRY dictionaries in one shared module (`h2_model.py`) | Any part can be swapped; other countries and technologies plug in without code changes; no copies across notebooks | – |
| D15 | 11 Nov, updated 28 Nov | Code on GitHub (every notebook clones the repository in its first cell); downloaded data in Google Drive | One source of truth for the code with version history; data files are large and can be regenerated from ENTSO-E | – |
| D28 | 28 Nov | Keep the model as a `.py` module, not a notebook | Importable by every notebook, one source of truth, testable; expected professional structure | – |
| D29 | 28 Nov | The regression check in `run_checks()` keeps a hard-coded base LCOH, updated on purpose when inputs change (€10.07 → €10.18) | Its job is to catch unintended changes; deleting it would remove that protection | – |

# Part 2: Changelog (model changes and their effect)
Base case = CF 0.5, flat electricity price, unless stated otherwise.

| Date | Change | Base LCOH |
|---|---|---|
| 5 Nov 2026 | Core model: capex (via CRF), O&M, electricity. Placeholder inputs (10 MW, €1,800/kW, 55 kWh/kg, €50/MWh) | €5.73/kg |
| 6 Nov | Assumptions moved into one dictionary; `lcoh_breakdown()` and automatic checks added | €5.73 |
| 6 Nov | Economies of scale added (exponent 1.0 placeholder) | €5.73 |
| 6 Nov | Milestone 2: electricity price chart (CF 0.5 and 0.9), ±20% tornado chart | – |
| 6 Nov | Sourced base values: capex €1,950/kW (IEA), efficiency 54.6 kWh/kg (BNEF), electricity €87/MWh (TenneT), scale exponent 0.87 | €5.73 → €7.96 |
| 6 Nov | Stack replacement added (48% of capex, 90,000 h): no replacement at CF 0.5 (60,000 h test: €8.37) | €7.96 |
| 7 Nov | Water added (10 L/kg at €0.85/m³) | €7.96 → €7.97 |
| 7 Nov | Grid transport tariff added (€150k/MW/yr, TenneT HV) | €7.97 → €9.83 |
| 7 Nov | Compression into the Dutch H2 network added (~30 → 50 bar) | €9.83 → €10.07 |
| 9 Nov | Capex scope scenario: TNO full-project capex (base unchanged; 10 MW plant, see C13) | Scenario: €13.16 |
| 9 Nov | Sourced ranges revised (efficiency, electricity price, lifetime, stack life, grid tariff); tornado redrawn with sourced ranges; scenarios: 2022 power price €18.57, non-firm grid €8.91 (€9.63 with curtailment) | €10.07 |
| 10 Nov | Milestone 3: ENTSO-E 2025 hourly prices; run in cheapest hours; optimum CF 0.9 at €77.4/MWh | Scenario: €7.48 |
| 11 Nov | Price statistics; green-hours shortcut (≤ €20: €19.96; corrected rule ≤ €26.64: €18.93); capex test €1,000/kW → €6.40 at CF 0.8 | Scenarios |
| 11 Nov | Shared module `h2_model.py`: PROJECT / TECHNOLOGY / COUNTRY structure, 100 MW base, new inputs at 0 until sourced (H2 network tariff, electricity tax, indirect costs), new functions (break-even power price, grid H2 emissions, RFNBO threshold, part-load efficiency); data in Google Drive | €10.07 (unchanged) |
| 11 Nov | Milestone 3b started: ENTSO-E generation profiles; offshore wind capacity factor 0.377 | – |
| 28 Nov | A1: capex €1,950 → €1,947/kW (IEA midpoint, scope = installed incl. EPC + contingency); electricity tax confirmed €0 (exempt); indirect costs 0 → 5% (owner's costs); regression check updated | €10.07 → €10.18 (capex range €1,681–2,212 → €9.73–10.64; indirect 3–8% → €10.13–10.26) |
| 28 Nov | A1b: notebooks 01–02 import the shared model (no own copies); sourced ranges moved into `h2_model.py` (`RANGES`) with an automatic range check; all notebooks load the model from GitHub. Updated results: TNO scenario €11.53 (C13), grid optimum €7.54, low-price hours €19.36, 2022 power price €18.69, non-firm grid €9.03 (€9.77 with curtailment), 10 MW plant €11.34 | €10.18 |
| 16 Dec | A2a: part-load stack physics in `h2nl/stack.py` (Ulleberg 2003: cell voltage, Faraday efficiency, calibrated ohmic term, load curve with balance of plant, minimum load and hot standby) with own tests in `tests/test_my_stack.py` | No LCOH change yet: the curve enters the cost once the hourly dispatch (A2b) uses it |
