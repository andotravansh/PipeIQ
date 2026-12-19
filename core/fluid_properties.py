"""Fluid-property models. Water properties use tabulated interpolation at 1 atm."""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from .validation import EngineeringInputError, validate_temperature_c, require_finite_positive


@dataclass(frozen=True)
class FluidProperties:
    name: str
    temperature_c: float
    density_kg_m3: float
    viscosity_pa_s: float
    source_note: str


# Representative water values at 1 atm, interpolated from an engineering fluid-property table.
# Values are intentionally tabulated instead of silently implying a high-precision IAPWS model.
_WATER_TABLE = np.array([
    [0, 1000.0, 1.788e-3],
    [10, 999.7, 1.307e-3],
    [20, 998.2, 1.003e-3],
    [30, 995.7, 0.799e-3],
    [40, 992.2, 0.657e-3],
    [50, 988.0, 0.548e-3],
    [60, 983.2, 0.467e-3],
    [70, 977.8, 0.405e-3],
    [80, 971.8, 0.355e-3],
    [90, 965.3, 0.316e-3],
    [100, 958.4, 0.283e-3],
], dtype=float)


def water_properties(temperature_c: float) -> FluidProperties:
    t = validate_temperature_c(temperature_c)
    rho = float(np.interp(t, _WATER_TABLE[:, 0], _WATER_TABLE[:, 1]))
    mu = float(np.interp(t, _WATER_TABLE[:, 0], _WATER_TABLE[:, 2]))
    return FluidProperties(
        name="Water", temperature_c=t, density_kg_m3=rho, viscosity_pa_s=mu,
        source_note="Linear interpolation of representative 1 atm water-property data (0-100 °C)."
    )


def custom_fluid_properties(name: str, temperature_c: float, density_kg_m3: float,
                            viscosity_pa_s: float) -> FluidProperties:
    t = float(temperature_c)
    if not np.isfinite(t):
        raise EngineeringInputError("Temperature must be finite.")
    rho = require_finite_positive("Density", density_kg_m3)
    mu = require_finite_positive("Dynamic viscosity", viscosity_pa_s)
    clean_name = str(name).strip() or "Custom liquid"
    return FluidProperties(clean_name, t, rho, mu, "User-entered constant properties; temperature dependence is not inferred.")


def get_fluid_properties(fluid_name: str, temperature_c: float,
                         density_kg_m3: float | None = None,
                         viscosity_pa_s: float | None = None) -> FluidProperties:
    if fluid_name.lower() == "water":
        return water_properties(temperature_c)
    if density_kg_m3 is None or viscosity_pa_s is None:
        raise EngineeringInputError("Custom liquids require user-supplied density and dynamic viscosity.")
    return custom_fluid_properties(fluid_name, temperature_c, density_kg_m3, viscosity_pa_s)
