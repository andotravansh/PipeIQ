# Methodology - PipeIQ

## Workflow

1. Read user inputs and convert all dimensions and flow rates to SI units.
2. Obtain fluid density and dynamic viscosity. For water, interpolate the bundled tabulated data; for custom liquids, use supplied values.
3. Compute cross-sectional area, average velocity, Reynolds number and relative roughness.
4. Classify the flow regime.
5. Compute the Darcy friction factor: analytical laminar relation, explicitly flagged transition estimate, or iterative Colebrook-White turbulent solution.
6. Compute straight-pipe pressure drop, head loss, hydraulic power and estimated shaft power.
7. Pass the same engine outputs to interactive visualizations, comparisons and candidate screening.
8. Store only user-supplied experimental observations in SQLite. Compare measured and predicted pressure drop using the selected default roughness and 70% comparison efficiency assumption.
9. Generate PDF reports from the selected model case and, optionally, a stored experimental record.

## Comparison protocol

A valid like-for-like comparison holds flow rate, pipe length, fluid properties and pump efficiency constant while changing only the variable under investigation. Diameter comparison changes diameter while holding material/roughness fixed. Material comparison changes the representative roughness while holding diameter fixed. Combined comparison allows each candidate to have its own material, diameter and explicit roughness assumption.

## Optimizer protocol

The optimizer evaluates the Cartesian product of user-selected materials and internal diameters. Candidates exceeding the maximum pressure-drop constraint are marked infeasible and excluded from ranking. The objective is then applied only to the feasible set.

- Minimum pressure drop: lowest Darcy-Weisbach pressure drop.
- Minimum pumping power: lowest estimated shaft power.
- Minimum lifecycle cost: entered candidate-specific pipe cost (`cost per metre × length`) plus annual pumping-energy cost multiplied by the evaluation period.
- Balanced multi-objective: normalized pressure-drop and shaft-power score; when lifecycle cost is supplied for all feasible configurations, it is also included.

Lifecycle cost is a simplified undiscounted estimate. It assumes constant tariff, operating hours and conditions, and omits maintenance, replacement, downtime, taxes, escalation and discount rate. Material prices are not embedded or represented as verified market quotes.

## Experimental validation protocol

Record the actual pipe ID, length, material, fluid temperature, flow rate and measured inlet/outlet pressures. Measured pressure drop is `P_in - P_out`. PipeIQ calculates the theoretical pressure drop using the same recorded geometry and flow, water properties at the recorded temperature and the configured default material roughness. The relative deviation is `|ΔP_measured - ΔP_predicted| / |ΔP_measured| × 100`. If measured pressure drop is zero or negative, the deviation is not computed.

The present experiment schema is water-only for automatic model comparison. Custom-fluid experimental property storage is not yet implemented.
