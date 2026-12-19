from __future__ import annotations
from io import BytesIO
from datetime import datetime
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
                                Image, PageBreak, KeepTogether)
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfbase import pdfmetrics
from core.hydraulic_calculations import HydraulicResult, calculate_hydraulics
from core.fluid_properties import FluidProperties

TEAM = [
    "Anudin S Kamath - 1RV25CH005",
    "Vansh Bajpai - 1RV25CH036",
    "Vansh Singh - 1RV25CH037",
    "Arjun BK - 1RV25CH008",
]
MENTOR = "Dr. P. L. Murlidhara, Faculty, Department of Chemical Engineering, RV College of Engineering"


def _make_chart(result: HydraulicResult) -> bytes:
    x = [0, 0.25, 0.5, 0.75, 1.0]
    p = [result.pressure_drop_pa * (1-v) / 1000 for v in x]
    buffer = BytesIO()
    fig, ax = plt.subplots(figsize=(6.2, 2.5))
    ax.plot([v*100 for v in x], p, linewidth=2.5, marker="o")
    ax.set_xlabel("Pipe length (%)")
    ax.set_ylabel("Pressure above outlet (kPa)")
    ax.set_title("Modelled frictional pressure decrease")
    ax.grid(True, alpha=0.25)
    fig.tight_layout()
    fig.savefig(buffer, format="png", dpi=180, transparent=False)
    plt.close(fig)
    buffer.seek(0)
    return buffer.getvalue()



def _make_diameter_sweep_chart(result: HydraulicResult, length_m: float) -> bytes:
    """Build model-calculated pressure-drop/velocity curves for the report case."""
    d_min = max(5.0, result.diameter_m * 1000 * 0.45, result.absolute_roughness_m * 20000.0)
    d_max = max(60.0, result.diameter_m * 1000 * 1.8, d_min * 1.2)
    diameters_mm = [d_min + i * (d_max - d_min) / 35 for i in range(36)]
    fluid = FluidProperties("Report fluid", 20.0, result.density_kg_m3, result.viscosity_pa_s,
                            "Properties held constant for report parametric sweep")
    pressure, velocity = [], []
    for d_mm in diameters_mm:
        sweep_result = calculate_hydraulics(result.flow_rate_m3_s, d_mm/1000.0, length_m,
                                            result.absolute_roughness_m, fluid, result.pump_efficiency)
        pressure.append(sweep_result.pressure_drop_pa/1000.0)
        velocity.append(sweep_result.velocity_m_s)
    buffer = BytesIO()
    fig, ax1 = plt.subplots(figsize=(6.2, 2.8))
    ax1.plot(diameters_mm, pressure, color="#276a9b", linewidth=2.4, label="Pressure drop")
    ax1.set_xlabel("Internal diameter (mm)")
    ax1.set_ylabel("Pressure drop (kPa)", color="#276a9b")
    ax1.grid(True, alpha=0.23)
    ax2 = ax1.twinx()
    ax2.plot(diameters_mm, velocity, color="#24845d", linewidth=2.1, linestyle="--", label="Mean velocity")
    ax2.set_ylabel("Mean velocity (m/s)", color="#24845d")
    ax1.set_title("Calculated diameter sensitivity at fixed flow and roughness")
    fig.tight_layout()
    fig.savefig(buffer, format="png", dpi=180, transparent=False)
    plt.close(fig)
    buffer.seek(0)
    return buffer.getvalue()


