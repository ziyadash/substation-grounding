"""Grid conductor and ground-rod layout geometry, shared by the Streamlit plot and the Revit export."""

from .calculations import GridInputs


def conductor_lines(inputs: GridInputs) -> list[tuple[tuple[float, float], tuple[float, float]]]:
    """Line segments (x1, y1)-(x2, y2), in meters, for each grid conductor."""
    lines = []
    for i in range(inputs.conductors_x):
        y = i * inputs.length_y / (inputs.conductors_x - 1) if inputs.conductors_x > 1 else 0
        lines.append(((0.0, y), (inputs.length_x, y)))
    for i in range(inputs.conductors_y):
        x = i * inputs.length_x / (inputs.conductors_y - 1) if inputs.conductors_y > 1 else 0
        lines.append(((x, 0.0), (x, inputs.length_y)))
    return lines


def ground_rod_points(inputs: GridInputs, perimeter: float) -> list[tuple[float, float]]:
    """Rod (x, y) positions in meters, evenly spaced around the grid perimeter."""
    if inputs.num_ground_rods <= 0 or not inputs.rods_on_perimeter:
        return []
    points = []
    n = inputs.num_ground_rods
    lx, ly = inputs.length_x, inputs.length_y
    for i in range(n):
        d = (i / n) * perimeter
        if d <= lx:
            points.append((d, 0.0))
        elif d <= lx + ly:
            points.append((lx, d - lx))
        elif d <= 2 * lx + ly:
            points.append((lx - (d - lx - ly), ly))
        else:
            points.append((0.0, ly - (d - 2 * lx - ly)))
    return points
