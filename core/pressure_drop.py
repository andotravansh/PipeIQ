"""Convenience helpers for pressure profiles and unit conversion."""
from __future__ import annotations
import numpy as np


def pressure_profile(length_m: float, inlet_pressure_pa: float, pressure_drop_pa: float,
                     points: int = 60) -> tuple[np.ndarray, np.ndarray]:
    x = np.linspace(0.0, float(length_m), int(points))
    p = float(inlet_pressure_pa) - float(pressure_drop_pa) * (x / float(length_m))
    return x, p


def flow_lpm_to_m3_s(flow_lpm: float) -> float:
    return float(flow_lpm) / 60000.0


def mm_to_m(value_mm: float) -> float:
    return float(value_mm) / 1000.0


def pa_to_kpa(value_pa: float) -> float:
    return float(value_pa) / 1000.0


def watts_to_kw(value_w: float) -> float:
    return float(value_w) / 1000.0
