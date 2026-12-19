import math
import pytest
from core.friction_factor import colebrook_white, darcy_friction_factor
from core.validation import EngineeringInputError


def test_laminar_darcy_factor_is_64_over_re():
    result = darcy_friction_factor(1000, 1e-4)
    assert result.darcy_friction_factor == pytest.approx(0.064)
    assert result.regime == "Laminar"


def test_transition_is_flagged_as_estimate():
    result = darcy_friction_factor(3000, 1e-4)
    assert result.regime == "Transitional"
    assert "estimate" in result.method.lower()
    assert "uncertain" in result.uncertainty_note.lower()


def test_colebrook_converges_and_satisfies_implicit_equation():
    re, rr = 100000.0, 0.0001
    f, converged, iterations = colebrook_white(re, rr)
    lhs = 1/math.sqrt(f)
    rhs = -2*math.log10(rr/3.7 + 2.51/(re*math.sqrt(f)))
    assert converged
    assert iterations < 200
    assert lhs == pytest.approx(rhs, rel=1e-9)


def test_turbulent_method_uses_colebrook():
    result = darcy_friction_factor(100000, 0.0001)
    assert result.regime == "Turbulent"
    assert result.method == "Iterative Colebrook-White"
    assert 0.01 < result.darcy_friction_factor < 0.1


def test_invalid_colebrook_domain_raises():
    with pytest.raises(EngineeringInputError):
        colebrook_white(2500, 0.0001)
