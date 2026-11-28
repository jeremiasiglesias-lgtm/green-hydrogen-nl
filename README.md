# Green hydrogen for a Dutch factory: what does a steady supply cost?

**Research question:** What is the lowest cost of supplying a Dutch factory with a constant 1 tonne per hour of certified renewable hydrogen, and what size of wind contract, electrolyser and hydrogen storage achieves it?

1. **Design:** which combination of offshore-wind contract (MW), electrolyser (MW) and storage (t H2) gives the lowest cost per delivered kg?
2. **Rules:** how much do cost and storage rise when the EU matching rule tightens from monthly to hourly in 2030?
3. **So what:** how far is that cost above grey hydrogen plus the CO2 price, and which input closes most of the gap?

A techno-economic model in Python, built by Jeremías Iglesias González (BSc Chemical Engineering and Chemistry, TU/e).

## Status (28 November 2026)
- ✅ Core cost model with sourced inputs (100 MW alkaline electrolyser, NL 2025): **€10.18/kg** at a flat power price of €87/MWh
- ✅ Sensitivity analysis with sourced ranges: efficiency, financing cost and power price each move the cost by about €1/kg
- ✅ Hourly operation on 2025 Dutch day-ahead prices: grid hydrogen at its cost optimum **€7.54/kg** (runs 90% of hours, not certified green); running only in EU low-price hours **€19.36/kg**
- 🔧 In progress: steady supply to a factory with an offshore-wind contract and hydrogen storage (questions 1–2)
- ⏭ Next: comparison with grey hydrogen + CO2 price (question 3); benchmark against TNO (2024)

## Structure
- `h2_model.py`: the shared model: project / technology / country inputs with sources, sourced ranges, cost of hydrogen, EU rules, emissions, and checks that run on import
- `notebooks/`: one notebook per milestone, all importing `h2_model.py`
  - `01_core_model.ipynb`: cost of hydrogen and the assumptions table with all sources
  - `02_sensitivity.ipynb`: power price chart, tornado charts, plant size, IEA vs TNO capex, stress tests
  - `03_hourly_prices.ipynb`: 2025 hourly prices, best running hours, EU low-price rule, wind profiles
- `Docs/decision_log.md`: every modelling choice, why, and what would change it; version history
- `Docs/checks_and_limitations.md`: validation checks, errors caught and fixed, known limitations

## How to run
Open a notebook in Google Colab with the badge at its top. The first cell downloads this repository, so every notebook uses the current `h2_model.py`. Notebooks 01 and 02 need nothing else. Notebook 03 downloads 2025 data from the ENTSO-E Transparency Platform (free API key, stored as the Colab secret `ElectricityPricesAPI`) and caches it in Google Drive; data files are not stored in the repository.

## Main sources
IEA Global Hydrogen Review 2026 (electrolyser capex); ENTSO-E Transparency Platform (2025 prices and generation); TNO (2024) Dutch electrolysis cost study; TenneT (grid tariffs); EU Delegated Regulation 2023/1184 (renewable hydrogen rules). Full list with links in the assumptions table of notebook 01.
