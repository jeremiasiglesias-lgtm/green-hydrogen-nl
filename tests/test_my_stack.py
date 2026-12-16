import numpy as np
import pytest
from h2nl import stack

LHV_KWH_PER_KG = 33.33 # kWh/kg, energy stored in 1 kg H2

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

def test_sweet_spot_and_energy_floor():
    """The sweet spot between voltage losses, faradaic efficiency and pump sweet spots should be within this range and the minimum energy checks that the energy used is minimum the enrgy of 1kg of hydrogen"""
    c = stack.load_curve()
    i = np.argmin(c["kwh_per_kg"])  
    best_load = c["load"][i]   
    assert 0.25 <= best_load <= 0.40
    assert np.all(c["kwh_per_kg"] > LHV_KWH_PER_KG)  

def test_faraday_efficiency_shape():
    """The faradaic efficiency should be close to its ceiling at full load, it can never exceed this ceiling and should also increase with increasing current"""
    jr = stack.STACK["j_rated"]
    low = 0.02 * jr       
    mid = 0.2 * jr
    eta_low = stack.faraday_efficiency(low)
    eta_mid = stack.faraday_efficiency(mid) 
    eta_full = stack.faraday_efficiency(jr)
    assert eta_full == pytest.approx(stack.STACK["f2"], abs=0.01)        
    assert eta_low < eta_mid < eta_full <= stack.STACK["f2"]

def test_operating_rules():
    """Below the 0.2 load the plant is in standby mode so production should be 0, at a given partial load the hydrogen production fraction is higher than the power drawn, and at higher powers than rated, the plant is still capped at the full load hydrogen production"""
    rated = 100.0                                         # MW
    power = np.array([0.0, 10.0, 25.0, 100.0, 150.0])     # MW available each hour
    kg, drawn = stack.h2_output_kg(power, rated)
    full_kg = rated * 1000 / stack.STACK["system_kwh_per_kg_rated"]
    assert kg[0] == kg[1 ] == 0
    assert kg[3] == kg[4] == pytest.approx(full_kg, rel=1e-3)
    assert 0.25 * full_kg < kg[2] < 0.30 * full_kg
    assert drawn[4] == pytest.approx(rated)