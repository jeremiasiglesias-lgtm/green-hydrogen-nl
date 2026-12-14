# Portfolio Plan

*Updated 29 Nov 2026. One deep, finished project: **wind sizing for Dutch renewable hydrogen** (Version 2 of the hydrogen model). The bioprocess project is parked; revisit in Feb. Full design: `claude/v2_plan.md`.*

## Research question (D31 + D32)
**How much offshore wind should a Dutch alkaline electrolyser contract per MW of electrolyser to make certified renewable hydrogen at the lowest cost, and how does the answer change if the EU postpones hourly matching?**
1. **Optimum:** best wind-to-electrolyser ratio (0.5–4.0), surplus wind sold at the day-ahead price.
2. **Rules:** hourly vs hourly + low-price rule vs monthly matching; what a postponement is worth in €/kg (EU review under way in 2026).
3. **Robustness:** stability of the optimum and the P50–P90 cost range under uncertainty in costs, PPA price, wind yield and stack behaviour (Monte Carlo).
Part-load stack physics (efficiency curve, minimum load, hot standby) is the method underneath; shown as its own step in the cost waterfall.

**Industry-standard methods (D32):** H2A-style discounted cash flow (replaces CRF); AACE 18R-97 Class 4 capex range; AACE 41R-08 / 118R-21 Monte Carlo range estimating (triangular distributions, correlations, Latin hypercube, P10/P50/P90); HOMER-style enumeration for sizing; P50/P90 wind yield; EU Delegated Regulations 2023/1184 (matching) and 2023/1185 (GHG ≤ 3.38 kgCO2e/kg) for certification; Ulleberg (2003) stack model.
Originality is not a goal (Jeremías, 29 Nov); cite prior work (TU Delft 2025/2026, arXiv 2301.05310, Zeyen et al. 2024, robust-sizing studies) and compare against it.

## For Claude: how to start every new chat
1. Read this brief, `claude/v2_plan.md`, `claude/decision_log.md`, `claude/checks_and_limitations.md` and the code (GitHub repo is the source of truth; `code/` holds copies).
2. Work only on the **current task** unless I say otherwise.
3. Claude does sourcing and routine setup; I predict, write the core logic (stack physics, hourly loop) and check. Tests are written first as the specification.
4. Before ending: update the task table and list files changed since the last GitHub commit.

**Current task: upload Version 2 files and rerun notebook 03; then A2a (fill in `h2nl/stack.py` until `tests/test_stack.py` passes).**

## Targets
- Imperial MSc Advanced Chemical Engineering, general stream first, biotech second; start Oct 2028. Also process-systems stream, ETH, a technical-management master's.
- Ranking for admission: grades > research experience > letter and references > projects.

## Professional standard (every release)
- README: answer + key number first, key figure, what I did, results, validation, limitations, how to run (Colab badge, requirements.txt), sources, AI-use statement.
- Notebooks run top to bottom and import the model from GitHub; package `h2nl/` with type hints, docstrings and tests; data download script; Docs with decision log, checks and plan; units on every axis; consistent numbers; tagged release.
- Interview pack: 60-s pitch, 3-min walkthrough, 8 Q&A, 2 whiteboard derivations (part-load curve; DCF LCOH with surplus revenue), one "what went wrong" story (C12/C13).

## Tasks
Full scope (≈ 26 h) in one release on **3 Jan 2027**, before the January exams. Jeremías (29 Nov): time is not the constraint; he can spend more hours, so no scope cuts for time.

| # | Task | h | Target | Status |
|---|---|---|---|---|
| A1 | Capex scope, electricity tax, indirect costs | 4 | 29 Nov | **Done 28 Nov**: €10.07 → €10.18/kg |
| A1b | Code to GitHub; notebooks import the shared model | 1 | 28 Nov | **Done 28 Nov**, except rerunning notebook 03 |
| A2a | Stack physics: fill in `h2nl/stack.py` (5 functions) until the 6 tests pass. Claude: verify Ulleberg parameters | 2 | 3 Dec | To do |
| A2b | `data.py` (Claude); `rules.py` + `dispatch.py` hourly loop (Jeremías) with tests; Claude sources PPA price and real WACC | 5 | 8 Dec | To do |
| A3 | `economics.py`: DCF LCOH (test: equals CRF for constant costs) + `sizing.py` grid search over ratio × 3 rules | 5 | 13 Dec | To do |
| A3b | `uncertainty.py`: Latin hypercube + triangular sampling from `RANGES` (AACE Class 4 for capex), correlations, P10/P50/P90, optimum frequency; GHG check (DA 2023/1185) in `rules.py` | 4 | 18 Dec | To do |
| A4 | Physics vs flat comparison, cost waterfall, comparison with prior work and TNO | 3 | 22 Dec | To do |
| A5 | Release (tag v2.0): two-page summary, 2-panel chart (P50 + P10–P90 band), README, AI-use statement | 5 | 30 Dec | To do |
| A6 | Interview pack | 2 | 3 Jan | To do |
| Later | Multi-year weather (P90 wind), buffer tank, grid top-up | – | Feb–Apr | Optional |

**A1 challenges still open:** (1) why does the 5% hit only the capex line? (2) `lcoh_from(build_case(capex_per_kw=1681))` → €9.73; (3) why not add 20% EPC on top of the IEA capex?
**A2a prediction before coding:** at 25% load the system needs ~51.5 kWh/kg, so it makes about 26.5% of rated hydrogen, not 25%. Explain why.

## Outside the project (more important)
Grades; year-3 electives; student assistant in a TU/e research group (approach Feb; the finished model can be the door-opener); BEP; internship (decide on ASML); three references; English test and GMAT/GRE needs; programme list and deadlines by end Jan.

## Working method
Task loop: question → predict by hand → source (Claude) → tests → build (I write core logic) → check vs prediction and literature → write → challenges and mock questions, one commit per task with a meaningful message. Units explicit; code runs in Colab; no project work during exam periods.
Editing: `.py` files on github.com (press `.` for the browser editor); notebooks opened from GitHub in Colab and saved back with File → Save a copy in GitHub; data stays in Drive (`Colab Notebooks/h2_model/data/`).

## Reference numbers
- Version 1 base **€10.18/kg** (capex 2.60, electricity 4.75, grid 1.87, O&M 0.73, compression 0.23); capex range €9.73–10.64. TNO capex scenario €11.53. Grid optimum €7.54 (CF 0.9); low-price hours €19.36 (CF 0.14).
- Stack prototype (Ulleberg shape, calibrated): 54.6 kWh/kg at 100% load, 51.4 at 30% (best), 53.6 at 15%, 58.7 at 10%.
- AACE Class 4 (feasibility) estimate accuracy: −15 to −30% / +20 to +50%. RFNBO GHG threshold: 3.38 kgCO2e/kg H2.
- Repo: https://github.com/jeremiasiglesias-lgtm/green-hydrogen-nl. On GitHub since 28 Nov 20:23: A1 + A1b files.
- Not yet on GitHub: `h2nl/__init__.py`, `h2nl/stack.py`, `tests/test_stack.py`, `Docs/v2_plan.md`, `Docs/decision_log.md` (D31, D32), `README.md` (new question and methods); notebook 03 outputs (rerun).
