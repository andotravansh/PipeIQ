from __future__ import annotations
import json
from pathlib import Path
import streamlit as st
import pandas as pd
from core.fluid_properties import get_fluid_properties
from core.optimizer import OptimizationInputs, optimize_pipes
from core.pressure_drop import flow_lpm_to_m3_s
from core.validation import EngineeringInputError

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = json.loads((ROOT / "data" / "materials.json").read_text(encoding="utf-8"))


def render():
    st.markdown("## Smart Pipe Selector")
    st.caption("Constraint-based screening across the candidate set you define. No market prices are preloaded.")
    with st.form("pipe_selector_form"):
        c1,c2,c3,c4 = st.columns(4)
        flow = c1.number_input("Required flow rate (L/min)", min_value=0.0, value=15.0, step=1.0)
        length = c2.number_input("Straight pipe length (m)", min_value=0.1, value=20.0, step=1.0)
        temp = c3.number_input("Fluid temperature (°C)", min_value=0.0, max_value=100.0, value=20.0, step=1.0)
        fluid_choice = c4.selectbox("Fluid", ["Water", "Custom liquid"])
        if fluid_choice == "Custom liquid":
            custom_name = st.text_input("Fluid name", "Custom liquid")
            custom_rho = st.number_input("Density (kg/m³)", min_value=0.001, value=1000.0)
            custom_mu = st.number_input("Dynamic viscosity (Pa·s)", min_value=0.000001, value=0.001, format="%.6f")
        else:
            custom_name, custom_rho, custom_mu = "Water", None, None
        c4,c5,c6 = st.columns(3)
        max_dp = c4.number_input("Maximum pressure drop (kPa)", min_value=0.001, value=50.0, step=1.0)
        efficiency = c5.slider("Pump efficiency (%)", 10, 95, 70)/100
        objective = c6.selectbox("Optimization objective", ["Minimum pressure drop", "Minimum pumping power", "Minimum lifecycle cost", "Balanced multi-objective"])
        diameters = st.multiselect("Candidate internal diameters (mm)", [10,12,15,18,20,25,32,40,50,63,75,90,100], default=[15,20,25,32,40])
        selected_materials = st.multiselect("Available pipe materials", list(MATERIALS), default=["PVC", "Stainless steel", "HDPE"])
        st.markdown("#### Lifecycle assumptions")
        a,b,c = st.columns(3)
        hours = a.number_input("Operating hours / year", min_value=0.0, value=0.0, step=250.0)
        tariff = b.number_input("Electricity tariff (currency/kWh)", min_value=0.0, value=0.0, step=0.5)
        years = c.number_input("Evaluation period (years)", min_value=1, max_value=50, value=10, step=1)
        with st.expander("Advanced material roughness assumptions"):
            st.caption("Representative roughness defaults can be overridden for this optimization run; overrides are not written back to the materials library.")
            roughness_mm_by_material = {}
            rough_cols = st.columns(3)
            for i, material_name in enumerate(selected_materials):
                roughness_mm_by_material[material_name] = rough_cols[i % 3].number_input(
                    f"{material_name} ε (mm)", min_value=0.0,
                    value=float(MATERIALS[material_name]["roughness_m"]*1000),
                    step=0.001, format="%.4f", key=f"selector_eps_{material_name}")
        costs = {}
        with st.expander("User-entered pipe cost assumptions", expanded=objective == "Minimum lifecycle cost"):
            st.caption("Enter supplier / quotation rates per metre for each material–diameter candidate. Zero means not supplied. Lifecycle ranking also requires positive operating hours and an electricity tariff. No market prices are preloaded.")
            price_defaults = pd.DataFrame([
                {"Material": mat, "Diameter (mm)": float(diam), "Cost per metre": 0.0}
                for mat in selected_materials for diam in diameters
            ])
            edited_prices = st.data_editor(
                price_defaults, num_rows="fixed", use_container_width=True, key="selector_candidate_prices",
                column_config={
                    "Material": st.column_config.SelectboxColumn(options=selected_materials, disabled=True),
                    "Diameter (mm)": st.column_config.NumberColumn(disabled=True, format="%.1f"),
                    "Cost per metre": st.column_config.NumberColumn(min_value=0.0, step=1.0, format="%.2f")
                })
            for _, price_row in edited_prices.iterrows():
                price = float(price_row["Cost per metre"])
                if price > 0:
                    costs[f"{price_row['Material']}|{float(price_row['Diameter (mm)']):g}"] = price
        submitted = st.form_submit_button("Evaluate candidate configurations", type="primary", use_container_width=True)
    if not submitted:
        st.info("Set the operating requirement and candidate set, then run the selector.")
        st.markdown("**Decision logic:** reject any candidate above the pressure-drop limit; rank only the remaining feasible candidates. Lifecycle rankings use only material costs entered by the user.")
        return
    fluid = get_fluid_properties(custom_name if fluid_choice == "Custom liquid" else "Water", temp, custom_rho, custom_mu)
    materials = {name: (MATERIALS[name] | {"roughness_m": roughness_mm_by_material[name]/1000.0})
                 for name in selected_materials}
    cost_dict = {name: value for name, value in costs.items() if value > 0}
    try:
        inputs = OptimizationInputs(flow_rate_m3_s=flow_lpm_to_m3_s(flow), length_m=length, fluid=fluid,
                                   max_pressure_drop_pa=max_dp*1000, diameters_mm=diameters,
                                   materials=materials, pump_efficiency=efficiency, objective=objective,
                                   operating_hours_per_year=hours, electricity_tariff_per_kwh=tariff,
                                   evaluation_years=int(years), material_cost_per_m=cost_dict)
        frame, outcome = optimize_pipes(inputs)
    except (EngineeringInputError, ValueError, KeyError) as exc:
        st.error(str(exc)); return
    feasible_count = int(frame["Feasible"].sum())
    c1,c2,c3 = st.columns(3)
    c1.metric("Candidates evaluated", len(frame))
    c2.metric("Hydraulically feasible", feasible_count)
    c3.metric("Rejected", len(frame)-feasible_count)
    if outcome["status"] == "no_feasible":
        st.error(outcome["message"])
        st.dataframe(frame, use_container_width=True, hide_index=True)
        st.warning("No recommendation is made because every candidate violates the pressure-drop constraint. Expand the candidate set or revisit the requirement only if engineering requirements permit.")
        return
    if outcome["status"] in {"missing_costs", "incomplete_costs"}:
        st.warning(outcome["message"])
        st.dataframe(frame, use_container_width=True, hide_index=True)
        return
    best = outcome["best"]
    st.markdown("### Recommended configuration")
    st.success(f"{best['Material']} · {best['Diameter (mm)']:.1f} mm ID")
    metrics = st.columns(4)
    metrics[0].metric("Pressure drop", f"{best['Pressure drop (kPa)']:.3f} kPa", f"Limit: {max_dp:.2f} kPa")
    metrics[1].metric("Mean velocity", f"{best['Velocity (m/s)']:.3f} m/s")
    metrics[2].metric("Shaft power", f"{best['Shaft power (W)']:.2f} W")
    metrics[3].metric("Flow regime", str(best["Flow regime"]))
    st.markdown("#### Why this candidate was selected")
    if objective == "Minimum pressure drop":
        reason = "It has the lowest calculated straight-pipe frictional pressure loss among candidates that satisfy the maximum pressure-drop constraint."
    elif objective == "Minimum pumping power":
        reason = "It has the lowest calculated shaft power among hydraulically feasible candidates at the selected pump efficiency."
    elif objective == "Minimum lifecycle cost":
        reason = f"It minimizes the estimated total of user-entered initial pipe cost plus {years} years of pumping-energy cost. The estimate assumes constant operation and tariff, with no discounting or escalation."
    else:
        reason = "It has the lowest normalized balanced score across pressure drop and shaft power; where user-entered material costs are available for all feasible options, lifecycle cost also contributes."
    st.write(reason)
    st.markdown("#### Trade-offs and assumptions")
    st.write("A larger bore commonly lowers velocity and friction loss at a fixed flow, but can require more initial material. The selector only considers the candidate diameters and materials you selected; it does not determine mechanical pressure rating, wall thickness, availability, corrosion compatibility, installation constraints or pump curves.")
    st.dataframe(frame.style.format({"Velocity (m/s)":"{:.3f}", "Pressure drop (kPa)":"{:.3f}", "Shaft power (W)":"{:.2f}",
                                     "Lifecycle cost":"{:.2f}", "Annual energy cost":"{:.2f}"}), use_container_width=True, hide_index=True)
    st.download_button("Export optimization results CSV", frame.to_csv(index=False).encode("utf-8"),
                        "pipeiq_optimizer_results.csv", "text/csv")
