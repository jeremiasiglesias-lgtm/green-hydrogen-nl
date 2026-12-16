import numpy as np
import pytest
from h2nl import stack

def test_full_load():
    """At full load the plant produces the maximum hydrogen and draws the maximum power."""
    c = stack.load_curve()
    kwh_full = c["kwh_per_kg"][-1]
    load_full= c["load"][-1]
    h2_full= c["h2"][-1]
    assert kwh_full == pytest.approx(stack.STACK["system_kwh_per_kg_rated"], abs=0.01)
    assert load_full == pytest.approx(1, abs=0.01)
    assert h2_full == pytest.approx(1, abs=0.01)

def test_voltage_obeys_thermodynamics():
    """The voltage must increase with increasing current anf the the voltage has to stay above the thermodynamic minimum"""
    j = np.linspace(1e-4, stack.STACK["j_rated"], 500)
    V = stack.cell_voltage(j)
    assert np.all(V >= stack.V_REVERSIBLE )
    assert np.all(np.diff(V) > 0 )