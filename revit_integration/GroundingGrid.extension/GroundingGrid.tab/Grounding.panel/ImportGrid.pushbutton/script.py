"""Import a grounding grid layout into the active Revit model.

Reads the JSON file produced by the "Export layout for Revit" button in the
Substation Grounding Grid Design Tool (see project README) and draws:
  - grid conductors as horizontal model lines at the burial depth below a
    chosen level
  - ground rods as vertical model lines running from the burial depth down
    to the rod length

Written without access to a Revit/Windows environment, so it has not been
run against a live Revit session. Review before using on a real model, and
expect to fix up API details for your specific Revit/pyRevit version.

Targets pyRevit's default CPython3 script engine (pyRevit >= 4.8, Revit >= 2022).
"""

import json

from pyrevit import DB, forms, revit

METERS_TO_FEET = 3.28084


def load_layout():
    path = forms.pick_file(file_ext="json", title="Select grounding grid JSON export")
    if not path:
        forms.alert("No file selected.", exitscript=True)
    with open(path) as f:
        return json.load(f)


def pick_level(doc):
    levels = list(DB.FilteredElementCollector(doc).OfClass(DB.Level).ToElements())
    if not levels:
        forms.alert("No levels found in this model.", exitscript=True)
    if len(levels) == 1:
        return levels[0]
    names = {lvl.Name: lvl for lvl in levels}
    choice = forms.SelectFromList.show(
        sorted(names.keys()), title="Select reference level for grid elevation"
    )
    if not choice:
        forms.alert("No level selected.", exitscript=True)
    return names[choice]


def create_conductors(doc, layout, base_z_ft):
    plane = DB.Plane.CreateByNormalAndOrigin(DB.XYZ(0, 0, 1), DB.XYZ(0, 0, base_z_ft))
    sketch_plane = DB.SketchPlane.Create(doc, plane)
    count = 0
    for segment in layout["conductors"]:
        x1, y1 = segment["start"]
        x2, y2 = segment["end"]
        p1 = DB.XYZ(x1 * METERS_TO_FEET, y1 * METERS_TO_FEET, base_z_ft)
        p2 = DB.XYZ(x2 * METERS_TO_FEET, y2 * METERS_TO_FEET, base_z_ft)
        if p1.DistanceTo(p2) < 1e-6:
            continue
        line = DB.Line.CreateBound(p1, p2)
        doc.Create.NewModelCurve(line, sketch_plane)
        count += 1
    return count


def create_ground_rods(doc, layout, base_z_ft, rod_length_ft):
    count = 0
    for rod in layout["ground_rods"]:
        x_ft = rod["x"] * METERS_TO_FEET
        y_ft = rod["y"] * METERS_TO_FEET
        top = DB.XYZ(x_ft, y_ft, base_z_ft)
        bottom = DB.XYZ(x_ft, y_ft, base_z_ft - rod_length_ft)
        plane = DB.Plane.CreateByNormalAndOrigin(DB.XYZ(1, 0, 0), top)
        sketch_plane = DB.SketchPlane.Create(doc, plane)
        line = DB.Line.CreateBound(bottom, top)
        doc.Create.NewModelCurve(line, sketch_plane)
        count += 1
    return count


def main():
    doc = revit.doc
    layout = load_layout()
    level = pick_level(doc)

    burial_depth_ft = layout["burial_depth"] * METERS_TO_FEET
    rod_length_ft = layout.get("rod_length", 0.0) * METERS_TO_FEET
    base_z_ft = level.Elevation - burial_depth_ft

    with DB.Transaction(doc, "Import grounding grid layout") as t:
        t.Start()
        try:
            conductor_count = create_conductors(doc, layout, base_z_ft)
            rod_count = create_ground_rods(doc, layout, base_z_ft, rod_length_ft)
            t.Commit()
        except Exception as ex:
            t.RollBack()
            forms.alert("Import failed: {}".format(ex))
            return

    results = layout.get("results", {})
    forms.alert(
        "Imported {} conductors and {} ground rods at {:.2f} ft below level '{}'.\n\n"
        "Design check from export: {}".format(
            conductor_count,
            rod_count,
            burial_depth_ft,
            level.Name,
            "PASS" if results.get("passes") else "FAIL",
        )
    )


main()
