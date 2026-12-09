"""Shared colors, typography, and full-page export for Python task scripts."""

import json
import math
import re
import subprocess
from collections.abc import Mapping
from contextlib import contextmanager
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib as mpl
import numpy as np
from matplotlib.font_manager import FontProperties, findfont


def load_color_scheme(name="sailrain"):
    """Load the bundled RGB values in their recorded order, relative to this module."""
    if not isinstance(name, str) or not re.fullmatch(r"[a-z][a-z0-9_-]*", name):
        raise ValueError("Use a lowercase color scheme ID, such as 'sailrain'.")
    path = Path(__file__).resolve().parents[1] / "assets" / "color-schemes" / (name + ".json")
    with path.open(encoding="utf-8") as source:
        scheme = json.load(source)
    if scheme["id"] != name or not all(isinstance(scheme.get(k), str) and scheme[k]
                                        for k in ("display_name", "author", "source_note")):
        raise ValueError(f"Invalid metadata in {path}")
    for key in ("categorical_colors", "waveform_colors", "phase_trajectory_color",
                "sequential_colors", "diverging_colors"):
        if key in ("sequential_colors", "diverging_colors") and key not in scheme:
            continue
        colors = np.asarray(scheme[key])
        if colors.ndim == 1 and key in ("categorical_colors", "waveform_colors", "phase_trajectory_color"):
            colors = colors[None, :]
        if (colors.ndim != 2 or colors.shape[1] != 3 or len(colors) == 0
                or colors.dtype.kind not in "fiu" or not np.isfinite(colors).all()
                or np.any((colors < 0) | (colors > 1))):
            raise ValueError(f"Invalid RGB rows in {key} of {path}")
        if key == "phase_trajectory_color" and len(colors) != 1:
            raise ValueError("A phase trajectory requires one RGB row.")
        if key in ("sequential_colors", "diverging_colors") and len(colors) < 2:
            raise ValueError(f"{key} needs at least two stops.")
        if key == "diverging_colors" and len(colors) % 2 == 0:
            raise ValueError("A diverging scale needs a middle stop.")
        scheme[key] = colors[0].tolist() if key == "phase_trajectory_color" else colors.tolist()
    labels = scheme.get("categorical_source_labels")
    if labels is not None and (not isinstance(labels, list) or len(labels) != len(scheme["categorical_colors"])
                               or not all(isinstance(v, str) and v for v in labels)):
        raise ValueError("Source labels must match the categorical palette rows.")
    return scheme


@contextmanager
def plotting_style(font_size=8, font_name="Times New Roman"):
    """Use this context during figure creation, measurement, and export."""
    if not math.isfinite(font_size) or font_size <= 0:
        raise ValueError("Font size must be positive and finite.")
    family = font_name
    for style in ("normal", "italic"):
        findfont(FontProperties(family=[family], style=style), fallback_to_default=False)
    settings = {
        "font.family": [family], "font.size": font_size, "axes.labelsize": font_size,
        "xtick.labelsize": font_size, "ytick.labelsize": font_size, "legend.fontsize": font_size,
        "axes.titlesize": font_size, "figure.titlesize": font_size, "text.usetex": False,
        "mathtext.fontset": "custom", "mathtext.rm": family, "mathtext.it": family + ":italic",
        "mathtext.bf": family + ":bold", "mathtext.cal": family, "mathtext.sf": family,
        "mathtext.tt": family, "mathtext.default": "it", "mathtext.fallback": None,
        "axes.unicode_minus": True, "axes.formatter.use_mathtext": True,
        "pdf.fonttype": 42, "pdf.use14corefonts": False, "svg.fonttype": "none",
        "axes.grid": False, "axes.edgecolor": "black", "axes.labelcolor": "black",
        "xtick.color": "black", "ytick.color": "black", "text.color": "black",
        "figure.facecolor": "white", "axes.facecolor": "white", "savefig.facecolor": "white",
        "savefig.bbox": None, "savefig.transparent": False, "path.simplify": False,
    }
    if "mathtext.bfit" in mpl.rcParams:
        settings["mathtext.bfit"] = family + ":style=italic:weight=bold"
    with mpl.rc_context(settings):
        yield