def build_engineering_report(inputs: dict, result: HydraulicResult,
                             experiment: dict | None = None,
                             comparison_rows: list[dict] | None = None,
                             experiment_prediction: HydraulicResult | None = None) -> bytes:
    buffer = BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4, rightMargin=18*mm, leftMargin=18*mm,
                            topMargin=17*mm, bottomMargin=18*mm,
                            title="PipeIQ Engineering Simulation Report",
                            author="PipeIQ - RV College of Engineering")
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name="PipeTitle", parent=styles["Title"], fontName="Helvetica-Bold",
                              fontSize=20, leading=25, textColor=colors.HexColor("#172c3b"), alignment=TA_LEFT, spaceAfter=4))
    styles.add(ParagraphStyle(name="PipeSubtitle", parent=styles["Normal"], fontSize=9,
                              textColor=colors.HexColor("#526675"), spaceAfter=12))
    styles.add(ParagraphStyle(name="Section", parent=styles["Heading2"], fontSize=12,
                              textColor=colors.HexColor("#14506c"), spaceBefore=10, spaceAfter=6))
    styles.add(ParagraphStyle(name="SmallNote", parent=styles["Normal"], fontSize=8,
                              leading=11, textColor=colors.HexColor("#526675")))
    story = []
    story.append(Paragraph("PipeIQ | Engineering Simulation Report", styles["PipeTitle"]))
    story.append(Paragraph("Intelligent Pipe Flow Simulation & Optimization Platform | Mechanical Operations PBL", styles["PipeSubtitle"]))
    story.append(Paragraph(f"Generated: {datetime.now().strftime('%d %B %Y, %H:%M')} (local workstation time)", styles["SmallNote"]))
    story.append(Spacer(1, 5*mm))
    story.append(Paragraph("Project information", styles["Section"]))
    project_data = [["Institution", "RV College of Engineering"], ["Department", "Chemical Engineering"],
                    ["Core module", "Diameter Dynamics"], ["Faculty mentor", MENTOR],
                    ["Team", "\n".join(TEAM)]]
    project_table = Table(project_data, colWidths=[35*mm, 135*mm])
    project_table.setStyle(TableStyle([
        ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#eaf1f5")),
        ("TEXTCOLOR", (0,0), (-1,-1), colors.HexColor("#182a36")),
        ("GRID", (0,0), (-1,-1), 0.4, colors.HexColor("#ccd6dd")),
        ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
        ("FONTNAME", (1,0), (1,-1), "Helvetica"),
        ("FONTSIZE", (0,0), (-1,-1), 8),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 7), ("RIGHTPADDING", (0,0), (-1,-1), 7),
        ("TOPPADDING", (0,0), (-1,-1), 6), ("BOTTOMPADDING", (0,0), (-1,-1), 6),
    ]))
    story.append(project_table)
    story.append(Paragraph("Simulation inputs", styles["Section"]))
    input_rows = [
        ["Parameter", "Value"],
        ["Fluid", str(inputs.get("fluid_name", "Water"))],
        ["Fluid temperature", f"{inputs.get('temperature_c', 20):.2f} °C"],
        ["Density", f"{result.density_kg_m3:.3f} kg/m³"],
        ["Dynamic viscosity", f"{result.viscosity_pa_s:.6g} Pa·s"],
        ["Volumetric flow rate", f"{result.flow_rate_m3_s*60000:.4f} L/min"],
        ["Internal diameter", f"{result.diameter_m*1000:.3f} mm"],
        ["Pipe material", str(inputs.get("material", "User-defined material"))],
        ["Absolute roughness", f"{result.absolute_roughness_m*1000:.5f} mm"],
        ["Straight pipe length", f"{inputs.get('length_m', 0):.3f} m"],
        ["Pump efficiency", f"{result.pump_efficiency*100:.1f} %"],
    ]
    tbl = Table(input_rows, colWidths=[72*mm, 98*mm], repeatRows=1)
    tbl.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17384b")),
                             ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                             ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#cbd5dc")),
                             ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f4f7f9")]),
                             ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                             ("FONTSIZE", (0,0), (-1,-1), 8), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
                             ("LEFTPADDING", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 5),
                             ("BOTTOMPADDING", (0,0), (-1,-1), 5)]))
    story.append(tbl)
    story.append(PageBreak())
    story.append(Paragraph("Governing equations", styles["Section"]))
    equations = [
        "Area: A = πD²/4; average velocity: v = Q/A; Reynolds number: Re = ρvD/μ.",
        "Relative roughness: ε/D. Laminar Darcy factor: f = 64/Re. Turbulent Darcy factor: iterative Colebrook-White.",
        "Darcy-Weisbach pressure loss: ΔP = f(L/D)(ρv²/2); head loss: h_f = ΔP/(ρg).",
        "Hydraulic power: P_h = ΔP Q; estimated shaft power: P_shaft = P_h/η.",
    ]
    for eq in equations: story.append(Paragraph("• " + eq, styles["BodyText"]))
    story.append(Paragraph("Calculated results", styles["Section"]))
    result_rows = [["Output", "Calculated value"],
                   ["Cross-sectional area", f"{result.area_m2:.7g} m²"],
                   ["Average velocity", f"{result.velocity_m_s:.5f} m/s"],
                   ["Reynolds number", f"{result.reynolds_number:.2f}"],
                   ["Flow regime", result.flow_regime],
                   ["Relative roughness", f"{result.relative_roughness:.6g}"],
                   ["Darcy friction factor", f"{result.friction_factor_darcy:.6f}"],
                   ["Friction method", result.friction_method],
                   ["Pressure drop", f"{result.pressure_drop_pa/1000:.5f} kPa"],
                   ["Head loss", f"{result.head_loss_m:.6f} m"],
                   ["Hydraulic power", f"{result.hydraulic_power_w:.5f} W"],
                   ["Pump shaft power", f"{result.shaft_power_w:.5f} W"]]
    out_tbl = Table(result_rows, colWidths=[72*mm, 98*mm], repeatRows=1)
    out_tbl.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17384b")),
                                 ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                                 ("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#cbd5dc")),
                                 ("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, colors.HexColor("#f4f7f9")]),
                                 ("FONTNAME", (0,0), (-1,0), "Helvetica-Bold"),
                                 ("FONTSIZE", (0,0), (-1,-1), 8), ("LEFTPADDING", (0,0), (-1,-1), 7),
                                 ("TOPPADDING", (0,0), (-1,-1), 5), ("BOTTOMPADDING", (0,0), (-1,-1), 5)]))
    story.append(KeepTogether([out_tbl]))
    chart_bytes = _make_chart(result)
    sweep_chart_bytes = _make_diameter_sweep_chart(result, float(inputs.get("length_m", 1.0)))
    story.append(Spacer(1, 5*mm))
    story.append(Image(BytesIO(chart_bytes), width=145*mm, height=48*mm))
    story.append(Spacer(1, 2*mm))
    story.append(Image(BytesIO(sweep_chart_bytes), width=145*mm, height=54*mm))
    story.append(Paragraph("The diameter sensitivity plot is generated by rerunning the hydraulic model over a range of candidate diameters while holding flow, fluid properties, roughness and pipe length constant.", styles["SmallNote"]))
    if experiment:
        exp_dp = float(experiment["inlet_pressure_kpa"]) - float(experiment["outlet_pressure_kpa"])
        pred_dp = experiment_prediction.pressure_drop_pa/1000 if experiment_prediction is not None else None
        deviation = abs(exp_dp-pred_dp)/abs(exp_dp)*100 if exp_dp > 0 and pred_dp is not None else None
        exp_rows = [["Experiment ID", str(experiment.get("experiment_id", ""))],
                    ["Recorded pipe / flow", f"{experiment.get('material','')} | {float(experiment.get('diameter_mm',0)):.2f} mm ID | {float(experiment.get('flow_lpm',0)):.3f} L/min"],
                    ["Recorded pipe length / temperature", f"{float(experiment.get('length_m',0)):.3f} m | {float(experiment.get('temperature_c',0)):.2f} °C"],
                    ["Recorded inlet / outlet pressure", f"{float(experiment.get('inlet_pressure_kpa',0)):.5f} / {float(experiment.get('outlet_pressure_kpa',0)):.5f} kPa"],
                    ["Measured pressure drop", f"{exp_dp:.5f} kPa"],
                    ["Theoretical pressure drop for recorded experiment", f"{pred_dp:.5f} kPa" if pred_dp is not None else "Not calculated (no default roughness model for this material)"],
                    ["Absolute percentage deviation", f"{deviation:.3f} %" if deviation is not None else ("Not defined (zero measured ΔP)" if exp_dp == 0 else "Not calculated")],
                    ["Observation notes", str(experiment.get("observation_notes", ""))]]
        exp_tbl = Table(exp_rows, colWidths=[72*mm, 98*mm])
        exp_tbl.setStyle(TableStyle([("GRID", (0,0), (-1,-1), 0.35, colors.HexColor("#cbd5dc")),
                                     ("BACKGROUND", (0,0), (0,-1), colors.HexColor("#eaf1f5")),
                                     ("FONTNAME", (0,0), (0,-1), "Helvetica-Bold"),
                                     ("FONTSIZE", (0,0), (-1,-1), 8), ("VALIGN", (0,0), (-1,-1), "TOP"),
                                     ("LEFTPADDING", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 5),
                                     ("BOTTOMPADDING", (0,0), (-1,-1), 5)]))
        story.append(KeepTogether([
            Paragraph("Experimental validation", styles["Section"]),
            exp_tbl,
            Paragraph("The experimental record is user-entered. Its theoretical comparison is recalculated using that record’s geometry, flow, temperature and default material roughness; deviations may arise from fittings, pressure-tap location, flow measurement uncertainty, pipe condition and model limitations.", styles["SmallNote"])
        ]))
    if comparison_rows:
        story.append(Paragraph("Configuration comparison", styles["Section"]))
        headers = ["Material", "ID (mm)", "Velocity (m/s)", "ΔP (kPa)", "Shaft power (W)"]
        data = [headers]
        for row in comparison_rows[:12]:
            data.append([str(row.get("Material", "")), f"{float(row.get('Diameter (mm)',0)):.1f}",
                         f"{float(row.get('Velocity (m/s)',0)):.3f}", f"{float(row.get('Pressure drop (kPa)',0)):.4f}",
                         f"{float(row.get('Shaft power (W)',0)):.3f}"])
        cmp_tbl = Table(data, colWidths=[35*mm, 23*mm, 35*mm, 32*mm, 38*mm], repeatRows=1)
        cmp_tbl.setStyle(TableStyle([("BACKGROUND", (0,0), (-1,0), colors.HexColor("#17384b")),
                                     ("TEXTCOLOR", (0,0), (-1,0), colors.white),
                                     ("GRID", (0,0), (-1,-1), 0.3, colors.HexColor("#cbd5dc")),
                                     ("FONTSIZE", (0,0), (-1,-1), 7), ("TOPPADDING", (0,0), (-1,-1), 5),
                                     ("BOTTOMPADDING", (0,0), (-1,-1), 5)]))
        story.append(cmp_tbl)
    story.append(Paragraph("Engineering observations & limitations", styles["Section"]))
    notes = [
        f"The flow state is classified as {result.flow_regime}. Friction factor method: {result.friction_method}.",
        "Transitional flow is estimated by interpolation and is not a universally reliable correlation. Interpret its pressure-loss result cautiously.",
        "The model assumes steady, incompressible, Newtonian flow in a straight, circular, constant-diameter pipe with fully developed velocity profile and constant fluid properties along the run.",
        "Minor losses from fittings/valves, elevation head, entrance/exit effects, pipe ageing, cavitation, heat transfer and pump-system curves are excluded.",
        "The roughness value is a representative editable assumption; use measured or manufacturer-specified internal roughness for design work.",
    ]
    for note in notes: story.append(Paragraph("• " + note, styles["BodyText"]))
    story.append(Paragraph("How to interpret the response", styles["Section"]))
    interpretations = [
        "At fixed flow rate, diameter changes both area and mean velocity; the velocity-squared term makes pressure loss especially sensitive to bore size.",
        "For turbulent flow, roughness acts through relative roughness ε/D and the Colebrook-White friction factor. A named pipe material does not uniquely determine its wall condition.",
        "Hydraulic power is the rate of energy dissipated by the modelled pressure loss. Shaft power is higher when pump efficiency is below unity.",
        "The pressure profile assumes a uniform straight run. A real system with fittings, elevation changes or varying diameters requires additional terms and boundary conditions.",
    ]
    for note in interpretations: story.append(Paragraph("• " + note, styles["BodyText"]))
    story.append(Paragraph("Conclusion", styles["Section"]))
    story.append(Paragraph(f"For the specified straight-pipe operating case, PipeIQ predicts a mean velocity of {result.velocity_m_s:.4f} m/s and a frictional pressure drop of {result.pressure_drop_pa/1000:.4f} kPa. The result should be used as an educational hydraulic estimate and checked against laboratory data and applicable design standards before real-world use.", styles["BodyText"]))

    def footer(canvas, doc_obj):
        canvas.saveState()
        canvas.setStrokeColor(colors.HexColor("#cbd5dc"))
        canvas.line(18*mm, 14*mm, A4[0]-18*mm, 14*mm)
        canvas.setFont("Helvetica", 7)
        canvas.setFillColor(colors.HexColor("#61727f"))
        canvas.drawString(18*mm, 9*mm, "PipeIQ | RV College of Engineering | Academic PBL model")
        canvas.drawRightString(A4[0]-18*mm, 9*mm, f"Page {doc_obj.page}")
        canvas.restoreState()
    doc.build(story, onFirstPage=footer, onLaterPages=footer)
    buffer.seek(0)
    return buffer.getvalue()


