"""Export grid geometry and results as JSON, consumed by the pyRevit import script
in revit_integration/ (see project README for how the two connect).
"""

import csv
import io
import json
from dataclasses import fields

from .calculations import GridInputs, GridResults
from .layout import conductor_lines, ground_rod_points


def to_dict(inputs: GridInputs, results: GridResults) -> dict:
    return {
        "units": "meters",
        "burial_depth": inputs.burial_depth,
        "conductor_diameter": inputs.conductor_diameter,
        "rod_length": inputs.rod_length,
        "conductors": [
            {"start": list(start), "end": list(end)}
            for start, end in conductor_lines(inputs)
        ],
        "ground_rods": [
            {"x": x, "y": y} for x, y in ground_rod_points(inputs, results.perimeter)
        ],
        "results": {
            "grid_resistance_ohm": results.grid_resistance,
            "mesh_voltage_v": results.mesh_voltage,
            "step_voltage_v": results.step_voltage,
            "tolerable_touch_voltage_v": results.tolerable_touch_voltage,
            "tolerable_step_voltage_v": results.tolerable_step_voltage,
            "passes": results.passes,
        },
    }


def export_json(inputs: GridInputs, results: GridResults) -> str:
    return json.dumps(to_dict(inputs, results), indent=2)


def export_report_csv(inputs: GridInputs, results: GridResults) -> str:
    """Export every input and unrounded result for spreadsheet review.

    Field names retain the calculation API names; units are documented in
    GridInputs/GridResults and the app. This is a calculation record, not
    an independent validation of the model.
    """
    output = io.StringIO(newline="")
    writer = csv.writer(output)
    writer.writerow(["section", "parameter", "value"])
    for section, obj in (("input", inputs), ("result", results)):
        for field in fields(obj):
            value = getattr(obj, field.name)
            writer.writerow([section, field.name, "not set" if value is None else value])
    writer.writerow(["result", "passes", results.passes])
    return output.getvalue()
