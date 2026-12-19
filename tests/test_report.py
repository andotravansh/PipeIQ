from core.fluid_properties import water_properties
from core.hydraulic_calculations import calculate_hydraulics
from modules.report_generator import build_engineering_report


def test_pdf_report_is_generated():
    fluid = water_properties(20)
    result = calculate_hydraulics(10/60000, 0.02, 10, 1.5e-6, fluid, 0.7)
    pdf = build_engineering_report({"material": "PVC", "length_m": 10,
                                    "temperature_c": 20, "fluid_name": "Water"}, result)
    assert pdf[:5] == b"%PDF-"
    assert len(pdf) > 2500
