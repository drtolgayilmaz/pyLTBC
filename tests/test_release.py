"""Regression checks for the published examples and section conventions."""
import ast
import base64
import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pyLTBC as app


class ReleaseChecks(unittest.TestCase):
    def gui_context(self, overrides=None):
        values = dict(e="200000", poisson="0.3", L="3000", h="177.4",
                      bf1="90", bf2="90", tf1="11.3", tf2="11.3", tw="7.5")
        values.update(overrides or {})
        context = {"entry_" + name: Mock(get=Mock(return_value=value))
                   for name, value in values.items()}
        context.update(combo_load_type=Mock(get=Mock(return_value="1")),
                       position_var=Mock(get=Mock(return_value=0)),
                       sym_var=Mock(get=Mock(return_value=0)),
                       root=Mock(), result_label=Mock(), screening_label=Mock())
        return context

    def test_gui_rejects_invalid_inputs_before_solver(self):
        cases = [(name, value) for name in
                 ("e", "L", "h", "bf1", "bf2", "tf1", "tf2", "tw")
                 for value in ("0", "-7.5", "nan", "inf", "-inf")]
        cases += [("poisson", value) for value in
                  ("-1", "0.5", "nan", "inf", "-inf")]
        cases += [("loadType", value) for value in ("0", "7", "1.5", "invalid")]
        for name, value in cases:
            with self.subTest(input=name, value=value):
                context = self.gui_context({name: value} if name != "loadType" else {})
                if name == "loadType":
                    context["combo_load_type"].get.return_value = value
                with patch.dict(app.__dict__, context), \
                     patch.object(app, "pyLTBC") as solver, \
                     patch.object(app.messagebox, "showerror") as error:
                    app.calculate()
                    solver.assert_not_called()
                    error.assert_called_once()

    def test_gui_accepts_valid_inputs(self):
        context = self.gui_context()
        with patch.dict(app.__dict__, context), \
             patch.object(app, "pyLTBC", return_value="verified result") as solver, \
             patch.object(app.messagebox, "showerror") as error:
            app.calculate()
            solver.assert_called_once_with(200000, 3000, 177.4, 90, 90, 11.3,
                                           11.3, 7.5, 1, 0, 0, poisson=0.3)
            error.assert_not_called()
            context["result_label"].config.assert_called_with(text="Result:\nverified result")

    def test_paper_examples(self):
        cases = json.loads((ROOT / "examples" / "cases.json").read_text(encoding="utf-8"))
        for case in cases:
            with self.subTest(case=case["case"]):
                self.assertEqual(app.pyLTBC(**case["parameters"]), case["result"])

    def test_unequal_flange_torsion_expression(self):
        # Isolate the section-property portion, before symbolic Ritz assembly.
        tree = ast.parse((ROOT / "pyLTBC.py").read_text(encoding="utf-8-sig"))
        function = next(node for node in tree.body
                        if isinstance(node, ast.FunctionDef) and node.name == "pyLTBC")
        end = next(i for i, node in enumerate(function.body)
                   if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == "J"
                           for target in node.targets))
        function.body = function.body[:end + 1] + [ast.Return(ast.Name("J", ast.Load()))]
        context = {}
        exec(compile(ast.fix_missing_locations(ast.Module(body=[function], type_ignores=[])),
                     "section_probe", "exec"), context)
        result = context["pyLTBC"](200000, 3000, 177.4, 90, 70, 10, 14, 7.5)
        # Manuscript Eq. (4), using mm: h0 = 177.4 + (10 + 14)/2.
        expected = (90 * 10**3 + 70 * 14**3 + 189.4 * 7.5**3) / 3
        self.assertAlmostEqual(result, expected, places=8)

    def test_screening_boundaries(self):
        for ratio, expected in [(4.999, "below_5"), (5, "5_to_10"),
                                (9.999, "5_to_10"), (10, "at_least_10")]:
            with self.subTest(ratio=ratio):
                screen = app.geometric_screen(ratio * 200, 177.4, 90, 90, 11.3, 11.3)
                self.assertEqual(screen["region"], expected)
                self.assertIn("provisional", screen["text"])

    def test_embedded_images_and_import(self):
        self.assertFalse(hasattr(app, "root"), "import must not create a GUI window")
        for data in [app.figure1_b64, app.figure2_b64]:
            Image.open(io.BytesIO(base64.b64decode(data))).verify()


if __name__ == "__main__":
    unittest.main()
