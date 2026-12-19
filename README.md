# PipeIQ - Intelligent Pipe Flow Simulation & Optimization Platform

**Core module:** Diameter Dynamics  
**Course:** Mechanical Operations Laboratory - Project-Based Learning  
**Department:** Chemical Engineering, RV College of Engineering

PipeIQ is a modular Streamlit engineering workstation for steady, incompressible, fully developed flow through a straight circular pipe. It combines hydraulic calculations, a velocity-linked pipe animation, cross-sectional profile models, pipe material/diameter comparisons, constraint-based candidate screening, an experimental-record database and PDF reporting.

> **Model scope:** PipeIQ is a 1-D physics-based hydraulic simulation. It does not solve the Navier-Stokes equations and is not CFD. Fittings/minor losses, elevation, entrance/exit effects, compressibility, heat transfer, cavitation, wall-thickness/pressure-rating design and pump-system curves are outside the base model.

## Features

- **Overview:** project workspace, module map, saved configuration list and count of user-entered laboratory records.
- **Diameter Dynamics:** adjustable ID, material/roughness, pipe length, flow, water temperature, assumed inlet pressure and pump efficiency; dynamic SVG-like pipe rendering; play/pause/reset; pressure distribution; laminar parabolic or turbulent 1/7th-power profile approximation; configuration saving.
- **Comparison Engine:** diameter comparison, material comparison and editable combined candidate configurations; computed tables, rankings and CSV export.
- **Pressure & Velocity Analysis:** pressure vs length; velocity, pressure drop, pumping power and head loss vs diameter; pressure drop and velocity vs flow; relative roughness; Moody-style friction chart.
- **Smart Pipe Selector:** eliminates candidates above the user-defined pressure-drop limit and ranks feasible candidates by pressure drop, shaft power, lifecycle cost or normalized balanced score.
- **Experimental Lab:** SQLite persistence, manual entry, CSV import/export and experimental/theoretical pressure-drop comparison. The database is empty on first launch.
- **Engineering Report:** downloadable PDF with project credits, inputs, equations, results, a pressure profile, limitations and optional selected lab record.
- **About Project:** methodology, team, mentor, assumptions and technical references.

## Windows installation and launch

Use Python 3.11 or a compatible newer version. Python 3.11 is recommended for a predictable student-lab environment.

1. Extract the ZIP archive.
2. Open PowerShell in the extracted `PipeIQ` folder.
3. Create and activate a virtual environment:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

4. Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

5. Launch the app:

```powershell
streamlit run app.py
```

6. Streamlit will print a local URL, normally `http://localhost:8501`. Open it in your browser.

For a convenience launcher after extracting the project, double-click `run_pipeiq.bat`. It creates a Python 3.11 environment when needed, installs dependencies if Streamlit is not present, and starts the app.

If PowerShell blocks activation, run this once in the same terminal session and retry activation:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

## Data and persistence

- Material defaults are in `data/materials.json` and can be edited. Roughness is an assumption, not an intrinsic universal property of the material name.
- Water properties are represented by tabulated 1-atm values with linear interpolation from 0 to 100 °C in `core/fluid_properties.py`.
- Custom liquids can be entered in Diameter Dynamics by supplying density and dynamic viscosity.
- Actual experiment records and saved configurations are stored in `data/pipeiq.db`, created automatically on first use. Do not delete this file if you need to retain observations.
- `data/sample_experiments.csv` is an empty template; it contains no fabricated readings.

Set `PIPEIQ_DB_PATH` to a writable custom SQLite file path before launching if you need a database outside the project directory.

## Hydraulic model

All internal calculations use SI units.

- `A = πD²/4`
- `v = Q/A`
- `Re = ρvD/μ`
- `εr = ε/D`
- Laminar: Darcy friction factor `f = 64/Re` for `Re < 2300`.
- Transitional: linear endpoint interpolation between the laminar value at Re=2300 and the Colebrook estimate at Re=4000. This is explicitly flagged as an uncertain screening estimate.
- Turbulent: Colebrook-White solved iteratively for `Re ≥ 4000`.
- `ΔP = f(L/D)(ρv²/2)`
- `hf = ΔP/(ρg)`
- `Phyd = ΔP Q`; `Pshaft = Phyd/η`.

The reported friction factor is the **Darcy** friction factor. The Fanning factor is four times smaller.

## Run automated tests

From the project root:

```powershell
pytest -q
```

The tests cover the hydraulic engine, friction-factor regimes, validation, optimizer feasibility and PDF creation.

## Project credits

**Team**
- Anudin S Kamath - 1RV25CH005
- Vansh Bajpai - 1RV25CH036
- Vansh Singh - 1RV25CH037
- Arjun BK - 1RV25CH008

**Faculty mentor:** Dr. P. L. Murlidhara, Faculty, Department of Chemical Engineering, RV College of Engineering.

## Technical references

1. USDA NRCS, *National Engineering Handbook, Part 636 - Chapter 4: Pipe Flow* (2022): https://directives.nrcs.usda.gov/sites/default/files2/1720463089/Chapter%204%20-%20Pipe%20Flow.pdf
2. D. D. Apsley, University of Manchester, *Hydraulics 2: Flow in Pipes and Channels*: https://personalpages.manchester.ac.uk/staff/david.d.apsley/lectures/hydraulics2/t2.pdf
3. TiSoft, *Absolute Pipe Roughness*: https://www.ti-soft.com/en/support/help/heatingdesign/project/parameters/hydronic-settings/pipe-roughness/absolute_pipe_roughness
4. University of Warwick, School of Engineering, *Physical Properties of Fluids* handout: https://warwick.ac.uk/fac/sci/eng/staff/ymc/teaching/zhigang/handout.pdf
5. Colebrook, C. F. and White, C. M. (1937), work on turbulent flow in pipes with particular reference to the transition region between smooth and rough pipe laws. The project's implementation solves the conventional implicit Colebrook-White relation iteratively.

## Academic-use notice

PipeIQ is an academic demonstrator. Validate model assumptions, roughness, units, pressure rating, mechanical integrity and applicable design codes before using any output for a real installation.
