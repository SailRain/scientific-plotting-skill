"""Check native page size, alignment, and switchable artwork in circuit PDFs."""

import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest
from xml.dom import minidom


EXPORTER = Path(__file__).resolve().parents[1] / "scientific-plotting/scripts/export_circuit_pdf.py"
INKSCAPE = shutil.which("inkscape") or "/Applications/Inkscape.app/Contents/MacOS/inkscape"
sys.path.insert(0, str(EXPORTER.parent))


@unittest.skipUnless(importlib.util.find_spec("pymupdf"), "Requires PyMuPDF")
class CircuitPdfTest(unittest.TestCase):
    def test_invalid_layer_stacks(self):
        from export_circuit_pdf import circuit_layers

        for names in (("Wires", "Labels", "Components"),
                      ("Wires", "Components", "Labels", "Labels"),
                      ("Wires", "Components", "Notes"),
                      ("Wires", "Labels")):
            with self.subTest(layers=names), self.assertRaises(ValueError):
                groups = "".join(f'<g id="layer-{i}" data-name="{name}"/>'
                                 for i, name in enumerate(names))
                svg = f'<svg xmlns="http://www.w3.org/2000/svg">{groups}</svg>'
                circuit_layers(minidom.parseString(svg))

    @unittest.skipUnless(Path(INKSCAPE).is_file(), "Requires Inkscape")
    def test_layer_visibility_and_legacy_files(self):
        import pymupdf

        frame = ('<g id="frame-1" data-name="Frames" style="display:none">'
                 '<rect x="2" y="2" width="80" height="40" fill="red"/></g>')
        label = '<text x="46" y="16" font-size="8">R1</text>'
        proofs = set()
        for frame_markup, display in (("", None), (frame, None), ("", "inline"), (frame, "none")):
            with self.subTest(frame=bool(frame_markup), labels=display), \
                    tempfile.TemporaryDirectory() as folder:
                source = Path(folder) / "example.svg"
                output = source.with_suffix(".pdf")
                # Legacy drawings keep the designator with the component.
                labels = f'<g id="Labels" display="{display}">{label}</g>' if display else ""
                source.write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" width="90pt" height="50pt" '
                    'viewBox="0 0 90 50">' + frame_markup +
                    '<g id="Wires"><path d="M30 28h30" stroke="blue" stroke-width="4"/></g>'
                    '<g id="Components"><circle cx="38" cy="28" r="4" fill="black"/>'
                    '<text x="36" y="42" font-size="8">Z</text>' +
                    ("" if labels else label) + '</g>' + labels + '</svg>',
                    encoding="utf-8")
                subprocess.run([sys.executable, str(EXPORTER), str(source), str(output),
                                "--inkscape", INKSCAPE], check=True)
                with pymupdf.open(output) as pdf:
                    self.assertEqual(len(pdf), 1)
                    page = pdf[0]
                    self.assertEqual(page.rect, pymupdf.Rect(0, 0, 90, 50))
                    controls = {row["text"]: row for row in pdf.layer_ui_configs()}
                    expected = ["Components", "Wires"]
                    if frame_markup:
                        expected.append("Frames")
                    if labels:
                        expected.insert(0, "Labels")
                    self.assertEqual(list(controls), expected)
                    if labels:
                        self.assertEqual(controls["Labels"]["on"], display == "inline")
                        self.assertEqual("R1" in page.get_text(), display == "inline")
                        pdf.set_layer_ui_config(controls["Labels"]["number"], action=2)
                        self.assertEqual(page.get_text().split(), ["Z"])
                        pdf.set_layer_ui_config(controls["Labels"]["number"], action=0)
                    self.assertCountEqual(page.get_text().split(), ["Z", "R1"])
                    proofs.add(page.get_pixmap(dpi=600).digest)
                    self.assertEqual(page.get_pixmap().pixel(38, 28), (0, 0, 0))
                    pdf.set_layer_ui_config(controls["Components"]["number"], action=2)
                    self.assertEqual(page.get_text().split(), ["R1"] if labels else [])
                    self.assertEqual(page.get_pixmap().pixel(38, 28), (0, 0, 255))
                    pdf.set_layer_ui_config(controls["Wires"]["number"], action=2)
                    self.assertEqual(page.get_pixmap().pixel(38, 28), (255, 255, 255))
                    self.assertEqual(page.get_pixmap().pixel(10, 10), (255, 255, 255))
                    if frame_markup:
                        self.assertFalse(controls["Frames"]["on"])
                        pdf.set_layer_ui_config(controls["Frames"]["number"], action=0)
                        self.assertEqual(page.get_pixmap().pixel(10, 10), (255, 0, 0))
        # With frames hidden and all text visible, the split must preserve every pixel.
        self.assertEqual(len(proofs), 1)


if __name__ == "__main__":
    unittest.main()
