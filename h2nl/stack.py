"""Part-load physics of an alkaline electrolyser.

Why this module exists
----------------------
Version 1 assumed every kg of hydrogen needs 54.6 kWh, at any load. A real stack
behaves differently at part load, which matters when it follows the wind:
  * Lower current density -> lower cell voltage -> LESS energy per kg (better).
  * Lower current density -> more of the current is lost (gas crossover, stray
    currents) -> lower Faraday efficiency -> MORE energy per kg (worse).
  * Pumps, cooling and controls draw roughly fixed power -> spread over less
    hydrogen at low load (worse).
  * Below a minimum load the hydrogen-in-oxygen level gets unsafe, so the plant
    must drop to hot standby: no hydrogen, but it still draws standby power.

Model (Ulleberg 2003, at a fixed stack temperature of 80 C)
-----------------------------------------------------------
  cell voltage       V(j)   = V_rev + r*j + s*log10(t*j + 1)                [V]
  Faraday efficiency eta(j) = f2 * (1000*j)**2 / (f1 + (1000*j)**2)         [-]
  stack energy       e(j)   = K * V(j) / eta(j),   K = 2F / (M_H2 * 3.6e6)   [kWh/kg]
with j the current density in A/cm2 and K = 26.59 kWh/kg per volt.
The ohmic term r is calibrated so the stack needs 51 kWh/kg at rated load
(US DOE 2022 status), and the balance of plant so the full system needs
54.6 kWh/kg at rated load (the sourced value already used in h2_model.py).

Status of parameters: [SOURCED] or [TO VERIFY] in STACK below.
Fill in the functions marked TODO yourself; tests/test_stack.py checks them.
"""

from __future__ import annotations

import numpy as np

# Physical constants
FARADAY = 96_485.0            # C/mol
M_H2 = 2.016e-3               # kg/mol
K_KWH_PER_KG_PER_V = 2 * FARADAY / M_H2 / 3.6e6   # 26.59 kWh/kg per volt: energy per kg at 1 V
V_REVERSIBLE = 1.229          # V at 25 C [SOURCED: thermodynamics]; at 80 C it is ~1.18 V (simplification, see audit)

STACK = {
    "temperature_c": 80.0,            # C, typical alkaline operating point [SOURCED: range 70-90 C, IRENA/review table]
    "j_rated": 0.6,                   # A/cm2 at full load [SOURCED: Fraunhofer ISE / CATF 2021, AEL 2020]
    "s": 0.185,                       # V, activation (Tafel-type) coefficient [TO VERIFY: Ulleberg 2003, Table 1]
    "t": 437.4,                       # cm2/A at 80 C, from t1 + t2/T + t3/T^2 [TO VERIFY: Ulleberg 2003, Table 1]
    "f1": 250.0,                      # mA2/cm4 at 80 C, Faraday efficiency shape [TO VERIFY: Ulleberg 2003]
    "f2": 0.96,                       # -, Faraday efficiency at high current density [TO VERIFY: Ulleberg 2003]
    "stack_kwh_per_kg_rated": 51.0,   # kWh/kg, stack only, at rated load [SOURCED: US DOE 2022 status]
    "system_kwh_per_kg_rated": 54.6,  # kWh/kg, whole system, at rated load [SOURCED: BNEF, as in h2_model.py]
    "bop_fixed_share": 0.02,          # share of rated power drawn whatever the load [ASSUMPTION - VERIFY]
    "min_load": 0.20,                 # share of rated power; below this -> standby [SOURCED: 15-20% (arXiv 2301.05310); range 0.10-0.40]
    "standby_share": 0.02,            # share of rated power drawn in hot standby [SOURCED: literature range 1-5% (arXiv 2301.05310)]
}


def faraday_efficiency(j: np.ndarray | float, p: dict = STACK) -> np.ndarray | float:
    """Share of the current that actually makes hydrogen, at current density j (A/cm2).

    TODO: implement eta(j) = f2 * (1000*j)**2 / (f1 + (1000*j)**2).
    The factor 1000 converts A/cm2 to mA/cm2, the unit f1 is given in.
    """
    raise NotImplementedError


def ohmic_coefficient(p: dict = STACK) -> float:
    """Ohmic term r (ohm cm2), calibrated so the stack needs stack_kwh_per_kg_rated at j_rated.

    TODO: rearrange e(j_rated) = K * V(j_rated) / eta(j_rated) for r:
        V_needed = stack_kwh_per_kg_rated * eta(j_rated) / K
        r = (V_needed - V_rev - s*log10(t*j_rated + 1)) / j_rated
    Expected result: about 0.27 ohm cm2.
    """
    raise NotImplementedError


def cell_voltage(j: np.ndarray | float, p: dict = STACK) -> np.ndarray | float:
    """Cell voltage (V) at current density j (A/cm2): V_rev + r*j + s*log10(t*j + 1).

    TODO: implement, using ohmic_coefficient(p) for r.
    """
    raise NotImplementedError


def load_curve(p: dict = STACK, points: int = 2000) -> dict[str, np.ndarray]:
    """Lookup table from electrical load to hydrogen output, for the whole system.

    Returns a dictionary of arrays, all as fractions of the rated (full-load) values:
        "load":   total electrical power drawn / rated power        (0 ... 1)
        "h2":     hydrogen output / hydrogen output at rated load   (0 ... 1)
        "kwh_per_kg": system energy per kg at that load             (kWh/kg)

    Why a lookup table: power is the input we know each hour (from the wind),
    but the physics is written in terms of current density j. Computing the curve
    once over a grid of j values and interpolating (np.interp) avoids solving an
    equation 8,760 times, and every step stays visible.

    TODO (in this order):
      1. j = np.linspace(small number, j_rated, points)
      2. stack power share  = j*V(j) / (j_rated*V(j_rated))
         hydrogen share     = j*eta(j) / (j_rated*eta(j_rated))
      3. balance of plant: a fixed part (bop_fixed_share of rated power) plus a part
         proportional to stack power, sized so the system needs system_kwh_per_kg_rated
         at full load. Total load share = (1 - bop_fixed_share) * stack power share + bop_fixed_share
      4. kwh_per_kg = system_kwh_per_kg_rated * load / hydrogen share
    """
    raise NotImplementedError


def h2_output_kg(power_mw: np.ndarray, rated_mw: float, p: dict = STACK) -> tuple[np.ndarray, np.ndarray]:
    """Hydrogen made (kg/h) and power actually drawn (MW) for each hour.

    Rules:
      * power above rated is capped at rated (the rest is surplus, handled in dispatch);
      * below min_load the plant goes to hot standby: 0 kg, draws standby_share * rated
        (if that much power is available; otherwise it is bought or the plant is off,
        a choice made in dispatch.py);
      * in between: hydrogen from the load curve, via np.interp.

    TODO: implement with np.interp and np.where (no Python loop needed here).
    Rated hydrogen output (kg/h) = rated_mw * 1000 / system_kwh_per_kg_rated.
    """
    raise NotImplementedError
