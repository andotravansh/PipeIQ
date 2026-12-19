from core.fluid_properties import water_properties
from core.optimizer import OptimizationInputs, optimize_pipes

MATERIALS = {
    "PVC": {"roughness_m": 1.5e-6},
    "Galvanized iron": {"roughness_m": 1.5e-4},
}


def test_optimizer_returns_feasible_recommendation():
    inputs = OptimizationInputs(
        flow_rate_m3_s=10/60000, length_m=10, fluid=water_properties(20),
        max_pressure_drop_pa=1e6, diameters_mm=[10, 20, 32], materials=MATERIALS,
        objective="Minimum pressure drop")
    frame, outcome = optimize_pipes(inputs)
    assert outcome["status"] == "ok"
    assert frame["Feasible"].all()
    assert outcome["best"]["Pressure drop (kPa)"] == frame["Pressure drop (kPa)"].min()


def test_optimizer_rejects_all_candidates_when_constraint_is_too_tight():
    inputs = OptimizationInputs(
        flow_rate_m3_s=10/60000, length_m=10, fluid=water_properties(20),
        max_pressure_drop_pa=0.00001, diameters_mm=[10, 20], materials=MATERIALS)
    frame, outcome = optimize_pipes(inputs)
    assert outcome["status"] == "no_feasible"
    assert not frame["Feasible"].any()


def test_lifecycle_objective_uses_user_costs_and_energy_assumptions():
    inputs = OptimizationInputs(
        flow_rate_m3_s=10/60000, length_m=10, fluid=water_properties(20),
        max_pressure_drop_pa=1e6, diameters_mm=[20], materials=MATERIALS,
        objective="Minimum lifecycle cost", operating_hours_per_year=4000,
        electricity_tariff_per_kwh=8.0, material_cost_per_m={"PVC|20": 100.0, "Galvanized iron|20": 120.0})
    _, outcome = optimize_pipes(inputs)
    assert outcome["status"] == "ok"
    assert outcome["best"]["Lifecycle cost"] > 0


def test_lifecycle_objective_requires_entered_energy_assumptions():
    inputs = OptimizationInputs(
        flow_rate_m3_s=10/60000, length_m=10, fluid=water_properties(20),
        max_pressure_drop_pa=1e6, diameters_mm=[20], materials=MATERIALS,
        objective="Minimum lifecycle cost", material_cost_per_m={"PVC": 100.0})
    try:
        optimize_pipes(inputs)
    except Exception as exc:
        assert "operating hours" in str(exc).lower()
    else:
        raise AssertionError("Expected lifecycle assumptions to be required")


def test_candidate_specific_pipe_cost_changes_lifecycle_ranking():
    inputs = OptimizationInputs(
        flow_rate_m3_s=10/60000, length_m=10, fluid=water_properties(20),
        max_pressure_drop_pa=1e7, diameters_mm=[10, 20], materials={"PVC": MATERIALS["PVC"]},
        objective="Minimum lifecycle cost", operating_hours_per_year=4000,
        electricity_tariff_per_kwh=8.0, evaluation_years=10,
        material_cost_per_m={"PVC|10": 100.0, "PVC|20": 1000.0})
    frame, outcome = optimize_pipes(inputs)
    assert outcome["status"] == "ok"
    assert frame.set_index("Diameter (mm)").loc[10.0, "Initial pipe cost"] == 1000.0
    assert frame.set_index("Diameter (mm)").loc[20.0, "Initial pipe cost"] == 10000.0
    assert outcome["best"]["Diameter (mm)"] == 10.0
