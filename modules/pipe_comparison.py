from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import streamlit as st
from core.fluid_properties import get_fluid_properties
from core.hydraulic_calculations import calculate_hydraulics
from core.pressure_drop import flow_lpm_to_m3_s, mm_to_m
from visualization.engineering_charts import dataframe_bar, diameter_sweep_figure

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = json.loads((ROOT / "data" / "materials.json").read_text(encoding="utf-8"))


def _row(material, diameter_mm, q, length, fluid, efficiency, roughness_m=None):
    epsilon = MATERIALS[material]["roughness_m"] if roughness_m is None else roughness_m
    r = calculate_hydraulics(q, mm_to_m(diameter_mm), length, epsilon, fluid, efficiency)
    return {"Material": material, "Diameter (mm)": diameter_mm, "Velocity (m/s)": r.velocity_m_s,
            "Reynolds number": r.reynolds_number, "Flow regime": r.flow_regime,
            "Darcy f": r.friction_factor_darcy, "Pressure drop (kPa)": r.pressure_drop_pa/1000,
            "Head loss (m)": r.head_loss_m, "Hydraulic power (W)": r.hydraulic_power_w,
            "Shaft power (W)": r.shaft_power_w, "Relative roughness": r.relative_roughness}


def render():
    st.markdown("## PipeIQ comparison engine")
    st.caption("Compare like-for-like operating conditions to isolate the influence of diameter and roughness.")
    with st.expander("Common operating conditions", expanded=True):
        c1,c2,c3,c4 = st.columns(4)
        flow = c1.number_input("Flow rate (L/min)", min_value=0.0, value=10.0, step=1.0, key="cmp_q")
        length = c2.number_input("Pipe length (m)", min_value=0.1, value=10.0, step=1.0, key="cmp_l")
        temp = c3.number_input("Fluid temperature (°C)", min_value=0.0, max_value=100.0, value=20.0, step=1.0, key="cmp_t")
        efficiency = c4.slider("Pump efficiency (%)", 10, 95, 70, key="cmp_eta")/100
        fluid_choice = st.selectbox("Fluid", ["Water", "Custom liquid"], key="cmp_fluid_choice")
        if fluid_choice == "Custom liquid":
            custom_name = st.text_input("Fluid name", "Custom liquid", key="cmp_fluid_name")
            custom_rho = st.number_input("Density (kg/m³)", min_value=0.001, value=1000.0, key="cmp_fluid_rho")
            custom_mu = st.number_input("Dynamic viscosity (Pa·s)", min_value=0.000001, value=0.001, format="%.6f", key="cmp_fluid_mu")
        else:
            custom_name, custom_rho, custom_mu = "Water", None, None
    fluid = get_fluid_properties(custom_name if fluid_choice == "Custom liquid" else "Water", temp, custom_rho, custom_mu)
    with st.expander("Advanced roughness library overrides", expanded=False):
        st.caption("Edit representative absolute roughness values for this comparison session. Values are not written back to the JSON library.")
        roughness_overrides = {}
        eps_cols = st.columns(3)
        for i, material_name in enumerate(MATERIALS):
            roughness_overrides[material_name] = eps_cols[i % 3].number_input(
                f"{material_name} ε (mm)", min_value=0.0,
                value=float(MATERIALS[material_name]["roughness_m"]*1000),
                step=0.001, format="%.4f", key=f"cmp_eps_{material_name}") / 1000.0
    q = flow_lpm_to_m3_s(flow)
    mode = st.segmented_control("Comparison mode", ["Diameter comparison", "Material comparison", "Combined configurations"],
                                default="Diameter comparison", key="cmp_mode")
    if mode == "Diameter comparison":
        material = st.selectbox("Hold this material constant", list(MATERIALS), key="cmp_d_material")
        diameters = st.multiselect("Candidate internal diameters (mm)", [10, 12, 15, 18, 20, 25, 32, 40, 50],
                                   default=[10, 15, 20, 25, 32], key="cmp_diams")
        rows = [_row(material, d, q, length, fluid, efficiency, roughness_overrides[material]) for d in diameters]
    elif mode == "Material comparison":
        diameter = st.number_input("Common internal diameter (mm)", 5.0, 200.0, 20.0, step=1.0, key="cmp_m_d")
        selected = st.multiselect("Materials to compare", list(MATERIALS), default=list(MATERIALS), key="cmp_m_materials")
        rows = [_row(m, diameter, q, length, fluid, efficiency, roughness_overrides[m]) for m in selected]
    else:
        st.markdown("Configure candidate rows. Roughness defaults are prefilled but can be overridden for a particular pipe sample.")
        defaults = pd.DataFrame([
            {"Configuration": "A", "Material": "PVC", "Diameter (mm)": 15.0, "Roughness (mm)": 0.0015},
            {"Configuration": "B", "Material": "Stainless steel", "Diameter (mm)": 20.0, "Roughness (mm)": 0.015},
            {"Configuration": "C", "Material": "HDPE", "Diameter (mm)": 25.0, "Roughness (mm)": 0.0015},
            {"Configuration": "D", "Material": "Copper", "Diameter (mm)": 32.0, "Roughness (mm)": 0.0015},
        ])
        edited = st.data_editor(defaults, num_rows="dynamic", use_container_width=True, key="cmp_custom_configs",
                                column_config={"Material": st.column_config.SelectboxColumn(options=list(MATERIALS)),
                                               "Diameter (mm)": st.column_config.NumberColumn(min_value=1.0),
                                               "Roughness (mm)": st.column_config.NumberColumn(min_value=0.0, format="%.4f")})
        rows = []
        for _, row in edited.iterrows():
            try:
                material_name = str(row["Material"])
                result_row = _row(material_name, float(row["Diameter (mm)"]), q, length, fluid, efficiency,
                                  float(row["Roughness (mm)"])/1000)
                result_row["Configuration"] = str(row["Configuration"])
                rows.append(result_row)
            except Exception as exc:
                st.warning(f"Skipped an invalid configuration row: {exc}")
    if not rows:
        st.info("Select at least one valid comparison candidate."); return
    frame = pd.DataFrame(rows)
    best_dp = float(frame["Pressure drop (kPa)"].min())
    frame["Pressure-drop rank"] = frame["Pressure drop (kPa)"].rank(method="min").astype(int)
    frame["Shaft-power rank"] = frame["Shaft power (W)"].rank(method="min").astype(int)
    frame["ΔP above best (%)"] = ((frame["Pressure drop (kPa)"] - best_dp) / best_dp * 100
                                   if best_dp > 0 else 0.0)
    st.markdown("### Calculated performance")
    st.dataframe(frame.style.format({"Velocity (m/s)":"{:.3f}", "Reynolds number":"{:.0f}", "Darcy f":"{:.5f}",
                                     "Pressure drop (kPa)":"{:.4f}", "Head loss (m)":"{:.4f}",
                                     "Hydraulic power (W)":"{:.3f}", "Shaft power (W)":"{:.3f}",
                                     "Relative roughness":"{:.3g}", "ΔP above best (%)":"{:.1f}"}),
                 use_container_width=True, hide_index=True)
    sort_frame = frame.sort_values("Pressure drop (kPa)")
    if len(sort_frame) > 1:
        best = sort_frame.iloc[0]
        worst = sort_frame.iloc[-1]
        if worst["Pressure drop (kPa)"] > 0:
            pct = (worst["Pressure drop (kPa)"] - best["Pressure drop (kPa)"])/worst["Pressure drop (kPa)"]*100
            st.success(f"Lowest calculated pressure drop: {best.get('Configuration', best['Material'])} / {best['Diameter (mm)']:.1f} mm. It is {pct:.1f}% below the highest-loss candidate in this set.")
    col1, col2 = st.columns(2)
    with col1:
        st.plotly_chart(dataframe_bar(frame, "Diameter (mm)" if "Configuration" not in frame else "Configuration",
                                      "Pressure drop (kPa)", "Pressure-drop comparison", "Pressure drop (kPa)"), use_container_width=True)
    with col2:
        xcol = "Diameter (mm)" if "Configuration" not in frame else "Configuration"
        st.plotly_chart(dataframe_bar(frame, xcol, "Shaft power (W)", "Shaft pumping-power comparison", "Shaft power (W)"), use_container_width=True)
    if mode == "Diameter comparison":
        st.plotly_chart(diameter_sweep_figure(frame, "Pressure drop (kPa)", "Pressure drop (kPa)", "Pressure drop vs diameter"), use_container_width=True)
    csv = frame.to_csv(index=False).encode("utf-8")
    st.download_button("Export comparison CSV", data=csv, file_name="pipeiq_comparison.csv", mime="text/csv")
    st.caption("All comparison outputs are calculated from the same selected flow, length, fluid temperature and pump efficiency. They are model predictions, not laboratory readings.")
