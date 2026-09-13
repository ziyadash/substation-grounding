import csv
import io
import unittest
from dataclasses import fields

from grounding.calculations import GridInputs, calculate
from grounding.export import export_report_csv, export_json


class ReportTests(unittest.TestCase):
    def inputs(self, current=5000.0):
        return GridInputs(100.0, current, 0.5, 70.0, 70.0, 15, 15, 0.5, 0.0105)

    def test_complete_report_and_precision(self):
        inputs = self.inputs()
        results = calculate(inputs)
        rows = list(csv.DictReader(io.StringIO(export_report_csv(inputs, results))))
        values = {(r["section"], r["parameter"]): r["value"] for r in rows}
        self.assertEqual(len(rows), len(fields(inputs)) + len(fields(results)) + 1)
        for section, obj in (("input", inputs), ("result", results)):
            for field in fields(obj):
                v = getattr(obj, field.name)
                self.assertEqual(values[section, field.name], "not set" if v is None else str(v))
        self.assertEqual(float(values["result", "mesh_voltage"]), results.mesh_voltage)

    def test_changed_inputs_and_pass_fail(self):
        for current, expected in ((1.0, True), (1000000.0, False)):
            with self.subTest(current=current):
                inputs = self.inputs(current)
                results = calculate(inputs)
                report = export_report_csv(inputs, results)
                self.assertEqual(results.passes, expected)
                self.assertIn(f"result,passes,{expected}", report)
                self.assertIn(f"input,fault_current,{current}", report)

    def test_export_does_not_change_revit_data(self):
        inputs = self.inputs()
        results = calculate(inputs)
        before = export_json(inputs, results)
        export_report_csv(inputs, results)
        self.assertEqual(export_json(inputs, results), before)


if __name__ == "__main__":
    unittest.main()
