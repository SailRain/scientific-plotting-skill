"""Export the layers of a self-contained circuit SVG on a single PDF page."""

import argparse
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory
from xml.dom import minidom
from xml.parsers.expat import ExpatError

import pymupdf


SVG = "http://www.w3.org/2000/svg"
INKSCAPE = "http://www.inkscape.org/namespaces/inkscape"


def circuit_layers(document):
    """Read the stacking order and reject artwork that would be lost on export."""
    root = document.documentElement
    if root.namespaceURI != SVG or root.localName != "svg":
        raise ValueError("Expected an SVG document.")
    layers = []
    for child in root.childNodes:
        if child.namespaceURI != SVG or child.localName in {
            "title", "desc", "metadata", "defs", "style", "symbol"
        }:
            continue
        layer_id = child.getAttribute("id")
        if child.localName != "g" or not layer_id:
            raise ValueError("Place all visible artwork inside named SVG layer groups.")
        name = child.getAttributeNS(INKSCAPE, "label") or child.getAttribute("data-name") or layer_id
        layers.append((child, name))
    names = [name for _, name in layers]
    expected = ["Wires", "Components"]
    if "Frames" in names:
        expected.insert(0, "Frames")
    if "Labels" in names:
        expected.append("Labels")
    if names != expected:
        raise ValueError("Expected Wires and Components in that order, "
                         "with optional Frames below and optional Labels above.")
    if len({group.getAttribute("id") for group, _ in layers}) != len(layers):
        raise ValueError("Each circuit layer needs a unique SVG id.")
    return layers


def reveal_layer(group):
    """Make an editor-hidden layer exportable while remembering its initial state."""
    style = group.getAttribute("style")
    declarations = {}
    for entry in style.split(";"):
        key, _, value = entry.partition(":")
        declarations[key.strip()] = value.split("!")[0].strip()
    display = declarations.get("display", group.getAttribute("display"))
    visibility = declarations.get("visibility", group.getAttribute("visibility"))
    if display == "none" or visibility in ("hidden", "collapse"):
        group.setAttribute("style", style + ";display:inline!important;visibility:visible!important")
        return False
    return True


def export_circuit_pdf(source, output, inkscape):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output.suffix.lower() != ".pdf" or source == output:
        raise ValueError("Choose a separate .pdf output file.")
    document = minidom.parse(str(source))
    layers = circuit_layers(document)
    # Stage beside the destination so a failed export leaves an existing PDF intact.
    with TemporaryDirectory(dir=output.parent) as directory, pymupdf.open() as result:
        stage = Path(directory)
        art = stage / "art.svg"
        # List controls from top to bottom, then paint in SVG order from back to front.
        controls = {name: result.add_ocg(name, on=reveal_layer(group))
                    for group, name in reversed(layers)}
        art.write_bytes(document.toxml(encoding="utf-8"))
        page = None
        for index, (group, name) in enumerate(layers):
            layer_id = group.getAttribute("id")
            part_pdf = stage / f"layer-{index}.pdf"
            subprocess.run([
                inkscape, str(art), f"--export-id={layer_id}", "--export-id-only",
                "--export-area-page", f"--export-filename={part_pdf}",
            ], check=True)
            with pymupdf.open(part_pdf) as part:
                if len(part) != 1:
                    raise ValueError("A circuit must occupy one SVG page.")
                bounds = part[0].rect
                if page is None:
                    page = result.new_page(width=bounds.width, height=bounds.height)
                elif abs(page.rect - bounds) > 0.001:
                    raise ValueError("The exported layers have different page bounds.")
                if part[0].get_contents():
                    page.show_pdf_page(page.rect, part, oc=controls[name])
        finished = stage / "circuit.pdf"
        result.save(finished, garbage=4, deflate=True)
        finished.replace(output)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="editable circuit SVG")
    parser.add_argument("output", type=Path, help="layered PDF destination")
    parser.add_argument("--inkscape", help="path to the Inkscape executable")
    args = parser.parse_args()
    inkscape = args.inkscape or shutil.which("inkscape")
    if not inkscape:
        mac_app = Path("/Applications/Inkscape.app/Contents/MacOS/inkscape")
        if not mac_app.is_file():
            parser.error("Install Inkscape or supply its executable with --inkscape.")
        inkscape = str(mac_app)
    try:
        export_circuit_pdf(args.source, args.output, inkscape)
    except (ValueError, OSError, ExpatError, subprocess.CalledProcessError) as error:
        parser.exit(1, f"{parser.prog}: {error}\n")


if __name__ == "__main__":
    main()
