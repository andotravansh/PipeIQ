from __future__ import annotations
import json
from pathlib import Path
import numpy as np
import pandas as pd
import streamlit as st
from core.fluid_properties import get_fluid_properties
from core.hydraulic_calculations import calculate_hydraulics
from core.pressure_drop import flow_lpm_to_m3_s, mm_to_m
from visualization.engineering_charts import (diameter_sweep_figure, flow_sweep_figure,
                                               friction_reynolds_figure, relative_roughness_figure)
from visualization.pressure_visualizer import pressure_distribution_figure

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = json.loads((ROOT / "data" / "materials.json").read_text(encoding="utf-8"))


def render():
    st.markdown("## Pressure & velocity analysis")
    st.caption("Parametric sweeps are recomputed from the hydraulic engine; charts are model output, not experimental data.")
    c1,c2,c3,c4 = st.columns(4)
    material = c1.selectbox("Pipe material", list(MATERIALS), key="pa_mat")
    diameter = c2.number_input("Reference diameter (mm)", min_value=5.0, value=20.0, step=1.0, key="pa_d")
    length = c3.number_input("Pipe length (m)", min_value=0.1, value=10.0, step=1.0, key="pa_l")
    temp = c4.slider("Fluid temperature (°C)", 0.0, 100.0, 20.0, key="pa_t")
    fluid_choice = st.selectbox("Fluid", ["Water", "Custom liquid"], key="pa_fluid_choice")
    if fluid_choice == "Custom liquid":
        custom_name = st.text_input("Fluid name", "Custom liquid", key="pa_fluid_name")
        custom_rho = st.number_input("Density (kg/m³)", min_value=0.001, value=1000.0, key="pa_fluid_rho")
        custom_mu = st.number_input("Dynamic viscosity (Pa·s)", min_value=0.000001, value=0.001, format="%.6f", key="pa_fluid_mu")
    else:
        custom_name, custom_rho, custom_mu = "Water", None, None
    q_lpm = st.number_input("Reference flow rate (L/min)", min_value=0.0, value=10.0, step=1.0, key="pa_q")
    inlet_pressure_kpa = st.number_input("Assumed inlet gauge pressure (kPa)", min_value=0.0, value=200.0, step=10.0, key="pa_inlet")
    rough_mm = st.number_input("Absolute roughness ε (mm)", min_value=0.0, value=MATERIALS[material]["roughness_m"]*1000,
                               format="%.4f", key="pa_eps")
    fluid = get_fluid_properties(custom_name if fluid_choice == "Custom liquid" else "Water", temp, custom_rho, custom_mu)
    epsilon = rough_mm/1000
    q = flow_lpm_to_m3_s(q_lpm)
    base = calculate_hydraulics(q, mm_to_m(diameter), length, epsilon, fluid, 0.70)
    st.markdown("### Reference operating point")
    c = st.columns(5)
    c[0].metric("Velocity", f"{base.velocity_m_s:.3f} m/s")
    c[1].metric("Re", f"{base.reynolds_number:,.0f}")
    c[2].metric("ΔP", f"{base.pressure_drop_pa/1000:.4f} kPa")
    c[3].metric("Head loss", f"{base.head_loss_m:.4f} m")
    c[4].metric("Shaft power", f"{base.shaft_power_w:.3f} W")
    st.plotly_chart(pressure_distribution_figure(length, inlet_pressure_kpa, base.pressure_drop_pa/1000), use_container_width=True)
    st.markdown("### Diameter sweep")
    dvals = np.linspace(8, 60, 36)
    rows = []
    for dmm in dvals:
        r = calculate_hydraulics(q, mm_to_m(dmm), length, epsilon, fluid, 0.70)
        rows.append({"Material": material, "Diameter (mm)": dmm, "Velocity (m/s)": r.velocity_m_s,
                     "Pressure drop (kPa)": r.pressure_drop_pa/1000, "Hydraulic power (W)": r.hydraulic_power_w,
                     "Shaft power (W)": r.shaft_power_w, "Head loss (m)": r.head_loss_m})
    sweep = pd.DataFrame(rows)
    c1,c2 = st.columns(2)
    with c1:
        st.plotly_chart(diameter_sweep_figure(sweep, "Velocity (m/s)", "Velocity (m/s)", "Velocity vs diameter"), use_container_width=True)
        st.plotly_chart(diameter_sweep_figure(sweep, "Pressure drop (kPa)", "Pressure drop (kPa)", "Pressure drop vs diameter"), use_container_width=True)
    with c2:
        st.plotly_chart(diameter_sweep_figure(sweep, "Shaft power (W)", "Shaft power (W)", "Pumping power vs diameter"), use_container_width=True)
        st.plotly_chart(diameter_sweep_figure(sweep, "Head loss (m)", "Head loss (m)", "Head loss vs diameter"), use_container_width=True)
    st.markdown("### Flow-rate sweep")
    qvals = np.linspace(0.2, max(0.5, q_lpm*2.0), 35)
    flow_rows = []
    for flow_value in qvals:
        r = calculate_hydraulics(flow_lpm_to_m3_s(flow_value), mm_to_m(diameter), length, epsilon, fluid, 0.70)
        flow_rows.append({"Flow (L/min)": flow_value, "Pressure drop (kPa)": r.pressure_drop_pa/1000,
                          "Velocity (m/s)": r.velocity_m_s})
    flow_frame = pd.DataFrame(flow_rows)
    c1,c2=st.columns(2)
    with c1:
        st.plotly_chart(flow_sweep_figure(flow_frame, "Flow (L/min)", "Pressure drop (kPa)", "Pressure drop vs flow rate", "Pressure drop (kPa)"), use_container_width=True)
    with c2:
        st.plotly_chart(flow_sweep_figure(flow_frame, "Flow (L/min)", "Velocity (m/s)", "Velocity vs flow rate", "Velocity (m/s)"), use_container_width=True)
    st.markdown("### Roughness and friction behaviour")
    c1,c2=st.columns(2)
    with c1:
        st.plotly_chart(relative_roughness_figure(MATERIALS, mm_to_m(diameter)), use_container_width=True)
    with c2:
        st.markdown("The Moody-style chart shows the Darcy friction factor against Reynolds number. Laminar behaviour uses 64/Re. The shaded transitional interval is shown as uncertain; Colebrook–White curves are plotted for turbulent flow only.")
        st.metric("Selected relative roughness", f"{epsilon/mm_to_m(diameter):.3g}")
    st.plotly_chart(friction_reynolds_figure(epsilon/mm_to_m(diameter)), use_container_width=True)
