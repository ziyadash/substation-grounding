# Substation Grounding Grid Design Tool

A Streamlit app that evaluates substation grounding grid safety using IEEE Std 80-2013 methodology.

## What it does

Given soil resistivity, grid geometry, fault current, and fault clearing time, the tool computes:

- **Grid resistance (Rg)** using Sverak's equation
- **Mesh (touch) voltage (Em)** using the Km/Ki/Kh/Kii correction factors
- **Step voltage (Es)** using the Ks/Ki correction factors
- **Tolerable touch and step voltage limits**, including surface layer derating (Cs)
- A **pass/fail safety check** comparing computed voltages against tolerable limits

## Features

- Adjustable grid geometry (dimensions, conductor spacing, burial depth, conductor diameter)
- Optional ground rods with configurable count, length, and perimeter placement
- Optional surface layer (crushed rock) modeling
- Live grid layout visualization showing conductors and rod placement
- Expandable panel showing all intermediate calculation values
- Export the computed grid layout as JSON for use in Revit (see below)
- Download all inputs and unrounded calculation results as CSV for spreadsheet review

## Running locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

<img width="1440" height="748" alt="image" src="https://github.com/user-attachments/assets/e8d25e43-3cc9-4b25-bbff-1f447fb4e6ed" />

Then open the local URL Streamlit prints (default `http://localhost:8501`).

## Project structure

```
app.py                     Streamlit UI
grounding/calculations.py  IEEE 80 calculation logic
grounding/layout.py        Conductor and ground rod layout geometry
grounding/export.py        JSON export of layout + results for Revit
requirements.txt           Python dependencies
revit_integration/         pyRevit extension to import a layout into Revit
```

## Revit integration

The "Export layout for Revit" button in the app downloads a JSON file describing
the grid conductors, ground rod positions, burial depth, and computed results.

`revit_integration/GroundingGrid.extension/` is a pyRevit extension with one
button (Grounding tab -> Grounding panel -> Import Grid) that reads that JSON
file and draws the layout into the active Revit model: conductors as horizontal
model lines at the burial depth below a chosen level, and ground rods as
vertical model lines.

To use it:

1. Install [pyRevit](https://github.com/pyrevitlabs/pyRevit) in Revit (Windows only, Revit is not available on macOS).
2. Add `revit_integration/GroundingGrid.extension` as an extension folder in pyRevit settings and reload.
3. In the app, click "Export layout for Revit (JSON)" and save the file.
4. In Revit, run the Import Grid button and select the JSON file.

**Note:** this script was written without access to a Revit/Windows environment
and has not been run against a live Revit session. Treat it as a starting point
and verify it in your own Revit/pyRevit setup before relying on it.

## Reference

Formulas are based on IEEE Std 80-2013, "IEEE Guide for Safety in AC Substation Grounding."

## Checking CSV reports

The report uses `section`, `parameter`, and `value` columns. Parameter names
match the Python calculation API. Missing optional inputs are recorded as
`not set`; booleans use `True`/`False`. Values are exported without display
rounding. The report records the app calculation, not independent validation
of its equations or suitability for a particular design.

Run the export regression tests without additional dependencies:

```bash
python3 -m unittest discover -s tests -v
```
