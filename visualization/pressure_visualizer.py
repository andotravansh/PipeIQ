"""Pressure distribution chart for a straight pipe."""
from __future__ import annotations
import plotly.graph_objects as go
from core.pressure_drop import pressure_profile


def pressure_distribution_figure(length_m: float, inlet_pressure_kpa: float, pressure_drop_kpa: float):
    x, p = pressure_profile(length_m, inlet_pressure_kpa * 1000.0, pressure_drop_kpa * 1000.0, 70)
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=p/1000.0, mode="lines", name="Static pressure",
                             line=dict(color="#4b9dff", width=3), fill="tozeroy"))
    fig.add_trace(go.Scatter(x=[0, length_m], y=[p[0]/1000.0, p[-1]/1000.0],
                             mode="markers+text", text=["Inlet", "Outlet"], textposition="top center",
                             marker=dict(size=9, color=["#55d6a5", "#ffae62"]), showlegend=False))
    fig.update_layout(template="plotly_dark", height=320, margin=dict(l=30,r=15,t=45,b=40),
                      title="Pressure distribution along pipe", xaxis_title="Distance from inlet (m)",
                      yaxis_title="Gauge pressure (kPa)", paper_bgcolor="#10151c", plot_bgcolor="#10151c")
    return fig
