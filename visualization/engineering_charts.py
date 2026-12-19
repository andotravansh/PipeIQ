"""Interactive Plotly chart builders used across PipeIQ."""
from __future__ import annotations
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from core.friction_factor import darcy_friction_factor, colebrook_white

DARK = "plotly_dark"


def style(fig, height=360, title=None, x_title=None, y_title=None):
    fig.update_layout(template=DARK, height=height, margin=dict(l=35,r=20,t=55,b=45),
                      paper_bgcolor="#10151c", plot_bgcolor="#10151c", title=title,
                      xaxis_title=x_title, yaxis_title=y_title, hovermode="x unified")
    return fig


def dataframe_bar(frame: pd.DataFrame, x: str, y: str, title: str, y_title: str):
    fig = go.Figure(go.Bar(x=frame[x].astype(str), y=frame[y], marker_color="#4cc9f0",
                           hovertemplate="%{x}<br>%{y:.5g}<extra></extra>"))
    return style(fig, 340, title, x, y_title)


def diameter_sweep_figure(frame: pd.DataFrame, y: str, y_title: str, title: str):
    fig = go.Figure()
    for material, group in frame.groupby("Material"):
        fig.add_trace(go.Scatter(x=group["Diameter (mm)"], y=group[y], mode="lines+markers", name=material))
    return style(fig, 370, title, "Internal diameter (mm)", y_title)


def flow_sweep_figure(frame: pd.DataFrame, x: str, y: str, title: str, y_title: str):
    fig = go.Figure(go.Scatter(x=frame[x], y=frame[y], mode="lines+markers", line=dict(color="#4b9dff", width=3)))
    return style(fig, 360, title, "Volumetric flow rate (L/min)", y_title)


def friction_reynolds_figure(selected_relative_roughness: float = 0.0001):
    re_values = np.logspace(2, 8, 150)
    f_lam = 64.0 / re_values[re_values < 2300]
    fig = go.Figure()
    lam_re = re_values[re_values < 2300]
    fig.add_trace(go.Scatter(x=lam_re, y=f_lam, mode="lines", name="Laminar 64/Re",
                             line=dict(color="#58d6a5", width=2)))
    tr_re = np.linspace(2300, 4000, 35)
    tr_f = [darcy_friction_factor(float(r), selected_relative_roughness).darcy_friction_factor for r in tr_re]
    fig.add_trace(go.Scatter(x=tr_re, y=tr_f, mode="lines", name="Transitional estimate",
                             line=dict(color="#f3bb5b", width=3, dash="dash")))
    for rr in sorted(set([0.0, 1e-5, 1e-4, 1e-3, 1e-2, selected_relative_roughness])):
        turbulent_re = np.logspace(np.log10(4000), 8, 100)
        vals = [colebrook_white(float(r), rr)[0] for r in turbulent_re]
        name = f"ε/D = {rr:g}" + (" (selected)" if abs(rr-selected_relative_roughness)<1e-12 else "")
        fig.add_trace(go.Scatter(x=turbulent_re, y=vals, mode="lines", name=name,
                                 line=dict(width=3 if "selected" in name else 1.3)))
    fig.add_vrect(x0=2300, x1=4000, fillcolor="#f3bb5b", opacity=0.10, line_width=0,
                  annotation_text="Transition", annotation_position="top left")
    fig.update_xaxes(type="log", title="Reynolds number, Re (-)")
    fig.update_yaxes(type="log", title="Darcy friction factor, f (-)")
    return style(fig, 520, "Moody-style friction-factor map", "Reynolds number", "Darcy friction factor")


def relative_roughness_figure(materials: dict, diameter_m: float):
    names, values = [], []
    for name, props in materials.items():
        names.append(name)
        values.append(props["roughness_m"] / diameter_m)
    fig = go.Figure(go.Bar(x=names, y=values, marker_color="#9c7cf4",
                           hovertemplate="%{x}<br>ε/D = %{y:.4g}<extra></extra>"))
    return style(fig, 340, "Relative roughness by material", "Pipe material", "Relative roughness, ε/D (-)")
