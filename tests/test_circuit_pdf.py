"""Check native page size, alignment, and switchable artwork in circuit PDFs."""

import importlib.util
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


EXPORTER = Path(__file__).resolve().parents[1] / "scientific-plotting/scripts/export_circuit_pdf.py"
INKSCAPE = shutil.which("inkscape") or "/Applications/Inkscape.app/Contents/MacOS/inkscape"


@unittest.skipUnless(Path(INKSCAPE).is_file() and importlib.util.find_spec("pymupdf"),
                     "Requires Inkscape and PyMuPDF")
class CircuitPdfTest(unittest.TestCase):
    def test_optional_frame_and_hidden_artwork(self):
        import pymupdf

        frame = ('<g id="frame-1" data-name="Frames" style="display:none">'
                 '<rect x="2" y="2" width="80" height="40" fill="red"/></g>')
        for frame_markup in ("", frame):
            with self.subTest(frame=bool(frame_markup)), tempfile.TemporaryDirectory() as folder:
                source = Path(folder) / "example.svg"
                output = source.with_suffix(".pdf")
                source.write_text(
                    '<svg xmlns="http://www.w3.org/2000/svg" width="90pt" height="50pt" '
                    'viewBox="0 0 90 50">' + frame_markup +
                    '<g id="Wires"><path d="M30 28h30" stroke="blue" stroke-width="4"/></g>'
                    '<g id="Components"><circle cx="38" cy="28" r="4" fill="black"/></g></svg>',
                    encoding="utf-8")
                subprocess.run([sys.executable, str(EXPORTER), str(source), str(output),
                                "--inkscape", INKSCAPE], check=True)
                with pymupdf.open(output) as pdf:
                    self.assertEqual(len(pdf), 1)
                    page = pdf[0]
                    self.assertEqual(page.rect, pymupdf.Rect(0, 0, 90, 50))
                    controls = {row["text"]: row for row in pdf.layer_ui_configs()}
                    expected = {"Wires", "Components"}
                    if frame_markup:
                        expected.add("Frames")
                    self.assertEqual(set(controls), expected)
                    self.assertEqual(page.get_pixmap().pixel(38, 28), (0, 0, 0))
                    pdf.set_layer_ui_config(controls["Components"]["number"], action=2)
                    self.assertEqual(page.get_pixmap().pixel(38, 28), (0, 0, 255))
                    self.assertEqual(page.get_pixmap().pixel(10, 10), (255, 255, 255))
                    if frame_markup:
                        self.assertFalse(controls["Frames"]["on"])
                        pdf.set_layer_ui_config(controls["Frames"]["number"], action=0)
                        self.assertEqual(page.get_pixmap().pixel(10, 10), (255, 0, 0))


if __name__ == "__main__":
    unittest.main()
