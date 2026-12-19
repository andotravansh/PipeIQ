# PipeIQ - Viva Questions and Short Answers

1. **What does PipeIQ simulate?**  
   Steady, incompressible, fully developed flow through a straight, circular, constant-diameter pipe using a 1-D hydraulic model.

2. **Why does velocity increase when diameter decreases at constant flow?**  
   Continuity gives `v = Q/A`, and circular area varies as `D²`; therefore a smaller bore requires a higher mean velocity to carry the same flow.

3. **Define Reynolds number.**  
   `Re = ρvD/μ`; it compares inertial and viscous effects and is used to classify flow regime.

4. **What is the distinction between Darcy and Fanning friction factors?**  
   Darcy friction factor is four times the Fanning friction factor. PipeIQ uses Darcy throughout.

5. **Why is `f = 64/Re` used in laminar flow?**  
   It is the analytical Darcy friction-factor relation for fully developed laminar flow in a circular pipe.

6. **Why does PipeIQ solve Colebrook iteratively?**  
   The friction factor appears on both sides of the Colebrook-White equation, so it is implicit and requires numerical solution.

7. **What is relative roughness?**  
   The ratio of absolute roughness to internal diameter, `ε/D`; it influences turbulent friction.

8. **Does pipe material alone determine pressure loss?**  
   No. Surface condition, roughness, diameter, flow rate, fluid density and viscosity, and length all influence the loss.

9. **What happens in the transitional region?**  
   Flow is unstable and sensitive to disturbances; a single friction correlation is not universally reliable. PipeIQ flags the estimate as uncertain.

10. **State the Darcy-Weisbach equation.**  
    `ΔP = f_D (L/D)(ρv²/2)`.

11. **How is head loss obtained from pressure drop?**  
    `h_f = ΔP/(ρg)`.

12. **Differentiate hydraulic power and shaft power.**  
    Hydraulic power is `ΔP Q`; shaft power divides it by pump efficiency.

13. **Why might predicted and measured pressure drops differ?**  
    Roughness uncertainty, pressure-tap position, flow-meter calibration, temperature/property error, unmodelled fittings, developing flow, leaks and instrument resolution.

14. **Is PipeIQ CFD?**  
    No. It is a 1-D physics-based hydraulic model. It does not numerically solve Navier-Stokes equations.

15. **Why do we keep the experiment database empty initially?**  
    To avoid presenting invented or demonstration values as genuine laboratory readings.
