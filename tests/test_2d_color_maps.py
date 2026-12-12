"""Exercise the Python color-map entry point with the MATLAB demo and edge cases."""

import csv
import json
import os
import shutil
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from textwrap import dedent
from xml.etree import ElementTree as ET

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scientific-plotting" / "scripts"))
from render_2d_color_maps import render_2d_color_maps
from scientific_plotting import load_color_scheme


def demo_panels():
    fixtures = ROOT / "scientific-plotting" / "assets" / "examples" / "color_maps"

    def load(name):
        with (fixtures / name).open(encoding="utf-8", newline="") as handle:
            header, *rows = csv.reader(handle)
        values = np.array([[np.nan if v == "NA" else float(v) for v in row[1:]] for row in rows])
        return header[1:], [row[0] for row in rows], values

    def edges(centers):
        c = np.array(centers, dtype=float)
        return np.r_[0., (c[1:] + c[:-1]) / 2, 1.]

    drive, gain, rate = load("synthetic_firing_rate.csv")
    columns, rows, weights = load("synthetic_connection_weights.csv")
    return (
        dict(geometry="grid", scale="numeric", values=rate, x_edges=edges(drive), y_edges=edges(gain),
             x_label="Input drive (a.u.)", y_label="Coupling gain (a.u.)", color_label="Hz",
             limits=[0, 50], title="Synthetic firing-rate map"),
        dict(geometry="matrix", scale="numeric", values=weights, row_labels=rows, column_labels=columns,
             x_label="Target neuron", y_label="Source neuron", title="(b) Connection weights",
             color_label="Weight", limits=[-1, 1], reference=0., value_format="%.2f"),
    )


def svg_content(output):
    root = ET.parse(output["svg"]).getroot()
    text = ["".join(node.itertext()).strip() for node in root.findall(".//{*}text")]
    return root, text


class ColorMapTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.prefix = Path(directory.name) / "plot"

    def render(self, panels, **opts):
        return render_2d_color_maps(panels, {"output_prefix": self.prefix, **opts})

    def check_color(self, root, image, frame, u, v, rgb):
        box = root.find(f".//*[@id='{frame}']")
        x, y, width, height = (float(box.get(key)) for key in ("x", "y", "width", "height"))
        px = int((x+width*u)*600/72)
        py = int((y+height*v)*600/72)
        np.testing.assert_allclose(image.getpixel((px, py))[:3], np.array(rgb)*255, atol=3)

    def test_five_placements(self):
        rate, matrix = demo_panels()
        placements = ("one-column-document-full-width", "two-column-document-spanning",
                      "two-column-document-spanning", "two-column-document-single-column",
                      "two-column-document-single-column")
        for i, (placement, width) in enumerate(zip(placements, (100, 100, 170, 82.5, 82.5))):
            with self.subTest(placement=placement, width=width):
                pair = i in (2, 4)
                panel = {**rate, "title": "(a) Firing rate"} if pair else rate
                if i == 4:
                    panel["color_ticks"] = [0, 25, 50]
                output = self.render([panel, matrix] if pair else panel, placement=placement)
                root, text = svg_content(output)
                self.assertEqual(root.findall(".//{*}image"), [])
                self.assertAlmostEqual(float(root.get("width")[:-2]), width, places=2)
                self.assertEqual("N6" in text, pair)
                self.assertEqual("0.90" in text, i == 2)
                self.assertEqual("NA = missing" in text, pair)
                self.assertTrue(output["pdf"].is_file())
                with Image.open(output["preview"]) as image:
                    self.assertAlmostEqual(image.width, width*600/25.4, delta=1.05)
                    self.assertAlmostEqual(image.info["dpi"][0], 600, delta=.05)
                    if i == 2:
                        ramp = load_color_scheme()["diverging_colors"]
                        # Read away from centered text. Matrix row one is at the top:
                        # N1 -> N1 is measured zero, and N4 -> N2 is missing.
                        self.check_color(root, image, "panel-2-frame", .17/6, .2/6, ramp[3])
                        self.check_color(root, image, "panel-2-frame", 1.17/6, 3.2/6,
                                         np.array([232, 232, 229])/255)

    def test_nonuniform_descending_and_asymmetric_midpoint(self):
        p = dict(geometry="grid", scale="numeric", x_edges=[7, 5, 1, -2], y_edges=[6, 4, -1],
                 values=[[-4, -2, 0], [2, 4, 8]], reference=0, limits=[-4, 8],
                 display={"x_label": [{"text":"x", "font_angle":"italic", "subscript":"n",
                                        "subscript_angle":"italic"}]})
        output = self.render(p)
        root, text = svg_content(output)
        self.assertTrue(any("n" in word for word in text))
        ramp = load_color_scheme()["diverging_colors"]
        with Image.open(output["preview"]) as im:
            self.check_color(root, im, "panel-1-frame", 8/9, 1/7, ramp[0])
            self.check_color(root, im, "panel-1-frame", 1.5/9, 1/7, ramp[3])
            self.check_color(root, im, "panel-1-frame", 1.5/9, 4.5/7, ramp[-1])
            self.check_color(root, im, "panel-1-colorbar-frame", .5, 2/3, ramp[3])

    def test_dense_categorical_cells_and_bar(self):
        n = 500
        codes = np.array([30, -2, 9])
        colors = [[.12, .55, .75], [.85, .28, .09], [.23, .68, .35]]
        values = codes[np.add.outer(np.arange(n), np.arange(n)) % 3]
        p = dict(geometry="grid", scale="categorical", values=values,
                 x_edges=np.arange(n+1), y_edges=np.arange(n+1),
                 categories=dict(codes=codes, labels=["Third", "First", "Second"], colors=colors))
        output = self.render(p)
        root, text = svg_content(output)
        self.assertFalse(root.findall(".//{*}image"))
        self.assertTrue(all(label in text for label in p["categories"]["labels"]))
        with Image.open(output["preview"]) as im:
            for row in (0, 151, n-1):
                for col in (0, 90, n-1):
                    self.check_color(root, im, "panel-1-frame", (col+.5)/n, 1-(row+.5)/n,
                                     colors[(row+col) % 3])
            for i, color in enumerate(colors):
                self.check_color(root, im, "panel-1-colorbar-frame", .5, 1-(i+.5)/3, color)

    def test_default_and_named_categorical_palette_rows(self):
        scheme = load_color_scheme("random_boat")
        categories = dict(codes=[20, -4], labels=["First", "Second"], palette_indices=[11, 2])
        panel = dict(geometry="grid", scale="categorical", values=[[20, -4]],
                     x_edges=[0, 1, 2], y_edges=[0, 1], categories=categories)
        other = {**panel, "categories": {**categories, "palette": "blue_yellow_categories"}}
        output = self.render([panel, other], scheme_id="random_boat")
        root, _ = svg_content(output)
        with Image.open(output["preview"]) as image:
            for i, name in enumerate(("warm_categories", "blue_yellow_categories"), start=1):
                colors = scheme["named_palettes"][name]
                for j, row in enumerate(categories["palette_indices"]):
                    self.check_color(root, image, f"panel-{i}-frame", (j+.5)/2, .5, colors[row-1])
                    self.check_color(root, image, f"panel-{i}-colorbar-frame", .5, 1-(j+.5)/2, colors[row-1])
        for overrides in (dict(palette="ochre"), dict(palette_indices=[1, 12])):
            with self.subTest(overrides=overrides), self.assertRaises(ValueError):
                self.render({**panel, "categories": {**categories, **overrides}}, scheme_id="random_boat")
        explicit = [[.1, .2, .3], [.4, .5, .6]]
        output = self.render({**panel, "categories": {**categories, "palette": "unused", "colors": explicit}},
                             scheme_id="random_boat")
        root, _ = svg_content(output)
        with Image.open(output["preview"]) as image:
            self.check_color(root, image, "panel-1-frame", .25, .5, explicit[0])

    def test_new_definitions_in_an_isolated_skill(self):
        skill = self.prefix.parent / "skill"
        scripts = skill / "scripts"
        assets = skill / "assets" / "color-schemes"
        scripts.mkdir(parents=True)
        assets.mkdir(parents=True)
        for filename in ("scientific_plotting.py", "render_2d_color_maps.py"):
            shutil.copyfile(ROOT / "scientific-plotting" / "scripts" / filename, scripts / filename)

        def install(scheme_id, display_name, **fields):
            data = dict(id=scheme_id, display_name=display_name, author="Synthetic", source_note="Test colors",
                        **fields)
            (assets / (scheme_id + ".json")).write_text(json.dumps(data), encoding="utf-8")

        ramp = [[0, .2, 0], [.8, .4, .2]]
        roles = [[.8, 0, .5], [0, .7, .5]]
        long = roles + [[1, 1, 0], [0, .5, 1]]
        install("synthetic-ramp", "Blue / Amber", sequential_colors=ramp)
        install("synthetic", "Synthetic Named", named_palettes=dict(short=roles, long=long, bands=roles),
                palette_groups=dict(series=["short", "long"], categories=["bands"]),
                palette_defaults=dict(series=["short", "long"], flat_categories="bands"))
        for ignored in ("._hidden.json", ".hidden.json", "invalid!.json"):
            (assets / ignored).write_text("not a definition", encoding="utf-8")

        # Run from outside the skill with only the copied scripts on the import path.
        env = {**os.environ, "PYTHONPATH": str(scripts)}
        temp = self.prefix.parent
        def run(code):
            return subprocess.check_output([sys.executable, "-c", code], cwd=temp, env=env, text=True)

        data = json.loads(run(dedent("""
            import json
            from pathlib import Path
            from scientific_plotting import list_color_schemes, load_color_scheme, select_palette
            from render_2d_color_maps import render_2d_color_maps
            scheme = load_color_scheme("  SYNTHETIC NAMED ")
            print(json.dumps([list_color_schemes(), select_palette(scheme, "series", 4)]), flush=True)
            base = dict(geometry="grid", x_edges=[0, 1, 2], y_edges=[0, 1])
            for name, panel, prefix in [
                ("BLUE / AMBER", dict(scale="numeric", values=[[0, 1]]), "ramp"),
                ("synthetic", dict(scale="categorical", values=[[8, 2]],
                    categories=dict(codes=[8, 2], labels=["B", "A"], palette_indices=[2, 1])), "named"),
            ]:
                render_2d_color_maps({**base, **panel}, dict(output_prefix=Path(prefix), scheme_id=name))
            """)))
        self.assertEqual(data, [[dict(id="synthetic", display_name="Synthetic Named"),
                                 dict(id="synthetic-ramp", display_name="Blue / Amber")], long])
        for prefix, expected in (("ramp", ramp), ("named", roles[::-1])):
            root = ET.parse(temp / (prefix + ".svg")).getroot()
            with Image.open(temp / (prefix + "_preview.png")) as image:
                for j, color in enumerate(expected):
                    self.check_color(root, image, "panel-1-frame", (j+.5)/2, .5, color)

        # Duplicate display names remain independently reachable by exact ID.
        install("synthetic-ramp", "Synthetic Named", sequential_colors=ramp)
        lookup = dedent("""
            from scientific_plotting import load_color_scheme
            assert load_color_scheme("synthetic-ramp")["id"] == "synthetic-ramp"
            try:
                load_color_scheme("Synthetic Named")
            except ValueError as error:
                assert "Ambiguous" in str(error) and "synthetic" in str(error)
            else:
                raise AssertionError("Expected ambiguous display name")
            """)
        run(lookup)

    def test_explicit_numeric_ramp_for_scheme_without_scalar_colors(self):
        panel = dict(geometry="grid", scale="numeric", values=[[0, 1]],
                     x_edges=[0, 1, 2], y_edges=[0, 1])
        for extra, field in [({}, "sequential_colors"), ({"reference": .5}, "diverging_colors")]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, field):
                self.render({**panel, **extra}, scheme_id="random_boat")
        colors = [[0, .2, .4], [.8, .6, .4]]
        output = self.render({**panel, "colors": colors}, scheme_id="random_boat")
        root, _ = svg_content(output)
        with Image.open(output["preview"]) as image:
            for i, color in enumerate(colors):
                self.check_color(root, image, "panel-1-frame", (i+.5)/2, .5, color)

    def test_dense_numeric_pdf_keeps_gradient_and_boundary_cells_vector(self):
        n = 500
        row, col = np.indices((n, n))
        values = (.23*row + .77*col) / (n-1)
        samples = {(0, 0): 0., (0, n-1): .75, (n-1, 0): .25, (n-1, n-1): 1.,
                   (250, 249): .5, (249, 250): .86}
        for index, value in samples.items():
            values[index] = value
        panel = dict(geometry="grid", scale="numeric", values=values,
                     x_edges=np.arange(n+1), y_edges=np.arange(n+1), limits=[0., 1.])
        output = self.render(panel, width_mm=145)
        root, _ = svg_content(output)
        self.assertFalse(root.findall(".//{*}image"))
        self.assertIsNotNone(root.find(".//{*}linearGradient"))
        # Poppler lists real XObjects and inline images while ignoring vector
        # shading. Some display-list inspectors sample axial shadings as images.
        images = subprocess.check_output(["pdfimages", "-list", output["pdf"]], text=True)
        self.assertNotRegex(images, r"(?m)^\s*\d+\s+\d+\s+")
        colors = np.asarray(load_color_scheme()["sequential_colors"])
        stops = np.linspace(0, 1, len(colors))

        def expected(value):
            return [np.interp(value, stops, channel) for channel in colors.T]

        with Image.open(output["preview"]) as image:
            for (r, c), value in samples.items():
                self.check_color(root, image, "panel-1-frame", (c+.5)/n, 1-(r+.5)/n, expected(value))
            for value in (.1, .5, .9):
                self.check_color(root, image, "panel-1-colorbar-frame", .5, 1-value, expected(value))

    def test_requested_annotations_and_invalid_metadata(self):
        p = dict(geometry="matrix", scale="numeric", row_labels=["Left", "Right"],
                 column_labels=[f"N{i}" for i in range(12)], values=np.arange(24).reshape(2, 12),
                 annotate="on", value_format="%.6f")
        with self.assertRaisesRegex(ValueError, "requires at least"):
            self.render([p, p], placement="two-column-document-single-column")
        for invalid in (dict(x_edges=[0, 1, .5, 2]), dict(x_centers=[1]),
                        dict(missing_mask=[True]), dict(limits=[2, 4])):
            grid = dict(geometry="grid", scale="numeric", values=[[1, 2, 4]],
                        x_centers=[1, 2, 5], y_edges=[0, 1])
            with self.assertRaises(ValueError):
                self.render({**grid, **invalid})
        grid = dict(geometry="grid", scale="numeric", values=[[0.0, 2**53 + 1]],
                    x_edges=[0, 1, 2], y_edges=[0, 1])
        with self.assertRaisesRegex(ValueError, "loses integer precision"):
            self.render(grid)
        self.assertFalse(self.prefix.with_suffix(".svg").exists())


if __name__ == "__main__":
    unittest.main()
