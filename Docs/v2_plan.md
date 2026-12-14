# Version 2 plan: wind sizing under EU renewable-hydrogen rules

*Decided 28–29 Nov 2026 (decision log D31, D32). Built on a plan from another AI, with its errors fixed; robustness added; every step uses an established industry or engineering method.*

## Research question
**How much offshore wind should a Dutch alkaline electrolyser contract per MW of electrolyser to make certified renewable hydrogen at the lowest cost, and how does the answer change if the EU postpones hourly matching?**

1. **Optimum:** which wind-to-electrolyser ratio (0.5–4.0 MW of wind per MW of electrolyser) gives the lowest cost per kg of certified hydrogen, with surplus wind sold on the day-ahead market?
2. **Rules:** how do cost and optimum shift between hourly matching (current law from 2030), hourly matching plus the EU low-price-hour rule, and monthly matching (if the Commission's 2026 review postpones hourly matching)? In €/kg, what is a postponement worth?
3. **Robustness:** how stable is the optimum, and how large is the P50–P90 cost spread, under uncertainty in costs, PPA price, wind yield and stack behaviour (minimum load, standby), tested by Monte Carlo simulation?

The part-load stack physics (minimum load, hot standby, efficiency curve) is the method underneath all three questions, and its effect is shown as a separate step in the cost waterfall.

Prior work to cite and compare against: TU Delft MSc theses on sizing wind-powered alkaline electrolysers (Frima, 2025) and on wind/solar/battery sizing for a 200 MW electrolyser in De Koog (van Doorn, 2026); arXiv 2301.05310 (when is a detailed electrolyser model necessary?); hourly vs monthly matching (Zeyen et al. 2024; EWI 2025); robust and risk-averse electrolyser sizing (e.g. Comillas, "Risk-averse electrolyser sizing in industrial parks"; Palmer et al., "Hedging Hydrogen", arXiv 2407.21574).

## Industry-standard methods
| Part | Method | Standard / reference | How it is applied here |
|---|---|---|---|
| Cost of hydrogen | Discounted cash flow (year by year), levelised cost = present value of costs ÷ present value of kg | US DOE H2A Production Model; IEA Global Hydrogen Review LCOH | Replaces the constant-annuity (CRF) shortcut of Version 1. Real terms (€2025), real WACC; stack replacements in the year they happen. Version 1's CRF result is the check: with constant costs both must agree |
| Capital cost range | Cost estimate classification | AACE International RP 18R-97 (process industries): Class 4 feasibility estimate, −15 to −30% / +20 to +50% | Capex distribution is skewed upwards (overruns are more likely than savings), not symmetric |
| Uncertainty | Range estimating with Monte Carlo simulation: 3-point (triangular or PERT) distributions, correlations, P10/P50/P90 | AACE RP 41R-08 and 118R-21 | Triangular distributions from the sourced (low, base, high) values in `RANGES`; correlated inputs (gas, power and ETS prices) sampled together; Latin hypercube sampling, N = 10,000, convergence check; report P50, P90 and how often each ratio is optimal |
| Sizing | Enumeration of a capacity search space, then sensitivity analysis | HOMER Pro (industry tool for hybrid energy systems) uses this approach | Grid search over the wind ratio for each rule. HOMER models the electrolyser at constant efficiency; this model adds part-load physics |
| Wind yield | P50/P90 annual energy production | Wind project finance practice (energy yield assessment; IEC 61400-15 framework) | Dispatch and LCOH run on three real years (2023, 2024, 2025) of offshore wind and prices (D33, 14 Dec); spread of the optimum across years reported alongside the Monte Carlo |
| Renewable certification | Temporal, geographic and additionality rules; GHG intensity per batch | EU Delegated Regulations 2023/1184 (rules) and 2023/1185 (GHG methodology): ≥70% savings vs 94 gCO2e/MJ = 3.38 kgCO2e/kg H2 | Hydrogen counts as certified only if it meets the matching rule AND stays below 3.38 kgCO2e/kg (grid power for standby and compression included) |
| Stack physics | Semi-empirical polarisation curve and Faraday efficiency | Ulleberg (2003) alkaline electrolyser model, widely used; calibrated to manufacturer/DOE efficiency data | As in `h2nl/stack.py` |
| Software | Tested Python package | pytest, type hints, docstrings | Tests written first as the specification |

## Fixes to the original plan
| Original | Problem | Fix |
|---|---|---|
| "Dedicated offshore wind" with hourly matching | A direct-line plant is not subject to grid matching rules; matching applies to grid-connected PPAs | Grid-connected electrolyser with an offshore-wind PPA (pay-as-produced); surplus sold at the day-ahead price |
| Low-price exemption "≤ €20/MWh" | The rule is max(€20, 0.36 × ETS price) = €26.64/MWh in 2025 (same error as C5) | Use `rfnbo_price_threshold()` from h2_model.py |
| Voltage efficiency "peaks at 25–40% load due to lower ohmic overpotentials" | Voltage efficiency improves steadily as load falls; the system peak comes from Faraday losses and fixed balance-of-plant power at low load | Model all three effects (stack.py); prototype peak at ~30% load, 51.4 kWh/kg |
| Minimum load 15% | Optimistic; literature 15–20%, industry range 10–40% | Base 20%, range 10–40% in the Monte Carlo |
| 0–200 MWh Li-ion battery "to smooth wind lulls" | 200 MWh = 2 h at 100 MW, while wind lulls last days; a Dutch study found batteries not cost-optimal | Dropped from the main grid search |
| Oversizing range 1.0–2.5 | With surplus sold, the optimum may lie outside it | 0.5–4.0 in steps of 0.1 |
| No surplus revenue | The optimum depends on what surplus wind earns | Surplus × day-ahead price as revenue |
| Price-forecasting idea (idea 8) | Day-ahead prices are known before operation; less chemical engineering | Not pursued; perfect day-ahead knowledge stays a stated limitation |

## Formulation
**Stack physics** (stack.py, Ulleberg 2003 model at 80 °C):
- Cell voltage: V(j) = V_rev + r·j + s·log10(t·j + 1), with j in A/cm²
- Faraday efficiency: η_F(j) = f2·(1000 j)² / (f1 + (1000 j)²)
- Stack energy per kg: e(j) = K·V(j)/η_F(j), with K = 2F/(M_H2·3.6×10⁶) = 26.59 kWh/kg per volt
- Calibration: r is set so the stack needs 51 kWh/kg at rated j (US DOE 2022). The balance of plant (fixed 2% of rated plus a proportional part) is set so the system needs 54.6 kWh/kg at full load (the same value as Version 1).
- Prototype: 54.6 kWh/kg at 100% load, 51.4 at 30%, 53.6 at 15%, 58.7 at 10%.

**Operating rule each hour** (dispatch.py), with W(h) the PPA wind power in MW and P the electrolyser rating in MW:
1. Usable green power: hourly rule → W(h), plus grid power if price(h) ≤ threshold; monthly rule → any power, as long as the month's total use ≤ the month's wind production.
2. If usable power ≥ min_load × P: run at min(usable power, P) and make hydrogen from the load curve.
3. Otherwise hot standby: 0 kg, draw standby_share × P (bought from the grid at the day-ahead price if needed).
4. Surplus wind (W − power used) is sold at the day-ahead price.

**Cost of certified hydrogen** (economics.py, discounted cash flow):
LCOH = Σ_y C_y/(1+i)^y ÷ Σ_y H_y/(1+i)^y, where i = real WACC, H_y = certified kg in year y, and C_y = capex (year 0, incl. 5% owner's costs) + O&M + stack replacements (in the year the running hours reach the stack life) + grid tariff + water + compression + PPA payments − surplus revenue + grid purchases.
Check: with constant yearly costs and no replacements, this equals Version 1's CRF formula exactly.

**Monte Carlo** (uncertainty.py):
- Dispatch depends only on the wind ratio, the rule, the stack parameters and the weather. So dispatch runs once per (ratio, rule, stack case) and is stored.
- The 10,000 cost samples are then pure arithmetic on stored results, which takes seconds.
- Stack uncertainty (minimum load 10–40%, standby 1–5%) uses a small set of extra dispatch runs.

## Code structure
```
h2_model.py          existing: sourced cost inputs, ranges, flat LCOH (Version 1; kept as the reference)
h2nl/
  stack.py           faraday_efficiency(j), ohmic_coefficient(), cell_voltage(j), load_curve(), h2_output_kg(power_mw, rated_mw)
  rules.py           green_power_hourly(wind_mw, price, threshold) -> np.ndarray; monthly_limit_ok(use_mw, wind_mw, months) -> bool;
                     ghg_intensity(grid_mwh, grid_factor, kg) -> float   (DA 2023/1185 check, 3.38 kgCO2e/kg)
  dispatch.py        @dataclass DispatchResult(h2_kg, power_used_mw, surplus_mw, grid_bought_mw, running_hours)
                     dispatch_year(wind_mw, price, rated_mw, rule, stack_params) -> DispatchResult   <- the hourly loop (Jeremías writes)
  economics.py       cash_flows(case, result, wind_contract_mw, ppa_price, price) -> pandas.DataFrame (one row per year)
                     lcoh_dcf(cash_flows, real_wacc) -> float
  sizing.py          grid_search(ratios, rules) -> pandas.DataFrame
  uncertainty.py     sample_inputs(ranges, n, correlations, seed) -> pandas.DataFrame   (Latin hypercube, triangular)
                     monte_carlo(stored_dispatch, samples) -> pandas.DataFrame; summarise(results) -> P10/P50/P90, optimum frequency
  data.py            load_prices_2025(), load_offshore_cf_2025() -> np.ndarray (8,760 values)
tests/
  test_stack.py      written: 6 tests
  test_dispatch.py   next: energy balance every hour, no green use above wind, standby below minimum load
  test_economics.py  DCF equals CRF for constant costs; replacement timing
  test_uncertainty.py samples stay inside ranges; fixed seed reproduces results; P50 of a symmetric input ≈ base
notebooks/
  04_wind_sizing.ipynb   results, 2-panel chart, Monte Carlo distributions
```
Design choices: one module per kind of knowledge (physics, law, operation, money, risk), so each can be tested and swapped alone. Physics as a lookup table plus `np.interp`, so no equation is solved 8,760 times. Dispatch separated from economics, so Monte Carlo over costs needs no new simulations. Grid search rather than a solver, so every number can be traced by hand.

**Key chart:**
- Panel A: cost per kg (P50 line, P10–P90 band) against the wind ratio, one colour per rule, with the optimum marked.
- Panel B: cost waterfall from Version 1 (€10.18/kg, flat price) through part-load physics, wind-following operation, surplus revenue and the matching rule, to the P50 certified cost.

## Self-audit
| Check | Result |
|---|---|
| Thermodynamics | V(j) ≥ 1.229 V for every j (prototype minimum 1.232 V), so e ≥ 32.7 kWh/kg (ΔG limit); prototype minimum e_stack 44.3, system 51.4 kWh/kg; K × 1.481 V = 39.4 kWh/kg = HHV. Simplification: V_rev at 25 °C (1.229 V) instead of ~1.18 V at 80 °C; only shifts the calibrated r. |
| Units | j in A/cm², f1 in mA²/cm⁴, r in Ω·cm², power in MW, energy per kg in kWh/kg, hydrogen in kg/h, money in real €2025. |
| Rules | Hourly: green use ≤ wind in the same hour, plus grid only at ≤ max(€20, 0.36 × ETS). Monthly: total use ≤ total wind per calendar month. GHG intensity ≤ 3.38 kgCO2e/kg. Additionality and bidding zone assumed met by a new Dutch offshore PPA [ASSUMPTION]. |
| Economics | DCF reproduces Version 1's CRF result for constant costs (test). Real WACC replaces the nominal 8% (fixes the D3 limitation). |
| Monte Carlo | Fixed random seed; convergence check (P50 and P90 change < 1% from N = 5,000 to 10,000); correlated inputs sampled together; distributions stated as assumptions. |
| Complexity | No solvers; NumPy arrays, one explicit hourly loop, grid search, sampling. |
| Open items | Verify Ulleberg parameters; source PPA price, real WACC and inter-annual wind σ; decide correlations. |
