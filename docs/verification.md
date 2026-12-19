# Verification record

## Automated checks

The package build completed the following checks:

- `python -m compileall -q .` - passed.
- `pytest -q` - 22 tests passed.
- Hydraulic calculation tests cover continuity, Reynolds number calculation, Darcy-Weisbach pressure/head/power relationships, zero flow and invalid inputs.
- Friction tests cover laminar `64/Re`, the flagged transitional estimate, Colebrook convergence and invalid solver domains.
- Optimizer tests cover feasible and infeasible candidate sets, lifecycle-cost requirements and diameter-specific material cost inputs.
- Storage tests cover SQLite persistence, duplicate experiment IDs and CSV validation/import.
- Visualization tests cover velocity-linked animation timing and Plotly chart construction.
- PDF report generation was exercised and the output was rendered to images for page-layout inspection.
- All eight Streamlit page modules were imported using a lightweight mocked Streamlit host to verify the Python import graph.

## Runtime check not completed in the build container

The build environment did not have Streamlit installed, and package-server access was unavailable. Therefore the interactive Streamlit application could not be launched in a real browser from this build session. Install the dependencies on the target Windows machine using `pip install -r requirements.txt` (or run `run_pipeiq.bat`) and launch with `streamlit run app.py`. Confirm local interactions against the installed Streamlit version before presenting the app as a live demonstration.

## Known model limitations

- This is a steady 1-D hydraulic model, not CFD.
- The transition-range friction factor is an uncertain interpolation.
- Material roughness defaults are representative, editable assumptions.
- Minor losses, elevation, pump curves, mechanical pipe ratings and custom-fluid experimental data storage are not included.
- Lifecycle costing is an undiscounted screening estimate using candidate-specific user-entered cost per metre, annual operating hours and electricity tariff.
