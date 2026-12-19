"""Constraint-based pipe material/diameter screening and lifecycle ranking."""
from __future__ import annotations
from dataclasses import dataclass
import math
import pandas as pd
from .hydraulic_calculations import calculate_hydraulics
from .fluid_properties import FluidProperties
from .validation import EngineeringInputError, require_finite_positive, validate_efficiency


@dataclass(frozen=True)
class OptimizationInputs:
    flow_rate_m3_s: float
    length_m: float
    fluid: FluidProperties
    max_pressure_drop_pa: float
    diameters_mm: list[float]
    materials: dict[str, dict]
    pump_efficiency: float = 0.70
    objective: str = "Balanced"
    operating_hours_per_year: float = 0.0
    electricity_tariff_per_kwh: float = 0.0
    evaluation_years: int = 10
    material_cost_per_m: dict[str, float] | None = None  # key: "Material|diameter_mm"; material-only fallback is supported


def optimize_pipes(inputs: OptimizationInputs) -> tuple[pd.DataFrame, dict]:
    q = require_finite_positive("Flow rate", inputs.flow_rate_m3_s, allow_zero=True)
    length = require_finite_positive("Pipe length", inputs.length_m)
    max_dp = require_finite_positive("Maximum permissible pressure drop", inputs.max_pressure_drop_pa)
    eta = validate_efficiency(inputs.pump_efficiency)
    operating_hours = require_finite_positive("Operating hours per year", inputs.operating_hours_per_year, allow_zero=True)
    tariff = require_finite_positive("Electricity tariff", inputs.electricity_tariff_per_kwh, allow_zero=True)
    if int(inputs.evaluation_years) < 1:
        raise EngineeringInputError("Evaluation period must be at least one year.")
    if not inputs.diameters_mm or not inputs.materials:
        raise EngineeringInputError("Select at least one candidate diameter and one pipe material.")
    costs = inputs.material_cost_per_m or {}
    for name, cost in costs.items():
        if float(cost) < 0 or not math.isfinite(float(cost)):
            raise EngineeringInputError(f"Material cost for {name} must be finite and non-negative.")
    if "lifecycle" in inputs.objective.lower() and (operating_hours <= 0 or tariff <= 0):
        raise EngineeringInputError("Lifecycle-cost ranking requires user-entered positive operating hours per year and electricity tariff.")
    records = []
    for material, details in inputs.materials.items():
        epsilon = float(details["roughness_m"])
        for diameter_mm in inputs.diameters_mm:
            d = require_finite_positive("Candidate diameter", diameter_mm) / 1000.0
            result = calculate_hydraulics(q, d, length, epsilon, inputs.fluid, eta)
            cost_key = f"{material}|{float(diameter_mm):g}"
            cost_per_m = costs.get(cost_key, costs.get(material))
            initial_cost = float(cost_per_m) * length if cost_per_m is not None and float(cost_per_m) > 0 else math.nan
            annual_energy_kwh = result.shaft_power_w / 1000.0 * operating_hours if operating_hours > 0 else math.nan
            annual_energy_cost = annual_energy_kwh * tariff if operating_hours > 0 and tariff > 0 else math.nan
            lifecycle_cost = (initial_cost + annual_energy_cost * int(inputs.evaluation_years)
                              if math.isfinite(initial_cost) and math.isfinite(annual_energy_cost) else math.nan)
            records.append({
                "Material": material, "Diameter (mm)": float(diameter_mm),
                "Velocity (m/s)": result.velocity_m_s, "Reynolds number": result.reynolds_number,
                "Flow regime": result.flow_regime, "Darcy f": result.friction_factor_darcy,
                "Pressure drop (kPa)": result.pressure_drop_pa / 1000.0,
                "Head loss (m)": result.head_loss_m, "Hydraulic power (W)": result.hydraulic_power_w,
                "Shaft power (W)": result.shaft_power_w, "Annual energy (kWh)": annual_energy_kwh,
                "Annual energy cost": annual_energy_cost, "Initial pipe cost": initial_cost,
                "Lifecycle cost": lifecycle_cost,
                "Feasible": result.pressure_drop_pa <= max_dp,
                "Roughness (mm)": epsilon * 1000.0,
            })
    frame = pd.DataFrame(records)
    feasible = frame[frame["Feasible"]].copy()
    if feasible.empty:
        return frame.sort_values("Pressure drop (kPa)"), {
            "status": "no_feasible", "message": "No candidate satisfies the maximum pressure-drop constraint."
        }

    objective = inputs.objective.lower()
    if "lifecycle" in objective:
        if feasible["Lifecycle cost"].isna().any():
            status = "missing_costs" if feasible["Initial pipe cost"].isna().all() else "incomplete_costs"
            message = ("Enter positive user-defined material cost per metre for each selected material, plus operating hours and electricity tariff, to rank lifecycle cost."
                       if status == "missing_costs" else
                       "Lifecycle-cost ranking is disabled because one or more feasible material/diameter candidates do not have complete cost assumptions. Enter costs for every selected material and rerun.")
            return frame.sort_values("Pressure drop (kPa)"), {"status": status, "message": message}
        sort_cols = ["Lifecycle cost", "Pressure drop (kPa)"]
        best = feasible.sort_values(sort_cols).iloc[0]
    elif "pumping" in objective:
        best = feasible.sort_values(["Shaft power (W)", "Pressure drop (kPa)"]).iloc[0]
    elif "pressure" in objective:
        best = feasible.sort_values(["Pressure drop (kPa)", "Shaft power (W)"]).iloc[0]
    else:
        metrics = ["Pressure drop (kPa)", "Shaft power (W)"]
        weights = [0.5, 0.5]
        if feasible["Lifecycle cost"].notna().all():
            metrics.append("Lifecycle cost")
            weights = [0.4, 0.4, 0.2]
        normalized = []
        for col in metrics:
            lo, hi = feasible[col].min(), feasible[col].max()
            normalized.append((feasible[col] - lo) / (hi - lo) if hi > lo else pd.Series(0.0, index=feasible.index))
        feasible["Balanced score"] = sum(w * series for w, series in zip(weights, normalized))
        best = feasible.sort_values("Balanced score").iloc[0]
    return frame.sort_values(["Feasible", "Pressure drop (kPa)"], ascending=[False, True]), {
        "status": "ok", "message": "Recommended from the feasible candidate set.", "best": best.to_dict(),
        "objective": inputs.objective,
    }
