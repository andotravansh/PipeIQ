"""Steady, incompressible, 1-D Darcy-Weisbach hydraulic calculations."""
from __future__ import annotations
from dataclasses import asdict, dataclass
import math
from .fluid_properties import FluidProperties
from .friction_factor import darcy_friction_factor
from .validation import EngineeringInputError, require_finite_positive, validate_efficiency

GRAVITY_M_S2 = 9.80665


@dataclass(frozen=True)
class HydraulicResult:
    flow_rate_m3_s: float
    diameter_m: float
    area_m2: float
    velocity_m_s: float
    density_kg_m3: float
    viscosity_pa_s: float
    reynolds_number: float
    relative_roughness: float
    absolute_roughness_m: float
    friction_factor_darcy: float
    flow_regime: str
    friction_method: str
    friction_converged: bool
    pressure_drop_pa: float
    head_loss_m: float
    hydraulic_power_w: float
    shaft_power_w: float
    pump_efficiency: float
    uncertainty_note: str

    def to_dict(self) -> dict:
        return asdict(self)


def calculate_hydraulics(flow_rate_m3_s: float, diameter_m: float, length_m: float,
                         roughness_m: float, fluid: FluidProperties,
                         pump_efficiency: float = 0.70) -> HydraulicResult:
    q = require_finite_positive("Volumetric flow rate", flow_rate_m3_s, allow_zero=True)
    d = require_finite_positive("Internal diameter", diameter_m)
    length = require_finite_positive("Pipe length", length_m)
    epsilon = require_finite_positive("Absolute roughness", roughness_m, allow_zero=True)
    eta = validate_efficiency(pump_efficiency)
    rho = require_finite_positive("Fluid density", fluid.density_kg_m3)
    mu = require_finite_positive("Dynamic viscosity", fluid.viscosity_pa_s)
    area = math.pi * d * d / 4.0
    velocity = q / area
    re = rho * velocity * d / mu
    relative_roughness = epsilon / d
    friction = darcy_friction_factor(re, relative_roughness)
    pressure_drop = friction.darcy_friction_factor * (length / d) * (rho * velocity * velocity / 2.0)
    head_loss = pressure_drop / (rho * GRAVITY_M_S2)
    hydraulic_power = pressure_drop * q
    shaft_power = hydraulic_power / eta
    uncertainty = friction.uncertainty_note
    if q == 0:
        uncertainty = "Zero-flow case: Reynolds number and pressure loss are zero; friction factor is not applicable."
    return HydraulicResult(
        flow_rate_m3_s=q, diameter_m=d, area_m2=area, velocity_m_s=velocity,
        density_kg_m3=rho, viscosity_pa_s=mu, reynolds_number=re,
        relative_roughness=relative_roughness, absolute_roughness_m=epsilon,
        friction_factor_darcy=friction.darcy_friction_factor, flow_regime=friction.regime,
        friction_method=friction.method, friction_converged=friction.converged,
        pressure_drop_pa=pressure_drop, head_loss_m=head_loss,
        hydraulic_power_w=hydraulic_power, shaft_power_w=shaft_power,
        pump_efficiency=eta, uncertainty_note=uncertainty,
    )
