from __future__ import annotations
import streamlit as st
from core.storage import list_configurations, list_experiments


def render():
    st.markdown("## Engineering workspace")
    st.markdown("A physics-based workstation for investigating straight-pipe hydraulic performance.")
    st.markdown("""<div class='hero-panel'><div class='hero-kicker'>PIPEIQ / HYDRAULIC DESIGN</div>
    <div class='hero-title'>Understand the trade-off.<br><span>Design the flow path.</span></div>
    <div class='hero-copy'>Change pipe diameter, surface roughness and operating conditions. PipeIQ calculates the hydraulic response and turns it into comparable engineering evidence.</div>
    <div class='hero-flow'><div class='node'>FLOW INPUT</div><div class='flow-line'></div><div class='node active'>HYDRAULIC MODEL</div><div class='flow-line'></div><div class='node'>ENGINEERING DECISION</div></div></div>""", unsafe_allow_html=True)
    st.markdown("### Platform modules")
    cols = st.columns(3)
    cards = [
        ("01", "Diameter Dynamics", "Interactive pipe geometry, velocity-linked flow animation, pressure profile and radial velocity model."),
        ("02", "Comparison Engine", "Hold operating conditions constant and compare candidate diameters, materials or mixed configurations."),
        ("03", "Smart Pipe Selector", "Screen candidates against a pressure-drop constraint and rank feasible designs by engineering objective."),
        ("04", "Pressure & Velocity", "Explore diameter and flow sweeps, friction behaviour and a Moody-style reference chart."),
        ("05", "Experimental Lab", "Store actual laboratory observations and compare measured pressure drop with the model."),
        ("06", "Engineering Report", "Generate a downloadable report containing assumptions, inputs, equations and calculated results."),
    ]
    for i, (num, title, desc) in enumerate(cards):
        with cols[i % 3]:
            st.markdown(f"<div class='module-tile'><div class='tile-num'>{num}</div><div class='tile-title'>{title}</div><div class='tile-copy'>{desc}</div></div>", unsafe_allow_html=True)
    st.markdown("### The engineering relationship")
    st.markdown(r"""For a fixed volumetric flow rate, reducing internal diameter increases mean velocity as \(v=4Q/(\pi D^2)\). The velocity increase raises the dynamic-pressure term, while diameter also changes Reynolds number, relative roughness and the length-to-diameter ratio. Consequently, straight-pipe friction loss can change sharply with diameter. Surface roughness enters the turbulent friction-factor calculation through \(\varepsilon/D\); the material label alone is not a hydraulic property.""")
    st.info("Model boundary: steady, incompressible, fully developed flow in a straight circular pipe. Fittings, elevation changes, developing-flow effects, compressibility, heat transfer and pump/network curves are not included in the base model.")
    c1, c2 = st.columns(2)
    with c1:
        st.markdown("#### Saved configurations")
        configs = list_configurations()
        st.dataframe(configs.head(6), use_container_width=True, hide_index=True) if not configs.empty else st.caption("No configurations saved yet. Save one from Diameter Dynamics.")
    with c2:
        st.markdown("#### Experimental records")
        experiments = list_experiments()
        st.metric("Stored lab observations", len(experiments))
        st.caption("Only user-entered or imported measurements are stored as experimental data. No readings are pre-populated.")
