# Engineering Theory - PipeIQ

## 1. Flow through a straight circular pipe

For a steady incompressible fluid flowing through a full, circular pipe, continuity gives `Q = A v`, where `Q` is volumetric flow rate, `A` is internal cross-sectional area and `v` is mean axial velocity. For a circular pipe, `A = πD²/4`, hence `v = 4Q/(πD²)`. At fixed flow rate, mean velocity varies inversely with the square of internal diameter.

The base model assumes constant diameter and constant fluid properties along the pipe. It represents a straight run only; fittings, valves, bends and other local disturbances require additional minor-loss terms that are not part of the current calculation engine.

## 2. Reynolds number and flow regime

`Re = ρvD/μ`, where `ρ` is density and `μ` is dynamic viscosity. PipeIQ uses these conventional screening bands:

- Laminar: `Re < 2300`.
- Transitional: `2300 ≤ Re < 4000`.
- Turbulent: `Re ≥ 4000`.

The transition interval is inherently unstable and sensitive to disturbances. PipeIQ flags this region and uses a linear interpolation between two endpoint friction-factor estimates only to provide an indicative pressure-loss value. It is not presented as a universal transition correlation.

## 3. Darcy friction factor

PipeIQ reports the Darcy-Weisbach friction factor. In fully developed laminar flow through a circular pipe, `f_D = 64/Re`. The Fanning friction factor is `f_F = f_D/4`; the two conventions must not be mixed.

For turbulent flow, the Colebrook-White equation is used:

`1/sqrt(f_D) = -2 log10[ ε/(3.7D) + 2.51/(Re sqrt(f_D)) ]`

The equation is implicit in `f_D`. PipeIQ obtains a stable initial estimate and iterates the equation numerically until the change is below a numerical tolerance or the iteration limit is reached. If convergence is not achieved, the result carries an explicit convergence flag.

## 4. Absolute and relative roughness

Absolute roughness `ε` is a representative effective wall-roughness length, not necessarily the arithmetic surface finish measured by a profilometer. Relative roughness is `ε/D`. In laminar flow, the ideal Darcy factor is independent of wall roughness. For turbulent flow, relative roughness affects the Colebrook-White friction factor. Material type by itself does not uniquely specify roughness: pipe grade, manufacturing process, lining, corrosion, scale, age and surface condition matter.

The JSON defaults for PVC, stainless steel, copper, galvanized iron and HDPE are representative literature assumptions only. PipeIQ lets users edit them. For an actual laboratory specimen or design, prefer measured values or manufacturer-specific information.

## 5. Darcy-Weisbach pressure drop and head loss

For a straight, constant-diameter pipe with fully developed flow:

`ΔP = f_D (L/D) (ρv²/2)`

`h_f = ΔP/(ρg)`

The pressure profile in the current visualization is linear along the pipe because the model assumes uniform diameter, roughness, properties and fully developed flow throughout the run. The inlet pressure displayed by the simulator is a user-specified baseline; it is not solved from a pump or system network.

## 6. Pumping power

Hydraulic power transferred to the fluid is `P_h = ΔP Q`. Estimated shaft power is `P_shaft = P_h/η`, where `η` is the user-entered overall pump efficiency. This calculation represents the power associated with the straight-pipe frictional loss only; a real pump selection must include static head, fittings, equipment losses, operating range and pump/system curves.

## 7. Water properties

Water density and dynamic viscosity are interpolated from representative tabulated values at 1 atm over 0-100 °C. The application does not claim a full IAPWS formulation. For a custom liquid, the user must supply density and dynamic viscosity; PipeIQ treats those values as constant at the selected temperature. Custom-liquid properties can be used in the simulator, comparison engine, pressure analysis, selector and report generator.

## 8. Velocity-profile illustrations

For laminar, fully developed flow in a circular pipe, the velocity distribution is parabolic: `u(r) = 2 v̄ [1 - (r/R)²]`. For turbulent flow, the visualization uses a normalized one-seventh-power profile approximation. This is an explanatory profile model, not a solution of the instantaneous turbulent velocity field.

## 9. Model exclusions

The present version does not solve Navier-Stokes numerically and is not CFD. It does not include unsteady transients, compressible gas flow, non-Newtonian rheology, non-circular ducts, developing-flow entrance length, distributed heat transfer, cavitation, multiphase flow, pipe elasticity, wall thickness, code-based pressure rating, fittings/minor losses, static elevation, equipment losses or pump curves.