def _math_run(text, angle):
    if not isinstance(text, str) or angle not in ("normal", "italic"):
        raise ValueError("A mathematical run requires literal text and a normal or italic angle.")
    escapes = {"\\": r"\backslash{}", " ": r"\ ", "_": r"\_", "$": r"\$",
               "{": r"\{", "}": r"\}", "%": r"\%", "#": r"\text{#}", "-": r"\text{-}",
               "^": r"\text{^}", "~": r"\text{~}"}
    literal = "".join(escapes.get(char, char) for char in text)
    command = r"\mathit" if angle == "italic" else r"\mathrm"
    return command + "{" + literal + "}"


def math_label(atoms):
    """Format declared math fragments. An ordinary string is literal display text."""
    if isinstance(atoms, str):
        return atoms.replace("$", r"\$")
    if isinstance(atoms, Mapping):
        atoms = [atoms]
    parts = []
    fields = {"text", "subscript", "superscript", "font_angle", "subscript_angle", "superscript_angle",
              "text_size_pt", "subscript_size_pt", "superscript_size_pt"}
    for atom in atoms:
        if not isinstance(atom, Mapping) or set(atom) - fields or not atom.get("text"):
            raise ValueError("A math atom needs a nonempty text field and recognized typography fields.")
        if any(atom.get(k) is not None for k in ("text_size_pt", "subscript_size_pt", "superscript_size_pt")):
            raise ValueError("Explicit per-run sizes require a task-specific native math layout.")
        run = _math_run(atom["text"], atom.get("font_angle", "normal"))
        for field, marker in (("subscript", "_"), ("superscript", "^")):
            if atom.get(field):
                script = _math_run(atom[field], atom.get(field + "_angle", "normal"))
                run += marker + "{" + script + "}"
        parts.append(run)
    return "$" + "".join(parts) + "$" if parts else ""


def publish_outputs(sources, targets):
    """Install completed sibling outputs and roll back if a replacement fails."""
    sources, targets = list(map(Path, sources)), list(map(Path, targets))
    if not targets or len(sources) != len(targets) or len(set(targets)) != len(targets):
        raise ValueError("Each staged file requires its own destination.")
    for src in sources:
        if not src.is_file() or not src.stat().st_size:
            raise ValueError(f"Missing or empty plot output: {src}")
    lock = Path(str(targets[0]) + ".publish-lock")
    lock.mkdir()
    try:
        with TemporaryDirectory(dir=targets[0].parent) as temp:
            backups, installed = {}, []
            try:
                for i, (src, dest) in enumerate(zip(sources, targets)):
                    if dest.is_dir():
                        raise IsADirectoryError(dest)
                    if dest.exists() or dest.is_symlink():
                        backup = Path(temp) / str(i)
                        dest.replace(backup)
                        backups[dest] = backup
                    src.replace(dest)
                    installed.append(dest)
            except BaseException:
                for dest in reversed(installed):
                    dest.unlink()
                for dest, backup in backups.items():
                    backup.replace(dest)
                raise
    finally:
        lock.rmdir()


def export_vector_pdf(figure, output_pdf, *, dpi=600, pdftoppm="pdftoppm"):
    """Export the complete figure and return the path to its PDF-derived PNG proof."""
    pdf = Path(output_pdf).resolve()
    if pdf.suffix.lower() != ".pdf" or not isinstance(dpi, int) or dpi < 600:
        raise ValueError("Use a .pdf destination and an integer resolution of at least 600 dpi.")
    pdf.parent.mkdir(parents=True, exist_ok=True)
    preview = pdf.with_name(pdf.stem + "_preview.png")
    with TemporaryDirectory(dir=pdf.parent) as temp:
        stage = Path(temp)
        vector = stage / "figure.pdf"
        with mpl.rc_context({"savefig.bbox": None}):
            figure.savefig(vector, format="pdf", dpi=dpi, facecolor="white", transparent=False)
        subprocess.run([str(pdftoppm), "-singlefile", "-r", str(dpi), "-png",
                        str(vector), str(stage / "proof")], check=True)
        publish_outputs([vector, stage / "proof.png"], [pdf, preview])
    return preview
