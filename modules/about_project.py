from __future__ import annotations
import streamlit as st

TEAM = [
    ("Vansh Singh", "1RV25CH037"),
    ("Vansh Bajpai", "1RV25CH036"),
    ("Anudin S Kamath", "1RV25CH005"),
    ("Arjun BK", "1RV25CH008"),
]


def render():
    st.markdown("## About PipeIQ")
    st.markdown("**PipeIQ - Intelligent Pipe Flow Simulation & Optimization Platform** is an academic Mechanical Operations laboratory PBL project developed to study the hydraulic behaviour of straight pipes under controlled operating conditions.")
    st.markdown("### Project scope")
    st.write("The platform combines a physics-based hydraulic calculation engine with interactive visualization, candidate comparison, constraint-based screening and an experimental validation workspace. Its signature module, Diameter Dynamics, links changes in internal diameter to calculated velocity, Reynolds number, frictional loss and pumping-power response.")
    st.markdown("### Project team")
    cols = st.columns(2)
    for i, (name, usn) in enumerate(TEAM):
        with cols[i % 2]:
            st.markdown(f"<div class='credit-card'><div class='credit-role'>PROJECT TEAM</div><div class='credit-name'>{name}</div><div class='credit-id'>{usn}</div></div>", unsafe_allow_html=True)
    st.markdown("### Faculty mentor")
    st.markdown("<div class='mentor-card'><div class='credit-role'>FACULTY MENTOR</div><div class='credit-name'>Dr. P. L. Murlidhara</div><div class='credit-id'>Faculty, Department of Chemical Engineering<br>RV College of Engineering</div></div>", unsafe_allow_html=True)
    st.markdown("### Model assumptions and limitations")
    st.markdown("""- Steady, incompressible, Newtonian flow through a straight, circular, constant-diameter pipe.
- Fully developed flow; uniform pipe diameter and surface condition along the length.
- Fluid properties are constant along the pipe. Water properties are interpolated from representative tabulated values at 1 atm.
- Darcy friction factor is used throughout. The Fanning friction factor is one quarter of the Darcy factor.
- Transitional flow (Re 2300-4000) is intrinsically uncertain; the displayed friction factor is a linear endpoint interpolation used only as a screening estimate.
- Minor losses, fittings, valves, elevation, entrance/exit losses, heat transfer, compressibility, cavitation and pump curves are excluded.
- No Navier-Stokes equations are solved. Flow animation and profiles are explanatory visualizations driven by the calculated 1-D hydraulic state.
- Pipe roughness defaults are representative literature values and should be replaced with manufacturer or measured data where available.
""")
    st.markdown("### Technical references")
    st.markdown("""1. USDA Natural Resources Conservation Service, *National Engineering Handbook, Part 636 - Chapter 4: Pipe Flow*, 2022. Darcy friction factor, Colebrook-White relation and Swamee-Jain approximation.
2. David D. Apsley, University of Manchester, *Hydraulics 2: Flow in Pipes and Channels*, lecture notes. Discussion of laminar, transitional and turbulent flow, relative roughness and Colebrook-White.
3. TiSoft, *Absolute Pipe Roughness*, representative surface roughness table for common pipe materials.
4. University of Warwick, School of Engineering, *Physical Properties of Fluids* handout, tabulated density and viscosity of water at 1 atm.
5. Colebrook, C. F. and White, C. M. (1937), experimental work underlying the Colebrook-White friction relation. For design use, verify the governing correlation against the applicable standard or current technical handbook.
""")
    st.caption("This software is an educational PBL simulation and is not a substitute for a pressure-piping code check, certified hydraulic design, manufacturer data or professional engineering review.")
