"""Input validation helpers for PipeIQ."""
from __future__ import annotations
import math


class EngineeringInputError(ValueError):
    """Raised when an engineering input is outside the supported domain."""


def require_finite_positive(name: str, value: float, *, allow_zero: bool = False) -> float:
    try:
        number = float(value)
    except (TypeError, ValueError) as exc:
        raise EngineeringInputError(f"{name} must be a numeric value.") from exc
    if not math.isfinite(number):
        raise EngineeringInputError(f"{name} must be finite.")
    if number < 0 or (number == 0 and not allow_zero):
        qualifier = "non-negative" if allow_zero else "greater than zero"
        raise EngineeringInputError(f"{name} must be {qualifier}.")
    return number


def validate_efficiency(efficiency: float) -> float:
    value = require_finite_positive("Pump efficiency", efficiency)
    if value > 1:
        raise EngineeringInputError("Pump efficiency must be greater than 0 and no greater than 1.")
    return value


def validate_temperature_c(temp_c: float, min_c: float = 0.0, max_c: float = 100.0) -> float:
    value = float(temp_c)
    if not math.isfinite(value) or not min_c <= value <= max_c:
        raise EngineeringInputError(f"Temperature must be between {min_c:g} and {max_c:g} °C.")
    return value
