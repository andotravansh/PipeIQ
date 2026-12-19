
from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import plotly.graph_objects as go
import streamlit as st
import streamlit.components.v1 as components

from core.fluid_properties import get_fluid_properties
from core.hydraulic_calculations import calculate_hydraulics
from core.pressure_drop import flow_lpm_to_m3_s, mm_to_m
from core.validation import EngineeringInputError
from visualization.pipe_renderer import render_pipe_html


ROOT = Path(__file__).resolve().parents[1]

MATERIALS = json.loads(
    (ROOT / "data" / "materials.json").read_text(encoding="utf-8")
)


def _pressure_figure(length_m: float, inlet_kpa: float, drop_kpa: float):
    x = [length_m * i / 40 for i in range(41)]
    y = [inlet_kpa - drop_kpa * i / 40 for i in range(41)]

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=x,
            y=y,
            mode="lines",
            name="Static pressure",
            line=dict(color="#4b9dff", width=3),
            fill="tozeroy",
            fillcolor="rgba(75,157,255,.10)"
        )
    )

    fig.update_layout(
        title="Pressure distribution along the pipe",
        xaxis_title="Distance from inlet (m)",
        yaxis_title="Gauge pressure (kPa)",
        template="plotly_dark",
        height=300,
        margin=dict(l=15, r=15, t=48, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,25,34,.65)",
        showlegend=False
    )

    return fig


def _velocity_profile(velocity: float, regime: str):
    r = np.linspace(0, 1, 100)

    if regime == "Laminar":
        u = 2.0 * velocity * (1.0 - r**2)
        note = (
            "Laminar parabolic profile: "
            "u/Umean = 2(1 - (r/R)^2)."
        )

    elif regime == "Turbulent":
        shape = (1.0 - r) ** (1.0 / 7.0)

        # Normalize the radial area-weighted mean velocity.
        mean_shape = 2.0 * np.sum((shape[:-1] * r[:-1] + shape[1:] * r[1:]) * np.diff(r) / 2)
        u = velocity * shape / mean_shape

        note = (
            "Turbulent 1/7th-power approximation, "
            "normalized to the calculated mean velocity."
        )

    else:
        shape = (1.0 - r) ** (1.0 / 7.0)
        mean_shape = 2.0 * np.trapz(shape * r, r)
        u = velocity * shape / mean_shape

        note = (
            "Transitional profile is illustrative; "
            "actual flow is unsteady and not uniquely predicted "
            "by this 1-D model."
        )

    fig = go.Figure()

    fig.add_trace(
        go.Scatter(
            x=u,
            y=r,
            mode="lines",
            name="Axial velocity",
            line=dict(color="#65d9f5", width=3),
            fill="tozerox",
            fillcolor="rgba(101,217,245,.12)"
        )
    )

    fig.update_layout(
        title="Pipe cross-section velocity profile",
        xaxis_title="Local axial velocity (m/s)",
        yaxis_title="Normalized radius (r/R)",
        template="plotly_dark",
        height=300,
        margin=dict(l=15, r=15, t=48, b=15),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(17,25,34,.65)"
    )

    return fig, note


