"""HTML/SVG straight-pipe renderer with velocity-linked CSS particle animation."""
from __future__ import annotations
import html


def render_pipe_html(diameter_mm: float, material: str, velocity_m_s: float,
                     pressure_drop_kpa: float, running: bool = True,
                     pipe_length_m: float = 5.0) -> str:
    # Animation cycle is linked to L/v. Clamp only to keep an on-screen animation observable.
    transit = pipe_length_m / velocity_m_s if velocity_m_s > 1e-12 else 15.0
    duration = max(0.7, min(15.0, transit))
    flow_css = f"{duration:.2f}s" if running and velocity_m_s > 1e-12 else "0s"
    wall = max(42, min(118, 42 + diameter_mm * 1.45))
    safe_material = html.escape(material)
    state_label = "FLOWING" if running and velocity_m_s > 0 else "PAUSED / NO FLOW"
    particles = "".join(f'<span class="particle p{i}"></span>' for i in range(8))
    return f"""<!DOCTYPE html><html><head><meta charset='utf-8'><style>
    *{{box-sizing:border-box}}body{{margin:0;background:#10151c;color:#dce7ef;font-family:Inter,Segoe UI,Arial,sans-serif}}
    .frame{{padding:18px 18px 14px;background:#10151c;border:1px solid #273340;border-radius:10px}}
    .top{{display:flex;justify-content:space-between;align-items:center;font-size:12px;letter-spacing:.08em;color:#91a4b4;margin-bottom:13px}}
    .state{{color:{'#55d6a5' if running else '#f3bb5b'};font-weight:700}}
    .pipe{{height:{wall}px;position:relative;margin:16px 0 22px;border-top:5px solid #78909e;border-bottom:5px solid #78909e;
      background:linear-gradient(180deg,#173447,#0c2635 48%,#16384b);box-shadow:inset 0 8px 10px #06131c, inset 0 -8px 10px #06131c;overflow:hidden}}
    .pipe:before,.pipe:after{{content:'';position:absolute;top:0;bottom:0;width:17px;background:linear-gradient(90deg,#8299a8,#394a57);z-index:2}}
    .pipe:before{{left:0}}.pipe:after{{right:0}}
    .tap{{position:absolute;top:0;bottom:0;width:2px;background:#f3bb5b;z-index:4;opacity:.9}}
    .tap span{{position:absolute;top:-17px;left:-12px;color:#f3bb5b;font-size:9px;font-weight:700;white-space:nowrap}}
    .tap1{{left:30%}}.tap2{{left:70%}}
    .particle{{position:absolute;top:50%;left:-15px;width:8px;height:8px;margin-top:-4px;border-radius:50%;background:#65dcff;box-shadow:0 0 12px #35bfe9;
      animation:travel {flow_css} linear infinite;animation-delay:calc(var(--i)*-.29s);opacity:{1 if running and velocity_m_s > 0 else 0}}}
    {''.join(f'.p{i}{{--i:{i}}}' for i in range(8))}
    @keyframes travel{{from{{transform:translateX(-20px)}}to{{transform:translateX(calc(100vw + 520px))}}}}
    .ports{{display:flex;justify-content:space-between;font-size:11px;color:#9cabb7;margin-top:8px}}
    .dim{{display:flex;justify-content:center;gap:8px;color:#76dfff;font-size:12px;margin-top:4px}}
    .metrics{{display:grid;grid-template-columns:repeat(3,1fr);gap:8px;margin-top:15px}}
    .metric{{background:#171f28;border:1px solid #2a3743;padding:10px;border-radius:7px}}
    .metric b{{display:block;color:#f4f8fb;font-size:14px;margin-top:4px}}.metric small{{color:#8fa3b1;font-size:10px;letter-spacing:.08em}}
    .foot{{font-size:10px;color:#6f8494;margin-top:10px}}
    </style></head><body><div class='frame'>
    <div class='top'><span>PIPE GEOMETRY / STRAIGHT RUN</span><span class='state'>{state_label}</span></div>
    <div class='ports'><span>INLET  →</span><span>→  OUTLET</span></div>
    <div class='pipe'>{particles}<div class='tap tap1'><span>P1</span></div><div class='tap tap2'><span>P2</span></div></div>
    <div class='dim'>INTERNAL DIAMETER&nbsp; <b>{diameter_mm:.2f} mm</b></div>
    <div class='metrics'>
      <div class='metric'><small>AVERAGE VELOCITY</small><b>{velocity_m_s:.4f} m/s</b></div>
      <div class='metric'><small>PRESSURE DROP</small><b>{pressure_drop_kpa:.4f} kPa</b></div>
      <div class='metric'><small>MATERIAL</small><b>{safe_material}</b></div>
    </div>
    <div class='foot'>Particle-cycle time is scaled from pipe length / calculated mean velocity and clamped for display. This is a 1-D hydraulic visualization, not CFD.</div>
    </div></body></html>"""