def render():
    import json
    from pathlib import Path
    import streamlit as st
    from core.fluid_properties import get_fluid_properties
    from core.hydraulic_calculations import calculate_hydraulics
    from core.pressure_drop import flow_lpm_to_m3_s, mm_to_m
    from core.storage import list_experiments
    ROOT = Path(__file__).resolve().parents[1]
    materials = json.loads((ROOT / "data" / "materials.json").read_text(encoding="utf-8"))
    st.markdown("## Engineering report generator")
    st.caption("Build a PDF from one selected model case. Experimental validation is included only when a saved observation is selected.")
    with st.form("pdf_report_form"):
        c1,c2,c3 = st.columns(3)
        material = c1.selectbox("Pipe material", list(materials), key="pdf_mat")
        diameter = c2.number_input("Internal diameter (mm)", min_value=0.1, value=20.0, key="pdf_d")
        length = c3.number_input("Straight pipe length (m)", min_value=0.1, value=10.0, key="pdf_l")
        c4,c5,c6 = st.columns(3)
        flow = c4.number_input("Flow rate (L/min)", min_value=0.0, value=10.0, key="pdf_q")
        temp = c5.number_input("Fluid temperature (°C)", min_value=0.0, max_value=100.0, value=20.0, key="pdf_t")
        eta = c6.slider("Pump efficiency (%)", 10, 95, 70, key="pdf_eta")/100
        fluid_choice = st.selectbox("Fluid", ["Water", "Custom liquid"], key="pdf_fluid_choice")
        if fluid_choice == "Custom liquid":
            custom_name = st.text_input("Fluid name", "Custom liquid", key="pdf_fluid_name")
            custom_rho = st.number_input("Density (kg/m³)", min_value=0.001, value=1000.0, key="pdf_fluid_rho")
            custom_mu = st.number_input("Dynamic viscosity (Pa·s)", min_value=0.000001, value=0.001, format="%.6f", key="pdf_fluid_mu")
        else:
            custom_name, custom_rho, custom_mu = "Water", None, None
        records = list_experiments()
        choices = ["No experimental record"] + records["experiment_id"].astype(str).tolist() if not records.empty else ["No experimental record"]
        experiment_choice = st.selectbox("Optional experimental record", choices)
        submitted = st.form_submit_button("Generate PDF report", type="primary", use_container_width=True)
    if not submitted:
        st.info("The PDF contains project and team credits, model inputs, governing equations, calculated quantities, a pressure profile, a calculated diameter-sensitivity graph, assumptions, limitations and conclusion.")
        return
    fluid_name = custom_name if fluid_choice == "Custom liquid" else "Water"
    fluid = get_fluid_properties(fluid_name, temp, custom_rho, custom_mu)
    result = calculate_hydraulics(flow_lpm_to_m3_s(flow), mm_to_m(diameter), length,
                                  materials[material]["roughness_m"], fluid, eta)
    experiment = None
    experiment_prediction = None
    if experiment_choice != "No experimental record" and not records.empty:
        record = records[records["experiment_id"].astype(str) == experiment_choice].iloc[0]
        experiment = record.to_dict()
        exp_material = str(experiment.get("material", ""))
        if exp_material in materials:
            exp_fluid = get_fluid_properties("Water", float(experiment["temperature_c"]))
            experiment_prediction = calculate_hydraulics(
                flow_lpm_to_m3_s(float(experiment["flow_lpm"])),
                mm_to_m(float(experiment["diameter_mm"])),
                float(experiment["length_m"]), materials[exp_material]["roughness_m"], exp_fluid, 0.70)
    try:
        pdf = build_engineering_report({"material": material, "length_m": length,
                                        "temperature_c": temp, "fluid_name": fluid_name},
                                        result, experiment, experiment_prediction=experiment_prediction)
    except Exception as exc:
        st.error(f"PDF generation failed: {exc}"); return
    st.success("PDF report generated successfully.")
    st.download_button("Download PipeIQ engineering report (PDF)", data=pdf,
                        file_name="PipeIQ_Engineering_Report.pdf", mime="application/pdf", use_container_width=True)
