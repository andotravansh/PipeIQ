"""Darcy friction-factor correlations for circular, fully developed pipe flow."""
from __future__ import annotations
from dataclasses import dataclass
import math
from .validation import EngineeringInputError, require_finite_positive


@dataclass(frozen=True)
class FrictionResult:
    darcy_friction_factor: float
    regime: str
    method: str
    converged: bool
    uncertainty_note: str = ""


def colebrook_white(reynolds: float, relative_roughness: float,
                    tolerance: float = 1e-12, max_iterations: int = 200) -> tuple[float, bool, int]:
    """Solve Colebrook-White for Darcy f by damped fixed-point iteration.

    Valid for turbulent flow (PipeIQ calls it for Re >= 4000). Relative roughness is epsilon/D.
    """
    re = require_finite_positive("Reynolds number", reynolds)
    rr = float(relative_roughness)
    if not math.isfinite(rr) or rr < 0:
        raise EngineeringInputError("Relative roughness must be finite and non-negative.")
    if re < 4000:
        raise EngineeringInputError("Colebrook-White is applied here only for Re >= 4000.")
    if rr > 0.05:
        raise EngineeringInputError("Relative roughness above 0.05 is outside this solver's supported range.")
    # Haaland approximation is a stable initial estimate for the iterative solution.
    inv_sqrt = -1.8 * math.log10((rr / 3.7) ** 1.11 + 6.9 / re)
    f = 1.0 / (inv_sqrt * inv_sqrt)
    for iteration in range(1, max_iterations + 1):
        rhs = -2.0 * math.log10(rr / 3.7 + 2.51 / (re * math.sqrt(f)))
        updated = 1.0 / (rhs * rhs)
        damped = 0.5 * f + 0.5 * updated
        if abs(damped - f) <= tolerance * max(1.0, abs(f)):
            return float(damped), True, iteration
        f = damped
    return float(f), False, max_iterations


def darcy_friction_factor(reynolds: float, relative_roughness: float) -> FrictionResult:
    re = float(reynolds)
    rr = float(relative_roughness)
    if not math.isfinite(re) or re < 0:
        raise EngineeringInputError("Reynolds number must be finite and non-negative.")
    if not math.isfinite(rr) or rr < 0:
        raise EngineeringInputError("Relative roughness must be finite and non-negative.")
    if re == 0:
        return FrictionResult(0.0, "No flow", "Not applicable at zero flow", True)
    if re < 2300:
        return FrictionResult(64.0 / re, "Laminar", "Analytical: 64/Re", True)
    if re < 4000:
        # The transition band is unstable; this is a straight-line engineering estimate
        # between the laminar endpoint and the turbulent Colebrook endpoint.
        f_lam_end = 64.0 / 2300.0
        f_turb_end, converged, _ = colebrook_white(4000.0, rr)
        fraction = (re - 2300.0) / (4000.0 - 2300.0)
        estimate = f_lam_end + fraction * (f_turb_end - f_lam_end)
        return FrictionResult(
            float(estimate), "Transitional", "Linear endpoint interpolation (estimate)", converged,
            "Flow is inherently unstable in this band; friction factor and pressure loss are uncertain."
        )
    factor, converged, _ = colebrook_white(re, rr)
    return FrictionResult(factor, "Turbulent", "Iterative Colebrook-White", converged)
