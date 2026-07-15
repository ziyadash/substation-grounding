"""Export grid geometry and results as JSON, consumed by the pyRevit import script
in revit_integration/ (see project README for how the two connect).
"""

import json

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
