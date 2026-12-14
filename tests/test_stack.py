"""Tests for h2nl/stack.py. They describe what correct physics looks like.

Run in Colab (from the repository folder):
    !pip install -q pytest
    !python -m pytest -q tests/test_stack.py
All tests fail until the TODOs in stack.py are filled in; that is the point.
"""

import numpy as np
import pytest

from h2nl import stack as s

LHV_KWH_PER_KG = 33.33
DELTA_G_KWH_PER_KG = s.K_KWH_PER_KG_PER_V * s.V_REVERSIBLE   # 32.7 kWh/kg: thermodynamic minimum electrical energy


def test_constant_k():
    """Energy per kg at 1 V: 2F/M_H2 in kWh/kg. 1.48 V (thermoneutral) must give the HHV, 39.4 kWh/kg."""
    assert s.K_KWH_PER_KG_PER_V == pytest.approx(26.59, abs=0.01)
    assert s.K_KWH_PER_KG_PER_V * 1.481 == pytest.approx(39.4, abs=0.1)


def test_faraday_efficiency_shape():
    """Close to f2 at high current density, falling towards zero at very low current density."""
    assert s.faraday_efficiency(0.6) == pytest.approx(0.959, abs=0.002)
    assert s.faraday_efficiency(0.01) < s.faraday_efficiency(0.1) < s.faraday_efficiency(0.6) <= s.STACK["f2"]


def test_calibration_at_rated_load():
    """The stack needs exactly the sourced 51 kWh/kg at rated current density."""
    j = s.STACK["j_rated"]
    e_stack = s.K_KWH_PER_KG_PER_V * s.cell_voltage(j) / s.faraday_efficiency(j)
    assert e_stack == pytest.approx(s.STACK["stack_kwh_per_kg_rated"], abs=1e-6)
    assert s.ohmic_coefficient() == pytest.approx(0.27, abs=0.01)


def test_voltage_never_below_reversible():
    """Thermodynamics: a cell can never split water below the reversible voltage."""
    j = np.linspace(1e-4, s.STACK["j_rated"], 500)
    assert np.all(s.cell_voltage(j) >= s.V_REVERSIBLE)
    assert np.all(np.diff(s.cell_voltage(j)) > 0)          # voltage rises with current density


def test_load_curve_endpoints_and_sweet_spot():
    """Full load gives the sourced 54.6 kWh/kg; the best efficiency is at part load (about 25-40%)."""
    c = s.load_curve()
    assert c["load"][-1] == pytest.approx(1.0, abs=1e-6)
    assert c["h2"][-1] == pytest.approx(1.0, abs=1e-6)
    assert c["kwh_per_kg"][-1] == pytest.approx(54.6, abs=0.01)
    best_load = c["load"][np.argmin(c["kwh_per_kg"])]
    assert 0.25 <= best_load <= 0.40
    assert np.all(c["kwh_per_kg"] > DELTA_G_KWH_PER_KG)     # never beats thermodynamics
    assert np.all(c["kwh_per_kg"] > LHV_KWH_PER_KG)


def test_h2_output_rules():
    """Cap at rated, standby below minimum load, sensible output in between."""
    rated = 100.0                                            # MW
    power = np.array([0.0, 10.0, 25.0, 100.0, 150.0])       # MW available in five hours
    kg, drawn = s.h2_output_kg(power, rated)
    rated_kg_per_h = rated * 1000 / 54.6
    assert kg[0] == 0 and kg[1] == 0                         # 0% and 10% load: below minimum load
    assert kg[3] == pytest.approx(rated_kg_per_h, rel=1e-3)  # full load
    assert kg[4] == pytest.approx(rated_kg_per_h, rel=1e-3)  # above rated: capped
    assert drawn[4] == pytest.approx(rated, rel=1e-6)
    assert 0 < kg[2] < rated_kg_per_h * 0.30                 # 25% load: some hydrogen, a bit more than 25% thanks to part-load efficiency
    assert kg[2] > rated_kg_per_h * 0.25
