from __future__ import annotations
import streamlit as st
from modules import (
    overview,
    diameter_dynamics,
    water_flow_simulation,
    pipe_comparison,
    pressure_analysis,
    smart_pipe_selector,
    experimental_lab,
    report_generator,
    about_project
)

st.set_page_config(page_title="PipeIQ | Engineering Workspace", layout="wide", initial_sidebar_state="expanded")

st.markdown("""<style>
:root{--bg:#0b1016;--panel:#111922;--panel2:#151f29;--border:#253341;--text:#e7eef4;--muted:#95a8b8;--cyan:#65d9f5;--blue:#4b9dff;--green:#55d6a5;--orange:#f3a65b;--purple:#a48aff}
html,body,[class*="css"]{font-family:'Manrope',Segoe UI,sans-serif}
.stApp{background:radial-gradient(ellipse at 12% 0%,rgba(40,83,108,.18),transparent 34%),var(--bg);color:var(--text)}
[data-testid="stHeader"]{background:rgba(11,16,22,.92)}
[data-testid="stSidebar"]{background:#0e151d;border-right:1px solid var(--border)}
[data-testid="stSidebar"] .block-container{padding-top:1.4rem}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p{color:var(--muted)}
.block-container{padding-top:3.2rem;padding-bottom:3rem;max-width:1500px}
h1,h2,h3{letter-spacing:-.035em;color:#edf4f8}
h2{font-size:1.55rem!important;font-weight:750!important;margin-top:.3rem!important}
h3{font-size:1.08rem!important;font-weight:700!important}
p,li{color:#bdcad4}
small,.stCaption{color:var(--muted)!important}
[data-testid="stMetric"]{background:linear-gradient(145deg,#141e28,#101820);border:1px solid var(--border);padding:13px 15px;border-radius:8px}
[data-testid="stMetricLabel"]{color:#91a5b4!important;font-size:.72rem!important;text-transform:uppercase;letter-spacing:.08em}
[data-testid="stMetricValue"]{color:#edf6fb!important;font-weight:750}
[data-testid="stMetricDelta"]{font-size:.72rem}
.stButton>button,.stDownloadButton>button{border:1px solid #314354;border-radius:6px;background:#162432;color:#e9f5fb;font-weight:650;transition:all .16s ease}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:var(--cyan);color:var(--cyan);background:#1a2d3b}
.stButton>button[kind="primary"],.stFormSubmitButton>button{background:#1b91b3;border:1px solid #2bb7d4;color:#fff}
[data-testid="stTextInput"] input,[data-testid="stNumberInput"] input,[data-testid="stSelectbox"] div,[data-testid="stTextArea"] textarea{background:#101923;color:#e7eef4}
[data-baseweb="select"]>div{background:#101923;border-color:#2b3c4a}
[data-testid="stExpander"]{background:#101820;border:1px solid var(--border);border-radius:7px}
[data-testid="stDataFrame"]{border:1px solid var(--border);border-radius:7px;overflow:hidden}
hr{border-color:#263441!important}
.hero-panel{background:linear-gradient(105deg,#121d27,#0f1821 70%);border:1px solid #2a3a48;border-radius:10px;padding:28px 30px;margin:8px 0 26px;position:relative;overflow:hidden}
.hero-panel:after{content:'';position:absolute;right:-80px;top:-110px;width:380px;height:300px;border:1px solid rgba(101,217,245,.16);border-radius:50%;box-shadow:0 0 0 35px rgba(101,217,245,.025),0 0 0 75px rgba(101,217,245,.02)}
.hero-kicker,.tile-num,.credit-role{font:500 .68rem 'DM Mono',monospace;color:var(--cyan);letter-spacing:.16em}
.hero-title{font-size:2.15rem;font-weight:800;line-height:1.15;letter-spacing:-.055em;margin:16px 0 12px;color:#edf5f9}
.hero-title span{color:#63d7f0}
.hero-copy{max-width:660px;color:#aabac6;font-size:.92rem;line-height:1.7}
.hero-flow{display:flex;align-items:center;gap:10px;margin-top:26px;max-width:760px;position:relative;z-index:1}
.node{border:1px solid #334654;background:#111c26;padding:9px 12px;border-radius:5px;font:500 .63rem 'DM Mono',monospace;letter-spacing:.06em;color:#9fb2c0;white-space:nowrap}
.node.active{border-color:#3e9bb5;color:#7ce5fa;background:#132a35}.flow-line{height:1px;background:#3d7181;flex:1;min-width:18px}
.module-tile{min-height:155px;background:#111a23;border:1px solid #293845;border-radius:8px;padding:17px;margin-bottom:13px;transition:transform .15s,border .15s}
.module-tile:hover{transform:translateY(-2px);border-color:#447084}.tile-title{font-weight:750;color:#eaf2f7;margin:12px 0 7px;font-size:.95rem}.tile-copy{color:#92a5b4;font-size:.79rem;line-height:1.55}
.credit-card,.mentor-card{background:#111a23;border:1px solid #293845;border-radius:8px;padding:16px;margin-bottom:10px}
.credit-name{font-size:1rem;font-weight:750;color:#eaf2f7;margin-top:8px}.credit-id{font: .78rem 'DM Mono',monospace;color:#91a8b7;margin-top:3px}
.mentor-card{max-width:520px;border-left:3px solid #65d9f5}
</style>""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("<div style='font:500 .7rem DM Mono,monospace;letter-spacing:.18em;color:#65d9f5'>PIPEIQ / RVCE</div><div style='font-size:1.55rem;font-weight:800;letter-spacing:-.05em;color:#edf5f9;margin-top:5px'>Engineering<br>Workspace</div>", unsafe_allow_html=True)
    st.markdown("<div style='height:1px;background:#263441;margin:18px 0'></div>", unsafe_allow_html=True)
    page = st.radio(
    "NAVIGATION",
    [
        "Overview",
        "Diameter Dynamics",
        "Water Flow Simulation",
        "Comparison Engine",
        "Pressure & Velocity Analysis",
        "Smart Pipe Selector",
        "Experimental Lab",
        "Engineering Report",
        "About Project"
    ],
    label_visibility="visible"
)
    st.markdown("<div style='height:1px;background:#263441;margin:18px 0'></div>", unsafe_allow_html=True)
    st.markdown("<div style='font:500 .62rem DM Mono,monospace;color:#678091;letter-spacing:.12em'>MECHANICAL OPERATIONS PBL</div><div style='font-size:.78rem;color:#a4b5c1;margin-top:6px'>Chemical Engineering<br>RV College of Engineering</div>", unsafe_allow_html=True)

st.markdown("<div style='display:flex;align-items:center;gap:12px;margin-bottom:2px'><span style='width:8px;height:8px;border-radius:50%;background:#65d9f5;box-shadow:0 0 12px #65d9f5'></span><span style='font-size:1.4rem;font-weight:800;letter-spacing:-.04em;color:#edf5f9'>PipeIQ | Engineering Workspace</span></div><div style='font-size:.78rem;color:#8fa5b4;letter-spacing:.04em;margin-left:20px'>Intelligent Pipe Flow Simulation &amp; Optimization</div>", unsafe_allow_html=True)
st.markdown("<div style='height:1px;background:#263441;margin:18px 0 24px'></div>", unsafe_allow_html=True)

routes = {
    "Overview": overview.render,
    "Diameter Dynamics": diameter_dynamics.render,
    "Comparison Engine": pipe_comparison.render,
    "Pressure & Velocity Analysis": pressure_analysis.render,
    "Smart Pipe Selector": smart_pipe_selector.render,
    "Experimental Lab": experimental_lab.render,
    "Engineering Report": report_generator.render,
    "Water Flow Simulation": water_flow_simulation.render,
    "About Project": about_project.render,
}
routes[page]()
