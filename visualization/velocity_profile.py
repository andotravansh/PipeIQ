"""Analytical cross-sectional velocity profile illustrations."""
from __future__ import annotations
import numpy as np
import plotly.graph_objects as go


def velocity_profile_figure(average_velocity: float, regime: str):
    r = np.linspace(0.0, 1.0, 100)  # normalized radius
    if average_velocity <= 0:
        u = np.zeros_like(r)
        label = "No-flow profile"
    elif regime == "Laminar":
        u = 2.0 * average_velocity * (1.0 - r**2)
        label = "Laminar parabolic profile: u = 2 v̄ (1 - r²)"
    else:
        # 1/7th-power turbulent profile normalized so the cross-sectional mean equals v-bar.
        n = 7.0
        mean_to_max = 2.0 / ((1.0 + 1.0/n) * (2.0 + 1.0/n))
        umax = average_velocity / mean_to_max
        turbulent = umax * (1.0 - r) ** (1.0/n)
        if regime == "Transitional":
            laminar = 2.0 * average_velocity * (1.0 - r**2)
            u = 0.5 * (laminar + turbulent)
            label = "Transitional profile blend (indicative only; no universal profile)"
        else:
            u = turbulent
            label = "Turbulent 1/7th-power approximation (illustrative)"
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=r, y=u, mode="lines", name=label,
                             line=dict(width=3, color="#57d5ff"), fill="tozeroy"))
    fig.update_layout(template="plotly_dark", height=320, margin=dict(l=25,r=15,t=45,b=35),
                      title="Radial velocity profile", xaxis_title="Normalized radius, r/R (-)",
                      yaxis_title="Local axial velocity (m/s)",
                      paper_bgcolor="#10151c", plot_bgcolor="#10151c",
                      legend=dict(orientation="h", y=-0.25))
    fig.add_annotation(text=label, x=0.5, y=1.12, xref="paper", yref="paper", showarrow=False,
                       font=dict(size=10, color="#9fb2c2"))
    return fig
