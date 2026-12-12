"""Runtime selection, shared native typography, and paired output regressions."""

from pathlib import Path
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import mock_open, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scientific-plotting" / "scripts"))

import matplotlib as mpl
import numpy as np
from PIL import Image
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
from matplotlib.mathtext import MathTextParser

from scientific_plotting import export_vector_pdf, list_color_schemes, load_color_scheme, math_label, plotting_style, publish_outputs, select_palette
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

    def test_palette_selection(self):
        current = load_color_scheme()
        self.assertEqual(select_palette(current, "series", 3), current["waveform_colors"])
        self.assertEqual(select_palette(current, "phase"), [current["phase_trajectory_color"]])
        with self.assertRaisesRegex(ValueError, "contains 1"):
            select_palette(current, "phase", 2)

        scheme = load_color_scheme("random_boat")
        palettes = scheme["named_palettes"]
        self.assertEqual(scheme["waveform_colors"], palettes["navy_vermilion"])
        self.assertEqual(scheme["phase_trajectory_color"], palettes["navy_vermilion"][0])
        self.assertEqual(scheme["categorical_colors"], palettes["warm_categories"])
        # Editing a task's resolved RGB must leave the source palette reusable.
        custom = select_palette(scheme, "series", 1)
        custom[0][0] = 1
        self.assertNotEqual(custom[0], select_palette(scheme, "series", 1)[0])
        scheme["waveform_colors"][0][0] = 1
        scheme["phase_trajectory_color"][0] = 1
        scheme["categorical_colors"][0][0] = 1
        for role in ("series", "phase", "flat_categories"):
            self.assertNotEqual(select_palette(scheme, role, 1)[0][0], 1)
        for role in ("series", "phase"):
            for n in (1, 2):
                self.assertEqual(select_palette(scheme, role, n), palettes["navy_vermilion"][:n])
            self.assertEqual(select_palette(scheme, role, 3), palettes["blue_orange_green"])
        self.assertEqual(select_palette(scheme, "slice_categories"), palettes["multicolor_categories"])
        self.assertEqual(select_palette(scheme, "objects", palette="peach_sky"), palettes["peach_sky"])
        for role, count, pal in [("series", 4, None), ("phase", 12, None), ("series", 1, "other"),
                                 ("phase", 2, "ochre"), ("objects", 1, None),
                                 ("slice_categories", 2, "blue_pink"), ("series", 1, "peach_sky"),
                                 ("series", 0, None), ("series", True, None), ("invalid", 1, None)]:
            with self.subTest(role=role, count=count, palette=pal), self.assertRaises(ValueError):
                select_palette(scheme, role, count, pal)

    def test_named_palette_validation(self):
        path = Path(__file__).resolve().parents[1] / "scientific-plotting/assets/color-schemes/random_boat.json"
        for edit in (lambda data: data["named_palettes"].update(unassigned=[[0, 0, 0]]),
                     lambda data: data.update(waveform_colors=[[0, 0, 0]]),
                     lambda data: data["palette_defaults"].update(series="peach_sky"),
                     lambda data: data["palette_defaults"].update(series=[]),
                     lambda data: data["palette_defaults"].update(phase=["ochre", "ochre"]),
                     lambda data: data["palette_defaults"].update(slice_categories=["warm_categories"]),
                     lambda data: data["named_palettes"].update(blue_amber=[[0, 1.1, 0]])):
            data = json.loads(path.read_text(encoding="utf-8"))
            edit(data)
            with patch.object(Path, "open", mock_open(read_data=json.dumps(data))), self.assertRaises(ValueError):
                load_color_scheme("random_boat")

    def test_discovered_bundled_definitions(self):
        entries = list_color_schemes()
        ids = [entry["id"] for entry in entries]
        self.assertEqual(ids, sorted(set(ids)))
        self.assertTrue({"sailrain", "random_boat"}.issubset(ids))
        for entry in entries:
            with self.subTest(scheme=entry["id"]):
                scheme = load_color_scheme(entry["id"])
                self.assertEqual(entry, {"id": scheme["id"], "display_name": scheme["display_name"]})
                for role, group in (("series", "series"), ("objects", "objects"),
                                    ("flat_categories", "categories"), ("phase", "series")):
                    for name in scheme.get("palette_groups", {}).get(group, []):
                        self.assertEqual(select_palette(scheme, role, palette=name),
                                         scheme["named_palettes"][name])

    def test_partial_definitions_and_legacy_thresholds(self):
        metadata = dict(id="sailrain", display_name="Synthetic", author="Synthetic", source_note="Test colors")

        def load(**fields):
            with patch.object(Path, "open", mock_open(read_data=json.dumps({**metadata, **fields}))):
                return load_color_scheme("sailrain")

        red = [[1, 0, 0]]
        rgb = red + [[0, 1, 0], [0, 0, 1]]
        wave = load(waveform_colors=red)
        self.assertEqual(select_palette(wave, "series"), red)
        with self.assertRaisesRegex(ValueError, "phase"):
            select_palette(wave, "phase")
        with self.assertRaisesRegex(ValueError, "palette or numerical ramp"):
            load()
        with self.assertRaisesRegex(ValueError, "Source labels"):
            load(waveform_colors=red, categorical_source_labels=["Class"])
        fields = dict(named_palettes=dict(long=rgb, short=red, classes=red),
                      palette_groups=dict(series=["long", "short"], categories=["classes"]))
        manual = load(**fields)
        self.assertEqual(select_palette(manual, "phase", palette="short"), red)
        with self.assertRaisesRegex(ValueError, "No phase default"):
            select_palette(manual, "phase")
        legacy = load(**fields, palette_defaults=dict(
            series_pair="long", series_triple="long", phase="short", flat_categories="classes",
            slice_categories="classes"))
        with self.assertRaisesRegex(ValueError, "contains 1"):
            select_palette(legacy, "phase", 2)
        self.assertEqual(select_palette(legacy, "phase", 3), rgb)

    def test_named_series_colors_in_exported_pdf(self):
        colors = select_palette(load_color_scheme("random_boat"), "series", 3)
        with tempfile.TemporaryDirectory() as root, plotting_style():
            fig = Figure(figsize=(2, 1))
            ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1), ylim=(0, 1))
            positions = [.25, .5, .75]
            for y, color in zip(positions, colors):
                ax.plot([.1, .9], [y, y], color=color, linewidth=1.)
            proof = export_vector_pdf(fig, Path(root) / "lines.pdf")
            with Image.open(proof) as image:
                for y, rgb in zip(positions, colors):
                    pixel = image.getpixel((image.width // 2, round(image.height * (1-y))))
                    np.testing.assert_allclose(pixel[:3], np.asarray(rgb) * 255, atol=1)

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
