"""IEEE Std 80-2013 grounding grid design equations.

Covers rectangular/square grids with an optional set of ground rods
distributed around the perimeter. Equation numbers referenced in comments
are from IEEE Std 80-2013 (Guide for Safety in AC Substation Grounding).
"""

import math
from dataclasses import dataclass


@dataclass
class GridInputs:
    soil_resistivity: float          # rho, ohm-m
    fault_current: float             # IG, max grid current, A
    fault_clearing_time: float       # ts, s
    length_x: float                  # Lx, grid extent in x, m
    length_y: float                  # Ly, grid extent in y, m
    conductors_x: int                # conductors running parallel to the x-axis
    conductors_y: int                # conductors running parallel to the y-axis
    burial_depth: float              # h, m
    conductor_diameter: float        # d, m
    num_ground_rods: int = 0
    rod_length: float = 0.0          # Lr, length of a single rod, m
    rods_on_perimeter: bool = True   # affects Kii
    surface_layer_resistivity: float | None = None  # rho_s, ohm-m; None = no surface layer (rho_s = rho, Cs = 1)
    surface_layer_thickness: float = 0.0            # hs, m
    body_weight_kg: float = 70.0     # 50 or 70, per IEEE 80 Eq 32-33 / 79-80


@dataclass
class GridResults:
    area: float
    perimeter: float
    conductor_length: float
    rod_length_total: float
    total_buried_length: float
    mesh_spacing: float
    n: float
    ki: float
    kh: float
    kii: float
    km: float
    ks: float
    lm: float
    ls: float
    grid_resistance: float
    mesh_voltage: float
    step_voltage: float
    cs: float
    surface_layer_resistivity: float
    tolerable_touch_voltage: float
    tolerable_step_voltage: float
    touch_ok: bool
    step_ok: bool

    @property
    def passes(self) -> bool:
        return self.touch_ok and self.step_ok


def _geometric_factor(lc: float, lp: float, area: float) -> float:
    """n = na * nb, restricted to square/rectangular grids (nc = nd = 1)."""
    na = 2 * lc / lp
    nb = math.sqrt(lp / (4 * math.sqrt(area)))
    return na * nb


def _surface_derating(rho: float, rho_s: float, hs: float) -> float:
    """Cs, IEEE 80 Eq 27. Cs = 1 if no surface layer is present."""
    if hs <= 0:
        return 1.0
    return 1 - 0.09 * (1 - rho / rho_s) / (2 * hs + 0.09)


def _tolerable_voltage_coefficient(body_weight_kg: float) -> float:
    if body_weight_kg == 50:
        return 0.116
    if body_weight_kg == 70:
        return 0.157
    raise ValueError("body_weight_kg must be 50 or 70 per IEEE 80")


def calculate(inputs: GridInputs) -> GridResults:
    rho = inputs.soil_resistivity
    h = inputs.burial_depth
    d = inputs.conductor_diameter

    area = inputs.length_x * inputs.length_y
    perimeter = 2 * (inputs.length_x + inputs.length_y)
    lc = inputs.conductors_x * inputs.length_x + inputs.conductors_y * inputs.length_y
    lr_total = inputs.num_ground_rods * inputs.rod_length
    lt = lc + lr_total

    # average mesh spacing from conductor counts in each direction
    dx = inputs.length_x / (inputs.conductors_y - 1) if inputs.conductors_y > 1 else inputs.length_x
    dy = inputs.length_y / (inputs.conductors_x - 1) if inputs.conductors_x > 1 else inputs.length_y
    spacing = (dx + dy) / 2

    n = _geometric_factor(lc, perimeter, area)
    ki = 0.644 + 0.148 * n

    kh = math.sqrt(1 + h / 1.0)  # h0 = 1 m reference depth
    kii = 1.0 if (inputs.num_ground_rods > 0 and inputs.rods_on_perimeter) else 1 / (2 * n) ** (2 / n)

    # Km, IEEE 80 Eq 81
    km = (1 / (2 * math.pi)) * (
        math.log(
            spacing ** 2 / (16 * h * d)
            + (spacing + 2 * h) ** 2 / (8 * spacing * d)
            - h / (4 * d)
        )
        + (kii / kh) * math.log(8 / (math.pi * (2 * n - 1)))
    )

    # Ks, IEEE 80 Eq 94
    ks = (1 / math.pi) * (
        1 / (2 * h) + 1 / (spacing + h) + (1 / spacing) * (1 - 0.5 ** (n - 2))
    )

    if inputs.num_ground_rods > 0:
        lm = lc + (1.55 + 1.22 * (inputs.rod_length / math.sqrt(inputs.length_x ** 2 + inputs.length_y ** 2))) * lr_total
    else:
        lm = lc
    ls = 0.75 * lc + 0.85 * lr_total

    # Grid resistance, Sverak's equation
    rg = rho * (
        1 / lt
        + (1 / math.sqrt(20 * area)) * (1 + 1 / (1 + h * math.sqrt(20 / area)))
    )

    em = rho * km * ki * inputs.fault_current / lm
    es = rho * ks * ki * inputs.fault_current / ls

    rho_s = inputs.surface_layer_resistivity if inputs.surface_layer_resistivity is not None else rho
    cs = _surface_derating(rho, rho_s, inputs.surface_layer_thickness)
    coeff = _tolerable_voltage_coefficient(inputs.body_weight_kg)
    ts = inputs.fault_clearing_time

    e_touch_tolerable = (1000 + 1.5 * cs * rho_s) * coeff / math.sqrt(ts)
    e_step_tolerable = (1000 + 6 * cs * rho_s) * coeff / math.sqrt(ts)

    return GridResults(
        area=area,
        perimeter=perimeter,
        conductor_length=lc,
        rod_length_total=lr_total,
        total_buried_length=lt,
        mesh_spacing=spacing,
        n=n,
        ki=ki,
        kh=kh,
        kii=kii,
        km=km,
        ks=ks,
        lm=lm,
        ls=ls,
        grid_resistance=rg,
        mesh_voltage=em,
        step_voltage=es,
        cs=cs,
        surface_layer_resistivity=rho_s,
        tolerable_touch_voltage=e_touch_tolerable,
        tolerable_step_voltage=e_step_tolerable,
        touch_ok=em <= e_touch_tolerable,
        step_ok=es <= e_step_tolerable,
    )
