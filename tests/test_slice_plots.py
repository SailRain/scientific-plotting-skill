"""Exercise the Matplotlib placement, cell mapping, and full-canvas slice export."""

import sys
import tempfile
import unittest
from pathlib import Path

import numpy as np
from PIL import Image

SCRIPTS = Path(__file__).resolve().parents[1] / "scientific-plotting" / "scripts"
sys.path.insert(0, str(SCRIPTS))
from render_slice_plots import render_slice_plots
from scientific_plotting import load_color_scheme, plotting_style, select_palette


def fixture(count):
    palette = np.asarray(load_color_scheme()["categorical_colors"])[[0, 1, 11]]
    categories = dict(codes=[42, -4, 7], colors=palette, labels=["A", "B", "C"])
    slices = []
    for i in range(count):
        x = np.linspace(0, 1, 4+i)**1.4
        y = 10 + 40*np.linspace(0, 1, 5+i)**1.2
        j, k = np.indices((len(y), len(x)))
        values = np.array(categories["codes"])[(i+k+2*j) % 3]
        slices.append(dict(x=x, y=y, S=values, title=f"Slice {i+1}"))
    options = dict(x_ticks=[0, .5, 1], y_ticks=[10, 30, 50], x_label="x",
                   y_label="y", x_text_mode="bottom-per-column")
    return slices, categories, options


NARROW = "two-column-document-single-column"


