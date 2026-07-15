import matplotlib.pyplot as plt
import streamlit as st

from grounding.calculations import GridInputs, calculate

st.set_page_config(page_title="Substation Grounding Grid Design (IEEE 80)", layout="wide")
st.title("Substation Grounding Grid Design — IEEE 80")
st.caption("Grid resistance, mesh (touch) voltage, and step voltage per IEEE Std 80-2013.")

with st.sidebar:
    st.header("Soil & Fault Parameters")
    soil_resistivity = st.number_input("Soil resistivity ρ (Ω·m)", value=100.0, min_value=0.1)
    fault_current = st.number_input("Max grid fault current IG (A)", value=5000.0, min_value=1.0)
    fault_clearing_time = st.number_input("Fault clearing time ts (s)", value=0.5, min_value=0.01)
    body_weight = st.selectbox("Body weight basis", [50, 70], index=1)

    st.header("Surface Layer (optional)")
    use_surface_layer = st.checkbox("Crushed rock / surface layer present", value=True)
    if use_surface_layer:
        surface_resistivity = st.number_input("Surface layer resistivity ρs (Ω·m)", value=2500.0, min_value=0.1)
        surface_thickness = st.number_input("Surface layer thickness hs (m)", value=0.102, min_value=0.0, format="%.3f")
    else:
        surface_resistivity = None
        surface_thickness = 0.0

    st.header("Grid Geometry")
    length_x = st.number_input("Grid length in X, Lx (m)", value=70.0, min_value=1.0)
    length_y = st.number_input("Grid length in Y, Ly (m)", value=70.0, min_value=1.0)
    conductors_x = st.number_input("Conductors parallel to X", value=15, min_value=2, step=1)
    conductors_y = st.number_input("Conductors parallel to Y", value=15, min_value=2, step=1)
    burial_depth = st.number_input("Burial depth h (m)", value=0.5, min_value=0.1)
    conductor_diameter = st.number_input("Conductor diameter d (m)", value=0.0105, min_value=0.001, format="%.4f")

    st.header("Ground Rods (optional)")
    num_ground_rods = st.number_input("Number of ground rods", value=16, min_value=0, step=1)
    if num_ground_rods > 0:
        rod_length = st.number_input("Rod length Lr (m)", value=3.0, min_value=0.1)
        rods_on_perimeter = st.checkbox("Rods placed along perimeter/corners", value=True)
    else:
        rod_length = 0.0
        rods_on_perimeter = True

inputs = GridInputs(
    soil_resistivity=soil_resistivity,
    fault_current=fault_current,
    fault_clearing_time=fault_clearing_time,
    length_x=length_x,
    length_y=length_y,
    conductors_x=int(conductors_x),
    conductors_y=int(conductors_y),
    burial_depth=burial_depth,
    conductor_diameter=conductor_diameter,
    num_ground_rods=int(num_ground_rods),
    rod_length=rod_length,
    rods_on_perimeter=rods_on_perimeter,
    surface_layer_resistivity=surface_resistivity,
    surface_layer_thickness=surface_thickness,
    body_weight_kg=body_weight,
)

try:
    results = calculate(inputs)
except (ValueError, ZeroDivisionError) as exc:
    st.error(f"Could not compute a result with these inputs: {exc}")
    st.stop()

col_plot, col_results = st.columns([1, 1])

with col_plot:
    st.subheader("Grid Layout")
    fig, ax = plt.subplots(figsize=(5, 5))
    for i in range(inputs.conductors_x):
        y = i * length_y / (inputs.conductors_x - 1) if inputs.conductors_x > 1 else 0
        ax.plot([0, length_x], [y, y], color="tab:blue")
    for i in range(inputs.conductors_y):
        x = i * length_x / (inputs.conductors_y - 1) if inputs.conductors_y > 1 else 0
        ax.plot([x, x], [0, length_y], color="tab:blue")
    if inputs.num_ground_rods > 0 and inputs.rods_on_perimeter:
        perimeter_pts = []
        n = inputs.num_ground_rods
        for i in range(n):
            frac = i / n
            d = frac * results.perimeter
            if d <= length_x:
                perimeter_pts.append((d, 0))
            elif d <= length_x + length_y:
                perimeter_pts.append((length_x, d - length_x))
            elif d <= 2 * length_x + length_y:
                perimeter_pts.append((length_x - (d - length_x - length_y), length_y))
            else:
                perimeter_pts.append((0, length_y - (d - 2 * length_x - length_y)))
        xs, ys = zip(*perimeter_pts)
        ax.scatter(xs, ys, color="tab:red", zorder=5, label="Ground rods")
        ax.legend(loc="upper right")
    ax.set_xlabel("X (m)")
    ax.set_ylabel("Y (m)")
    ax.set_aspect("equal")
    ax.set_title(f"{length_x:g} m × {length_y:g} m grid")
    st.pyplot(fig)

with col_results:
    st.subheader("Results")

    status = "PASS" if results.passes else "FAIL"
    color = "green" if results.passes else "red"
    st.markdown(f"### Safety Check: :{color}[{status}]")

    st.metric("Grid Resistance Rg", f"{results.grid_resistance:.3f} Ω")

    m1, m2 = st.columns(2)
    with m1:
        st.metric(
            "Mesh (Touch) Voltage Em",
            f"{results.mesh_voltage:.1f} V",
            delta=f"{results.mesh_voltage - results.tolerable_touch_voltage:.1f} V vs limit",
            delta_color="inverse",
        )
        st.caption(f"Tolerable touch voltage: {results.tolerable_touch_voltage:.1f} V")
    with m2:
        st.metric(
            "Step Voltage Es",
            f"{results.step_voltage:.1f} V",
            delta=f"{results.step_voltage - results.tolerable_step_voltage:.1f} V vs limit",
            delta_color="inverse",
        )
        st.caption(f"Tolerable step voltage: {results.tolerable_step_voltage:.1f} V")

    with st.expander("Intermediate values"):
        st.write(
            {
                "Grid area A (m²)": round(results.area, 2),
                "Perimeter Lp (m)": round(results.perimeter, 2),
                "Conductor length Lc (m)": round(results.conductor_length, 2),
                "Total rod length (m)": round(results.rod_length_total, 2),
                "Total buried length Lt (m)": round(results.total_buried_length, 2),
                "Mesh spacing D (m)": round(results.mesh_spacing, 3),
                "Geometric factor n": round(results.n, 3),
                "Ki (irregularity)": round(results.ki, 3),
                "Kh (depth)": round(results.kh, 3),
                "Kii (corrective weighting)": round(results.kii, 3),
                "Km (mesh)": round(results.km, 3),
                "Ks (step)": round(results.ks, 3),
                "Lm (m)": round(results.lm, 2),
                "Ls (m)": round(results.ls, 2),
                "Cs (surface derating)": round(results.cs, 3),
                "Surface layer resistivity used (Ω·m)": round(results.surface_layer_resistivity, 1),
            }
        )
