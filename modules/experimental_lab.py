from __future__ import annotations
import json
from pathlib import Path
import pandas as pd
import streamlit as st
from core.fluid_properties import water_properties
from core.hydraulic_calculations import calculate_hydraulics
from core.pressure_drop import flow_lpm_to_m3_s, mm_to_m
from core.storage import add_experiment, import_experiments, list_experiments
from core.validation import EngineeringInputError

ROOT = Path(__file__).resolve().parents[1]
MATERIALS = json.loads((ROOT / "data" / "materials.json").read_text(encoding="utf-8"))


def _validation_frame(records: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, record in records.iterrows():
        measured = float(record["inlet_pressure_kpa"]) - float(record["outlet_pressure_kpa"])
        predicted = None
        error = None
        try:
            if measured <= 0:
                raise ValueError("Measured pressure drop must be positive for deviation calculation.")
            fluid = water_properties(float(record["temperature_c"]))
            mat = str(record["material"])
            if mat not in MATERIALS:
                raise ValueError(f"No default roughness registered for {mat}; record retained, prediction skipped.")
            calc = calculate_hydraulics(flow_lpm_to_m3_s(float(record["flow_lpm"])),
                                        mm_to_m(float(record["diameter_mm"])), float(record["length_m"]),
                                        MATERIALS[mat]["roughness_m"], fluid, 0.70)
            predicted = calc.pressure_drop_pa/1000
            error = abs(measured - predicted)/abs(measured)*100
        except Exception as exc:
            note = str(exc)
        else:
            note = ""
        rows.append({"Experiment ID": record["experiment_id"], "Material": record["material"],
                     "Measured ΔP (kPa)": measured, "Predicted ΔP (kPa)": predicted,
                     "Deviation (%)": error, "Status": note or "Calculated"})
    return pd.DataFrame(rows)


def render():
    st.markdown("## Experimental lab & validation")
    st.caption("Only actual readings entered by your team or imported from a CSV are treated as experimental data.")
    with st.form("experiment_entry_form"):
        c1,c2,c3 = st.columns(3)
        experiment_id = c1.text_input("Experiment ID", "MOT-EXP-001")
        material = c2.selectbox("Pipe material", list(MATERIALS))
        diameter = c3.number_input("Internal diameter (mm)", min_value=0.1, value=20.0, step=0.5)
        c4,c5,c6 = st.columns(3)
        length = c4.number_input("Pipe length (m)", min_value=0.01, value=2.0, step=0.1)
        temp = c5.number_input("Fluid temperature (°C)", min_value=0.0, max_value=100.0, value=20.0, step=1.0)
        flow = c6.number_input("Flow rate (L/min)", min_value=0.0, value=5.0, step=0.5)
        c7,c8 = st.columns(2)
        inlet = c7.number_input("Inlet pressure (kPa)", min_value=0.0, value=150.0, step=1.0)
        outlet = c8.number_input("Outlet pressure (kPa)", min_value=0.0, value=145.0, step=1.0)
        notes = st.text_area("Observation notes", placeholder="Instrument range, valve setting, visible pulsation, measurement notes...")
        save = st.form_submit_button("Save actual experiment")
    if save:
        if not experiment_id.strip():
            st.error("Experiment ID cannot be blank.")
        elif inlet < outlet:
            st.error("Outlet pressure cannot exceed inlet pressure for a straight-pipe pressure-drop record. Equal pressures may be stored; deviation is then undefined.")
        else:
            try:
                add_experiment({"experiment_id": experiment_id.strip(), "material": material,
                                "diameter_mm": diameter, "length_m": length, "temperature_c": temp,
                                "flow_lpm": flow, "inlet_pressure_kpa": inlet, "outlet_pressure_kpa": outlet,
                                "observation_notes": notes})
                st.success("Experimental record saved to the local SQLite database.")
            except Exception as exc:
                st.error(f"Could not save the record: {exc}")
    st.divider()
    st.markdown("### Import / export laboratory records")
    upload = st.file_uploader("Import experiment CSV", type=["csv"], key="experiment_csv_upload")
    if upload is not None and st.button("Import uploaded CSV", key="import_experiment_csv"):
        try:
            count, errors = import_experiments(pd.read_csv(upload))
            st.success(f"Imported {count} new experiment record(s).")
            for err in errors[:10]: st.warning(err)
        except Exception as exc:
            st.error(str(exc))
    records = list_experiments()
    if records.empty:
        st.info("No experimental readings have been recorded yet. The downloadable CSV template is empty by design.")
        template = pd.read_csv(ROOT / "data" / "sample_experiments.csv")
        st.download_button("Download empty CSV template", template.to_csv(index=False).encode("utf-8"),
                           "pipeiq_experiment_template.csv", "text/csv")
        return
    st.markdown("### Observation history")
    st.dataframe(records.drop(columns=["id", "created_utc"], errors="ignore"), use_container_width=True, hide_index=True)
    st.download_button("Export all actual readings CSV", records.drop(columns=["id"], errors="ignore").to_csv(index=False).encode("utf-8"),
                       "pipeiq_experimental_records.csv", "text/csv")
    validation = _validation_frame(records)
    st.markdown("### Experimental vs theoretical pressure drop")
    st.dataframe(validation.style.format({"Measured ΔP (kPa)":"{:.4f}", "Predicted ΔP (kPa)":"{:.4f}", "Deviation (%)":"{:.2f}"}),
                 use_container_width=True, hide_index=True)
    plottable = validation.dropna(subset=["Measured ΔP (kPa)", "Predicted ΔP (kPa)"])
    if not plottable.empty:
        import plotly.graph_objects as go
        fig = go.Figure()
        fig.add_trace(go.Bar(x=plottable["Experiment ID"], y=plottable["Measured ΔP (kPa)"], name="Measured", marker_color="#55d6a5"))
        fig.add_trace(go.Bar(x=plottable["Experiment ID"], y=plottable["Predicted ΔP (kPa)"], name="Predicted", marker_color="#4b9dff"))
        fig.update_layout(template="plotly_dark", barmode="group", title="Measured vs predicted pressure drop",
                          xaxis_title="Experiment ID", yaxis_title="Pressure drop (kPa)",
                          paper_bgcolor="#10151c", plot_bgcolor="#10151c", height=370)
        st.plotly_chart(fig, use_container_width=True)
    st.caption("Deviation = |measured - predicted| / measured × 100. Predictions use default material roughness and 70% pump efficiency; this comparison uses water-property interpolation because experiment records store fluid temperature but not a custom-fluid property set.")