class SlicePlotTests(unittest.TestCase):
    def test_png_all_faces_and_centers(self):
        slices, categories, options = fixture(5)
        colors = np.round(categories["colors"]*255).astype(int)
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp)/"slice"
            options.update(output_prefix=prefix, preview_width_px=500)
            fig, ax, cb = render_slice_plots(slices, categories, NARROW, options=options)
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), ["slice.png", "slice_preview.png"])
            with Image.open(prefix.with_suffix(".png")) as im:
                self.assertTrue(all(abs(dpi-600)<.05 for dpi in im.info["dpi"]))
                np.testing.assert_allclose(im.size, fig.get_size_inches()*600, atol=1)
                pixels = np.asarray(im.convert("RGB")).astype(int)

            def check_pixels(xy, expected):
                x, y = np.rint(xy).astype(int).T
                np.testing.assert_allclose(pixels[len(pixels)-1-y, x], expected, atol=1)

            np.testing.assert_array_equal(cb.get_ticks(), np.arange(3))
            self.assertEqual([t.get_text() for t in cb.ax.get_yticklabels()], categories["labels"])
            check_pixels(cb.ax.transData.transform([[.5, k] for k in range(3)]), colors)
            for plane, mesh in zip(slices, ax.collections):
                indices = mesh.get_array()
                np.testing.assert_array_equal(np.array(categories["codes"])[indices], plane["S"])
                points = mesh.get_coordinates()
                self.assertEqual(points.shape, (len(plane["y"])+1, len(plane["x"])+1, 2))
                np.testing.assert_allclose(points[0, -1]-points[0, 0], [23, -8])
                np.testing.assert_allclose(points[-1, 0]-points[0, 0], [0, 27])
                edges = np.r_[plane["x"][0], (plane["x"][:-1]+plane["x"][1:])/2, plane["x"][-1]]
                np.testing.assert_allclose(points[0, :, 0]-points[0, 0, 0], 23*edges)
                centers = (points[1:, 1:]+points[:-1, :-1])/2
                check_pixels(ax.transData.transform(centers.reshape(-1, 2)), colors[indices.ravel()])
            self.assertLessEqual(fig.get_figwidth()*25.4, 89)
            self.assertEqual([t.get_gid() for t in ax.texts if t.get_gid().startswith("x_label_")],
                             ["x_label_3", "x_label_4", "x_label_5"])
            self.assertEqual([t.get_gid() for t in ax.texts if t.get_gid().startswith("y_label_")],
                             ["y_label_1", "y_label_4"])
            with Image.open(Path(tmp)/"slice_preview.png") as preview:
                self.assertAlmostEqual(preview.width, 500, delta=1)

    def test_named_palette_in_exported_slice(self):
        planes, categories, options = fixture(1)
        scheme = load_color_scheme("random_boat")
        colors = np.asarray(select_palette(scheme, "slice_categories"))[[10, 0, 4]]
        with tempfile.TemporaryDirectory() as tmp:
            prefix = Path(tmp) / "slice"
            _, ax, cb = render_slice_plots(planes, {**categories, "colors": colors}, NARROW,
                                             options={**options, "output_prefix": prefix})
            mesh = ax.collections[0]
            centers = (mesh.get_coordinates()[1:, 1:] + mesh.get_coordinates()[:-1, :-1]) / 2
            with Image.open(prefix.with_suffix(".png")) as image:
                for axes, points, rgb in [(ax, centers.reshape(-1, 2), colors[mesh.get_array().ravel()]),
                                          (cb.ax, [[.5, i] for i in range(len(colors))], colors)]:
                    xy = np.rint(axes.transData.transform(points)).astype(int)
                    samples = [image.getpixel((int(x), image.height-1-int(y)))[:3] for x, y in xy]
                    np.testing.assert_allclose(samples, rgb*255, atol=1)

    def test_placements(self):
        for placement, count, width, columns in [(NARROW, 1, None, 1), (NARROW, 3, None, 3),
                ("one-column-document-full-width", 8, 184, 4),
                ("two-column-document-spanning", 6, 184, 6)]:
            with self.subTest(placement=placement, count=count):
                planes, categories, o = fixture(count)
                fig, ax, _ = render_slice_plots(planes, categories, placement, width, o)
                xs = [m.get_coordinates()[0, 0, 0] for m in ax.collections]
                self.assertEqual(len(np.unique(xs)), columns)
                self.assertLessEqual(fig.get_figwidth()*25.4, width or 89)

    def test_rich_text_and_fixed_geometry(self):
        planes, categories, o = fixture(1)
        o.update(figure_mm=[85, 60], colorbar_mm=[60, 15, 2, 30], font_size_pt=7)
        o["text_layouts"] = dict(x_label=[dict(text="v", subscript="C", font_angle="italic", subscript_angle="italic")],
                                 y_label=[dict(text="λ", subscript="1", font_angle="italic")],
                                 category_labels=[[dict(text="P", subscript="2")], None, None])
        fig, ax, cb = render_slice_plots(planes, categories, NARROW, None, o)
        with plotting_style(7):
            fig.canvas.draw()
        np.testing.assert_allclose(fig.get_size_inches()*25.4, [85, 60])
        labels = {t.get_gid(): t for t in ax.texts}
        self.assertIn("_{", labels["x_label_1"].get_text())
        self.assertEqual(labels["y_label_1"].get_rotation(), 90)
        self.assertEqual(labels["x_label_1"].get_fontsize(), 7)
        self.assertIn("_{", cb.ax.get_yticklabels()[0].get_text())
        self.assertEqual(cb.ax.get_yticklabels()[1].get_text(), "B")

    def test_precision_and_single_category(self):
        large = 2**63+1
        plane = dict(x=[0., 1.], y=[0., 1.], S=np.full((2, 2), large, dtype=np.uint64))
        categories = dict(codes=np.array([large], dtype=np.uint64), labels=["Only"], colors=[[.4, .6, .8]])
        o = dict(x_ticks=[0, 1], y_ticks=[0, 1])
        _, ax, cb = render_slice_plots([plane], categories, NARROW, options=o)
        np.testing.assert_array_equal(cb.get_ticks(), [0])
        np.testing.assert_array_equal(ax.collections[0].get_array(), np.zeros((2, 2)))
        plane["S"] = np.full((2, 2), float(large))
        with self.assertRaisesRegex(ValueError, "unmapped"):
            render_slice_plots([plane], categories, NARROW, options=o)
        plane["S"] = np.full((2, 2), large, dtype=np.uint64)
        with self.assertRaisesRegex(ValueError, "loses precision"):
            render_slice_plots([dict(plane, x=np.array([2**63, large], dtype=np.uint64))],
                               categories, NARROW, options=o)
        with self.assertRaisesRegex(ValueError, "increasing"):
            render_slice_plots([plane], categories, NARROW,
                              options=dict(o, x_ticks=np.array([1, 0], dtype=np.uint64)))

    def test_invalid_data_and_geometry(self):
        planes, categories, o = fixture(2)
        bad = [(dict(x_ticks=np.arange(0, 1, .01)), "overlap"),
               (dict(x_limits=[.1, 1]), "crop"), (dict(columns=4), "three"),
               (dict(colorbar_mm=[1, 1, 1, 2]), "canvas or colorbar")]
        for delta, message in bad:
            with self.subTest(delta=delta), self.assertRaisesRegex(ValueError, message):
                render_slice_plots(planes, categories, NARROW, None, dict(o, **delta))
        with self.assertRaisesRegex(ValueError, "requires.*mm.*available"):
            render_slice_plots(planes, categories, NARROW, 10, o)
        for field, value, message in [("x", [1, 0], "increasing"), ("S", np.zeros((3, 8)), "row per y"),
                                      ("S", np.full_like(planes[0]["S"], 999), "unmapped")]:
            with self.subTest(field=field), self.assertRaisesRegex(ValueError, message):
                render_slice_plots([dict(planes[0], **{field: value})], categories, NARROW, None, o)


if __name__ == "__main__":
    unittest.main()
