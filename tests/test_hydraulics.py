import math
import pytest
from core.fluid_properties import water_properties, custom_fluid_properties
from core.hydraulic_calculations import calculate_hydraulics
from core.validation import EngineeringInputError


def test_area_and_velocity_from_continuity():
    fluid = water_properties(20)
    q = 10 / 60000  # 10 L/min
    d = 0.02
    result = calculate_hydraulics(q, d, 5.0, 1.5e-6, fluid, 0.70)
    assert result.area_m2 == pytest.approx(math.pi*d*d/4)
    assert result.velocity_m_s == pytest.approx(q/result.area_m2)
    assert result.reynolds_number > 0


def test_darcy_weisbach_head_relationship():
    result = calculate_hydraulics(10/60000, 0.02, 5, 1.5e-6, water_properties(20), 0.7)
    assert result.head_loss_m == pytest.approx(result.pressure_drop_pa/(result.density_kg_m3*9.80665))
    assert result.hydraulic_power_w == pytest.approx(result.pressure_drop_pa*result.flow_rate_m3_s)
    assert result.shaft_power_w == pytest.approx(result.hydraulic_power_w/0.7)


def test_zero_flow_has_zero_losses():
    result = calculate_hydraulics(0, 0.02, 5, 1.5e-6, water_properties(20), 0.7)
    assert result.velocity_m_s == 0
    assert result.reynolds_number == 0
    assert result.pressure_drop_pa == 0
    assert result.flow_regime == "No flow"


def test_invalid_diameter_raises():
    with pytest.raises(EngineeringInputError):
        calculate_hydraulics(1e-4, 0, 5, 1e-6, water_properties(20), 0.7)


def test_custom_liquid_property_validation():
    with pytest.raises(EngineeringInputError):
        custom_fluid_properties("Oil", 25, 850, 0)


def test_water_properties_interpolate_and_decrease_viscosity():
    cold = water_properties(10)
    warm = water_properties(40)
    assert cold.density_kg_m3 > warm.density_kg_m3
    assert cold.viscosity_pa_s > warm.viscosity_pa_s
