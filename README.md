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

## Running locally

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/streamlit run app.py
```

<img width="1440" height="748" alt="image" src="https://github.com/user-attachments/assets/e8d25e43-3cc9-4b25-bbff-1f447fb4e6ed" />
