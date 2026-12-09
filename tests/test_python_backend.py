"""Runtime selection, shared native typography, and paired output regressions."""

from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scientific-plotting" / "scripts"))

import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser

from scientific_plotting import export_vector_pdf, load_color_scheme, math_label, plotting_style, publish_outputs
from select_plot_backend import select_backend


class BackendSelectionTest(unittest.TestCase):
    def test_licensed_matlab_and_explicit_python(self):
        probe = subprocess.CompletedProcess([], 0, "SCIENTIFIC_PLOTTING_READY\n")
        with patch("select_plot_backend.subprocess.run", return_value=probe) as run:
            self.assertEqual(select_backend("auto", "matlab")[0], "matlab")
            self.assertEqual(select_backend("python", "matlab")[0], "python")
            self.assertEqual(run.call_count, 1)

    def test_absent_matlab_and_license_failure(self):
        with patch("select_plot_backend.matlab_executable", return_value=None):
            self.assertEqual(select_backend()[0], "python")
            with self.assertRaisesRegex(RuntimeError, "explicitly requests MATLAB"):
                select_backend("matlab")
        failure = subprocess.CompletedProcess([], 1, "License checkout failed. License Manager Error -5.")
        with patch("select_plot_backend.subprocess.run", return_value=failure):
            self.assertIn("license unavailable", select_backend("auto", "matlab")[2])
            with self.assertRaisesRegex(RuntimeError, "license unavailable"):
                select_backend("matlab", "matlab")

    def test_other_startup_errors_remain_visible(self):
        failure = subprocess.CompletedProcess([], 1, "startup.m: invalid configuration")
        with patch("select_plot_backend.subprocess.run", return_value=failure):
            with self.assertRaisesRegex(RuntimeError, "invalid configuration"):
                select_backend("auto", "matlab")


class PythonPlottingTest(unittest.TestCase):
    def test_scheme_and_labels(self):
        scheme = load_color_scheme()
        self.assertEqual(scheme["id"], "sailrain")
        self.assertEqual(scheme["waveform_colors"][0], [1, 0, 0])
        with self.assertRaises(ValueError):
            load_color_scheme("../sailrain")
        self.assertEqual(math_label("run_1"), "run_1")
        self.assertEqual(math_label("cost $a_b$"), r"cost \$a_b\$")
        label = math_label([{"text": "λ", "font_angle": "italic", "subscript": "N",
                             "subscript_angle": "italic"}, {"text": ", s", "superscript": "−1"}])
        for size in (7, 8):
            with plotting_style(size):
                parser = MathTextParser("path")
                literal = math_label({"text": "Trial-1: CH & P1 #2"})
                glyphs = parser.parse(literal, dpi=72, prop=FontProperties(size=size)).glyphs
                self.assertEqual("".join(chr(g[2]) for g in glyphs), "Trial-1:CH&P1#2")
                glyphs = parser.parse(label, dpi=72, prop=FontProperties(size=size)).glyphs
                visible = [(chr(code), f.postscript_name, pt, y) for f, pt, code, *_, y in glyphs]
                self.assertTrue(all("TimesNewRoman" in row[1] for row in visible))
                self.assertIn("Italic", visible[1][1])
                self.assertLess(visible[1][2], size)
                self.assertLess(visible[1][3], visible[0][3])
                self.assertGreater(visible[-1][3], visible[-3][3])
                self.assertIn("−", [row[0] for row in visible])
                self.assertEqual(mpl.rcParams["svg.fonttype"], "none")

    def test_publish_rollback(self):
        with tempfile.TemporaryDirectory() as root:
            root = Path(root)
            src, dest = root / "new.pdf", root / "old.pdf"
            src.write_bytes(b"new")
            dest.write_bytes(b"old")
            proof = root / "new.png"
            proof.write_bytes(b"new proof")
            blocked = root / "occupied"
            blocked.mkdir()
            with self.assertRaises(IsADirectoryError):
                publish_outputs([src, proof], [dest, blocked])
            self.assertEqual(dest.read_bytes(), b"old")
            self.assertTrue(blocked.is_dir())
            self.assertFalse(Path(str(dest) + ".publish-lock").exists())

    def test_vector_pdf_and_pdf_proof(self):
        with tempfile.TemporaryDirectory() as root, plotting_style():
            fig = Figure(figsize=(2, 1))
            axes = fig.add_axes([.2, .3, .7, .5])
            axes.plot([0, 1], [-1, 1], color="k")
            axes.set_xlabel(math_label({"text": "t", "font_angle": "italic", "subscript": "k",
                                        "subscript_angle": "italic"}))
            pdf = Path(root) / "sample.pdf"
            proof = export_vector_pdf(fig, pdf)
            from PIL import Image
            with Image.open(proof) as png:
                self.assertEqual(png.size, (1200, 600))
            self.assertRegex(subprocess.check_output(["pdfinfo", pdf], text=True), r"Pages:\s+1\b")
            self.assertIn(b"TimesNewRoman", pdf.read_bytes())
            self.assertIn(b"/FontFile2", pdf.read_bytes())
            old = pdf.read_bytes()
            with self.assertRaises(FileNotFoundError):
                export_vector_pdf(fig, pdf, pdftoppm=str(Path(root) / "missing"))
            self.assertEqual(pdf.read_bytes(), old)


if __name__ == "__main__":
    unittest.main()
