"""Regression checks for the published examples and section conventions."""
import ast
import base64
import io
import json
import sys
import unittest
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import pyLTBC as app


class ReleaseChecks(unittest.TestCase):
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
