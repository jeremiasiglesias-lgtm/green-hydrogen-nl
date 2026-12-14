# How much offshore wind should a Dutch electrolyser contract?

**Research question (Version 2):** How much offshore wind should a Dutch alkaline electrolyser contract per MW of electrolyser to make certified renewable hydrogen at the lowest cost, and how does the answer change if the EU postpones hourly matching?

1. **Optimum:** the cost-optimal wind-to-electrolyser ratio (0.5 to 4.0), with surplus wind sold at the day-ahead price.
2. **Rules:** hourly matching vs hourly + low-price rule vs monthly matching, and what a postponement of hourly matching is worth in €/kg.
3. **Robustness:** Monte Carlo (P10/P50/P90) over costs, PPA price, wind yield and stack behaviour, and how stable the optimum is.

Part-load stack physics (Ulleberg 2003: efficiency curve, minimum load, hot standby) is the method underneath all three.

A techno-economic model in Python, built by Jeremías Iglesias González (BSc Chemical Engineering and Chemistry, TU/e). Version 2.0 release planned for 3 January 2027.

## Status (December 2026)
- ✅ Version 1: levelised cost of hydrogen for a 100 MW grid-connected alkaline electrolyser (NL 2025): **€10.18/kg** at a flat power price of €87/MWh
- ✅ Sensitivity analysis with sourced ranges; hourly operation on 2025 Dutch day-ahead prices: grid optimum **€7.54/kg** (not certified green), EU low-price hours only **€19.36/kg**
- 🔧 In progress: `h2nl/` package. Part-load stack physics (`h2nl/stack.py`, tests in `tests/`)
- ⏭ Next: hourly dispatch with EU matching rules, discounted-cash-flow LCOH, ratio sweep, Monte Carlo

## Structure
- `h2nl/`: Version 2 package (stack physics first; dispatch, rules, economics, sizing and uncertainty to follow)
- `tests/`: pytest tests that specify correct behaviour (run with `python -m pytest -q`)
- `h2_model.py`: the shared model: project / technology / country inputs with sources, sourced ranges, cost of hydrogen, EU rules, emissions, and checks that run on import
- `notebooks/`: one notebook per milestone, all importing `h2_model.py`
  - `01_core_model.ipynb`: cost of hydrogen and the assumptions table with all sources
  - `02_sensitivity.ipynb`: power price chart, tornado charts, plant size, IEA vs TNO capex, stress tests
  - `03_hourly_prices.ipynb`: 2025 hourly prices, best running hours, EU low-price rule, wind profiles
- `Docs/project_brief.md`, `Docs/v2_plan.md`: task plan, methods and code structure for Version 2
- `Docs/decision_log.md`: every modelling choice, why, and what would change it; version history
- `Docs/checks_and_limitations.md`: validation checks, errors caught and fixed, known limitations

## How to run
Open a notebook in Google Colab with the badge at its top. The first cell downloads this repository, so every notebook uses the current `h2_model.py`. Notebooks 01 and 02 need nothing else. Notebook 03 downloads 2025 data from the ENTSO-E Transparency Platform (free API key, stored as the Colab secret `ElectricityPricesAPI`) and caches it in Google Drive; data files are not stored in the repository.

## Main sources
IEA Global Hydrogen Review 2026 (electrolyser capex); ENTSO-E Transparency Platform (2025 prices and generation); TNO (2024) Dutch electrolysis cost study; TenneT (grid tariffs); EU Delegated Regulation 2023/1184 (renewable hydrogen rules). Full list with links in the assumptions table of notebook 01.
