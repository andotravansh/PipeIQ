from __future__ import annotations
import json
from pathlib import Path
import streamlit as st
import streamlit.components.v1 as components
from core.fluid_properties import get_fluid_properties
from core.hydraulic_calculations import calculate_hydraulics
from core.pressure_drop import flow_lpm_to_m3_s, mm_to_m
from core.storage import save_configuration
from core.validation import EngineeringInputError
from visualization.pipe_renderer import render_pipe_html
from visualization.pressure_visualizer import pressure_distribution_figure
from visualization.velocity_profile import velocity_profile_figure

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = json.loads((ROOT / "data" / "materials.json").read_text(encoding="utf-8"))


def render():
    st.markdown("## Diameter Dynamics")
    st.caption("Interactive 1-D hydraulic simulation | straight circular pipe")
    for key, val in {"dd_diameter": 20.0, "dd_length": 5.0, "dd_flow": 10.0,
                     "dd_material": "PVC", "dd_temp": 20.0, "dd_inlet": 200.0,
                     "dd_eff": 70, "dd_running": True}.items():
        st.session_state.setdefault(key, val)
    b1, b2, b3 = st.columns([1, 1, 5])
    with b1:
        if st.button("▶ Play", key="dd_play", use_container_width=True): st.session_state.dd_running = True
    with b2:
        if st.button("Ⅱ Pause", key="dd_pause", use_container_width=True): st.session_state.dd_running = False
    with b3:
        if st.button("↺ Reset", key="dd_reset", use_container_width=True):
            st.session_state.dd_diameter, st.session_state.dd_length, st.session_state.dd_flow = 20.0, 5.0, 10.0
            st.session_state.dd_material, st.session_state.dd_temp, st.session_state.dd_inlet = "PVC", 20.0, 200.0
            st.session_state.dd_eff, st.session_state.dd_running = 70, True
    left, right = st.columns([0.78, 1.22], gap="large")
    with left:
        st.markdown("### Operating conditions")
        diameter = st.slider("Internal diameter (mm)", 5.0, 100.0, step=0.5, key="dd_diameter")
        material = st.selectbox("Pipe material", list(MATERIALS), key="dd_material")
        length = st.number_input("Straight pipe length (m)", min_value=0.1, max_value=5000.0, step=0.5, key="dd_length")
        flow = st.number_input("Volumetric flow rate (L/min)", min_value=0.0, max_value=10000.0, step=0.5, key="dd_flow")
        temp = st.slider("Fluid temperature (°C)", 0.0, 100.0, step=1.0, key="dd_temp")
        inlet = st.number_input("Assumed inlet gauge pressure (kPa)", min_value=0.0, max_value=100000.0, step=10.0, key="dd_inlet")
        efficiency = st.slider("Pump efficiency (%)", 10, 95, key="dd_eff") / 100.0
        with st.expander("Advanced surface and fluid properties"):
            roughness_mm = st.number_input("Absolute roughness, ε (mm)", min_value=0.0, max_value=5.0,
                                           value=float(MATERIALS[material]["roughness_m"]*1000), step=0.001, format="%.4f")
            custom_fluid = st.checkbox("Use custom fluid properties")
            if custom_fluid:
                fluid_name = st.text_input("Fluid name", "Custom liquid")
                rho = st.number_input("Density (kg/m³)", min_value=0.001, value=998.2, step=1.0)
                mu = st.number_input("Dynamic viscosity (Pa·s)", min_value=0.000001, value=0.001003, format="%.6f")
            else:
                fluid_name, rho, mu = "Water", None, None
        st.caption("Material roughness defaults are representative assumptions. Adjust ε to match manufacturer or laboratory information.")
    try:
        fluid = get_fluid_properties(fluid_name, temp, rho, mu)
        result = calculate_hydraulics(flow_lpm_to_m3_s(flow), mm_to_m(diameter), length,
                                      roughness_mm / 1000.0, fluid, efficiency)
    except EngineeringInputError as exc:
        st.error(str(exc)); return
    with right:
        st.markdown("### Live pipe model")
        components.html(render_pipe_html(diameter, material, result.velocity_m_s,
                                         result.pressure_drop_pa/1000.0, st.session_state.dd_running,
                                         length), height=315, scrolling=False)
        st.markdown("### Hydraulic state")
        metrics = st.columns(4)
        metrics[0].metric("Mean velocity", f"{result.velocity_m_s:.3f} m/s")
        metrics[1].metric("Reynolds number", f"{result.reynolds_number:,.0f}")
        metrics[2].metric("Pressure drop", f"{result.pressure_drop_pa/1000:.3f} kPa")
        metrics[3].metric("Flow regime", result.flow_regime)
        st.plotly_chart(pressure_distribution_figure(length, inlet, result.pressure_drop_pa/1000), use_container_width=True, key="dd_pressure_chart")
        st.plotly_chart(velocity_profile_figure(result.velocity_m_s, result.flow_regime), use_container_width=True, key="dd_velocity_chart")
    st.markdown("### Calculated engineering quantities")
    values = st.columns(5)
    values[0].metric("Area", f"{result.area_m2:.6g} m²")
    values[1].metric("Darcy f", f"{result.friction_factor_darcy:.5f}")
    values[2].metric("Relative roughness", f"{result.relative_roughness:.3g}")
    values[3].metric("Head loss", f"{result.head_loss_m:.4f} m")
    values[4].metric("Shaft power", f"{result.shaft_power_w:.3f} W")
    st.caption(f"Friction method: {result.friction_method}. {result.uncertainty_note}")
    if result.flow_regime == "Transitional":
        st.warning("Transitional flow (Re 2300–4000): the pressure-loss estimate is uncertain because the flow is intrinsically unstable.")
    elif result.flow_regime == "Turbulent" and not result.friction_converged:
        st.error("Colebrook iteration did not converge within the configured limit. Treat this result as invalid until investigated.")
    with st.expander("What changes when diameter changes?"):
        st.markdown("At fixed flow rate, increasing diameter increases flow area and reduces average velocity. It also changes Reynolds number and relative roughness. Darcy-Weisbach pressure loss depends on friction factor, pipe length/diameter and velocity squared; therefore, diameter affects several terms simultaneously.")
    with st.form("save_pipe_config_form"):
        config_name = st.text_input("Save this configuration as", "Baseline pipe run")
        save_clicked = st.form_submit_button("Save configuration")
    if save_clicked:
        save_configuration(config_name.strip() or "Pipe configuration", {
            "diameter_mm": diameter, "material": material, "length_m": length, "flow_lpm": flow,
            "temperature_c": temp, "roughness_mm": roughness_mm, "density_kg_m3": fluid.density_kg_m3,
            "viscosity_pa_s": fluid.viscosity_pa_s, "hydraulics": result.to_dict()
        })
        st.success("Configuration saved to the local PipeIQ database.")
