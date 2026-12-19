from core.fluid_properties import water_properties
from core.hydraulic_calculations import calculate_hydraulics
from visualization.engineering_charts import friction_reynolds_figure
from visualization.pipe_renderer import render_pipe_html
from visualization.pressure_visualizer import pressure_distribution_figure
from visualization.velocity_profile import velocity_profile_figure


def test_pipe_animation_is_tied_to_calculated_velocity():
    html = render_pipe_html(20, "PVC", 0.5, 2.0, True, 5.0)
    slow = render_pipe_html(20, "PVC", 1.0, 2.0, True, 5.0)
    assert "animation:travel" in html
    assert "20.00 mm" in html
    assert "10.00s" in html
    assert "5.00s" in slow


def test_engineering_charts_generate_plotly_figures():
    result = calculate_hydraulics(10/60000, 0.02, 5, 1.5e-6, water_properties(20), 0.7)
    assert len(pressure_distribution_figure(5, 200, result.pressure_drop_pa/1000).data) == 2
    assert len(velocity_profile_figure(result.velocity_m_s, result.flow_regime).data) == 1
    assert len(friction_reynolds_figure(0.0001).data) >= 6