def render():

    st.markdown("## Water Flow Simulation")

    st.caption(
        "Interactive, physics-based visualization of water flow "
        "through a straight circular pipe."
    )

    # ---------------- INPUT PARAMETERS ----------------

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        diameter = st.number_input(
            "Internal diameter (mm)",
            5.0, 500.0, 25.0, 1.0,
            key="wfs_d"
        )

    with c2:
        material = st.selectbox(
            "Pipe material",
            list(MATERIALS),
            key="wfs_mat"
        )

    with c3:
        flow = st.number_input(
            "Flow rate (L/min)",
            0.0, 100000.0, 20.0, 1.0,
            key="wfs_q"
        )

    with c4:
        length = st.number_input(
            "Pipe length (m)",
            0.1, 10000.0, 10.0, 1.0,
            key="wfs_l"
        )

    c5, c6, c7 = st.columns(3)

    with c5:
        temperature = st.number_input(
            "Water temperature (°C)",
            0.0, 100.0, 20.0, 1.0,
            key="wfs_t"
        )

    with c6:
        inlet_kpa = st.number_input(
            "Inlet gauge pressure (kPa)",
            0.0, 100000.0, 250.0, 10.0,
            key="wfs_pin"
        )

    with c7:
        pump_eff = st.slider(
            "Pump efficiency (%)",
            10, 95, 70,
            key="wfs_eta"
        ) / 100.0

    roughness_default = MATERIALS[material]["roughness_m"] * 1000.0

    with st.expander("Advanced settings"):

        roughness_mm = st.number_input(
            "Absolute roughness ε (mm)",
            0.0, 5.0,
            float(roughness_default),
            0.001,
            format="%.4f",
            key="wfs_eps"
        )

        st.caption(
            "Material roughness is a representative default. "
            "Edit it to match the actual pipe grade and condition."
        )

    # ---------------- HYDRAULIC CALCULATIONS ----------------

    try:

        water = get_fluid_properties("Water", temperature)

        result = calculate_hydraulics(
            flow_lpm_to_m3_s(flow),
            mm_to_m(diameter),
            length,
            roughness_mm / 1000.0,
            water,
            pump_eff
        )

    except EngineeringInputError as exc:

        st.error(str(exc))
        return

    drop_kpa = result.pressure_drop_pa / 1000.0
    outlet_kpa = inlet_kpa - drop_kpa

    # ---------------- ANIMATED PIPE ----------------

    st.markdown("### Live pipe-flow visualization")

    components.html(
        render_pipe_html(
            diameter,
            material,
            result.velocity_m_s,
            drop_kpa,
            True,
            length
        ),
        height=330,
        scrolling=False
    )

    st.caption(
        "Particle motion speed is driven by the calculated mean "
        "velocity. The pipe graphic is a 1-D hydraulic illustration, "
        "not CFD."
    )

    # ---------------- PERFORMANCE METRICS ----------------

    m = st.columns(5)

    m[0].metric(
        "Mean velocity",
        f"{result.velocity_m_s:.3f} m/s"
    )

    m[1].metric(
        "Reynolds number",
        f"{result.reynolds_number:,.0f}"
    )

    m[2].metric(
        "Flow regime",
        result.flow_regime
    )

    m[3].metric(
        "Pressure drop",
        f"{drop_kpa:.3f} kPa"
    )

    m[4].metric(
        "Outlet pressure",
        f"{outlet_kpa:.3f} kPa"
    )

    # ---------------- GRAPHS ----------------

    left, right = st.columns(2, gap="large")

    with left:

        st.plotly_chart(
            _pressure_figure(length, inlet_kpa, drop_kpa),
            use_container_width=True,
            key="wfs_pressure"
        )

    with right:

        profile, explanation = _velocity_profile(
            result.velocity_m_s,
            result.flow_regime
        )

        st.plotly_chart(
            profile,
            use_container_width=True,
            key="wfs_profile"
        )

        st.caption(explanation)

    # ---------------- ENGINEERING INTERPRETATION ----------------

    st.markdown("### Engineering interpretation")

    st.write(
        f"At {flow:.2f} L/min through a {diameter:.1f} mm pipe, "
        f"the calculated mean velocity is "
        f"{result.velocity_m_s:.3f} m/s. "
        f"The estimated frictional pressure loss over "
        f"{length:.2f} m is {drop_kpa:.3f} kPa. "
        "Increasing diameter at fixed flow rate increases flow "
        "area and reduces mean velocity; the pressure-loss response "
        "also depends on Reynolds number and relative roughness."
    )

    if outlet_kpa < 0:

        st.warning(
            "The specified inlet gauge pressure is lower than "
            "the calculated frictional pressure drop. The resulting "
            "negative gauge outlet pressure indicates that this "
            "assumed operating point needs review."
        )

    if result.flow_regime == "Transitional":

        st.warning(
            "Transitional flow (Re 2300–4000) is inherently "
            "uncertain; treat the pressure-loss estimate and "
            "profile as approximate."
        )

    elif (
        result.flow_regime == "Turbulent"
        and not result.friction_converged
    ):

        st.error(
            "The turbulent friction-factor solver did not converge. "
            "Do not use this result for design."
        )

    # ---------------- MODEL LIMITATIONS ----------------

    with st.expander("Model assumptions and limitations"):

        st.markdown(
            """
            - Steady, incompressible, single-phase water flow.
            - Straight, constant-diameter circular pipe.
            - Darcy–Weisbach friction loss.
            - Minor losses from fittings and valves are excluded.
            - Pressure profile is shown as a linear frictional-loss distribution.
            - Velocity profile is a laminar parabola or a normalized turbulent 1/7th-power approximation.
            - This is not a CFD solution of the Navier–Stokes equations.
            """
        )
