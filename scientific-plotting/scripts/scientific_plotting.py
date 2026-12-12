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


_ROLE_GROUPS = {
    "series": "series", "phase": "series", "flat_categories": "categories",
    "slice_categories": "categories", "objects": "objects",
}
_LEGACY_DEFAULT_GROUPS = {
    "series_pair": "series", "series_triple": "series", "phase": "series",
    "flat_categories": "categories", "slice_categories": "categories",
}


def _rgb_rows(raw, name):
    colors = np.asarray(raw)
    if colors.ndim == 1:
        colors = colors[None, :]
    if (colors.ndim != 2 or colors.shape[1] != 3 or len(colors) == 0
            or colors.dtype.kind not in "fiu" or not np.isfinite(colors).all()
            or np.any((colors < 0) | (colors > 1))):
        raise ValueError(f"{name} requires finite RGB rows in [0, 1].")
    return colors.tolist()


def _load_named_palettes(scheme):
    palettes = scheme.get("named_palettes")
    groups = scheme.get("palette_groups")
    defaults = scheme.get("palette_defaults", {})
    if (not isinstance(palettes, dict) or not palettes
            or not isinstance(groups, dict) or not isinstance(defaults, dict)):
        raise ValueError("Supply named_palettes and palette_groups objects and any role defaults.")
    if any(key in scheme for key in ("waveform_colors", "phase_trajectory_color", "categorical_colors")):
        raise ValueError("Use palette_defaults to define scheme colors when named palettes are present.")
    for name, rows in palettes.items():
        if not re.fullmatch(r"[a-z][a-z0-9_]*", name):
            raise ValueError(f"Invalid palette identifier: {name}")
        palettes[name] = _rgb_rows(rows, name)
    if groups.keys() - set(_ROLE_GROUPS.values()):
        raise ValueError("Unknown palette group.")
    assigned = set()
    for group, names in groups.items():
        if (not isinstance(names, list) or not names
                or any(not isinstance(name, str) or name not in palettes for name in names)
                or len(set(names)) != len(names)):
            raise ValueError(f"{group} must list distinct named palette IDs.")
        assigned.update(names)
    if assigned != palettes.keys():
        raise ValueError("Each named palette must belong to a palette group.")
    legacy = "series_pair" in defaults or "series_triple" in defaults
    if legacy and defaults.keys() != _LEGACY_DEFAULT_GROUPS.keys():
        raise ValueError("The legacy pair/triple format requires all five role defaults.")
    allowed_roles = _LEGACY_DEFAULT_GROUPS if legacy else _ROLE_GROUPS
    for role, value in defaults.items():
        if role not in allowed_roles or role == "objects":
            raise ValueError(f"Unknown palette default: {role}")
        group = allowed_roles[role]
        names = value if isinstance(value, list) else [value]
        if isinstance(value, list) and (role not in ("series", "phase") or legacy):
            raise ValueError(f"The {role} default requires a single palette ID.")
        if not names or any(not isinstance(name, str) or name not in groups.get(group, ()) for name in names):
            raise ValueError(f"The {role} default must name palettes from {group}.")
        if len(names) != len(set(names)):
            raise ValueError(f"The {role} default contains a repeated palette ID.")
    if legacy:
        if len(palettes[defaults["series_pair"]]) < 2 or len(palettes[defaults["series_triple"]]) < 3:
            raise ValueError("Legacy series pair and triple defaults need at least two and three colors.")
    # Retain the direct RGB views used by existing plotting scripts.
    for role, field in (("series_pair" if legacy else "series", "waveform_colors"),
                        ("phase", "phase_trajectory_color"), ("flat_categories", "categorical_colors")):
        if role in defaults:
            value = defaults[role]
            rows = palettes[value[0] if isinstance(value, list) else value]
            scheme[field] = rows[0].copy() if role == "phase" else [row.copy() for row in rows]


_SCHEME_ID = re.compile(r"[a-z][a-z0-9_-]*")
_DIRECT_COLORS = ("categorical_colors", "waveform_colors", "phase_trajectory_color")
_RAMPS = ("sequential_colors", "diverging_colors")


def _scheme_dir():
    return Path(__file__).resolve().parents[1] / "assets" / "color-schemes"


def _read_definition(path):
    with path.open(encoding="utf-8") as source:
        scheme = json.load(source)
    if (not isinstance(scheme, dict) or scheme.get("id") != path.stem
            or not all(isinstance(scheme.get(k), str) and scheme[k].strip()
                       for k in ("display_name", "author", "source_note"))):
        raise ValueError(f"Invalid scheme metadata or filename in {path.name}.")
    return scheme


def list_color_schemes():
    """Discover ID and display name pairs, sorted by ID, from the installed definitions."""
    entries = []
    for path in sorted(_scheme_dir().glob("*.json"), key=lambda path: path.stem):
        if _SCHEME_ID.fullmatch(path.stem) and path.is_file():
            scheme = _read_definition(path)
            entries.append({"id": scheme["id"], "display_name": scheme["display_name"]})
    return entries


def load_color_scheme(name="sailrain"):
    """Load a definition by exact ID or unambiguous, case-insensitive display name."""
    if not isinstance(name, str) or not name.strip():
        raise ValueError("Supply a scheme ID or display name.")
    name = name.strip()
    directory = _scheme_dir()
    if _SCHEME_ID.fullmatch(name) and (directory / (name + ".json")).is_file():
        scheme_id = name
    else:
        entries = list_color_schemes()
        matches = [entry["id"] for entry in entries if entry["display_name"].strip().casefold() == name.casefold()]
        if not matches:
            if name.casefold().endswith(".json") or any(c in name for c in ("/", "\\", "\0")):
                raise ValueError("Supply a scheme ID or display name instead of a file path.")
            raise ValueError(f"Unknown color scheme {name!r}. Use list_color_schemes() to list installed schemes.")
        if len(matches) > 1:
            raise ValueError(f"Ambiguous display name {name!r}. Use an exact scheme ID: {', '.join(matches)}.")
        scheme_id = matches[0]
    scheme = _read_definition(directory / (scheme_id + ".json"))
    if any(key in scheme for key in ("named_palettes", "palette_groups", "palette_defaults")):
        _load_named_palettes(scheme)
    else:
        if not any(key in scheme for key in _DIRECT_COLORS + _RAMPS):
            raise ValueError("A color scheme must define at least one palette or numerical ramp.")
        for key in _DIRECT_COLORS:
            if key not in scheme:
                continue
            rows = _rgb_rows(scheme[key], key)
            if key == "phase_trajectory_color":
                if len(rows) != 1:
                    raise ValueError("A default phase trajectory color requires one RGB row.")
                scheme[key] = rows[0]
            else:
                scheme[key] = rows
    for key in _RAMPS:
        if key in scheme:
            rows = _rgb_rows(scheme[key], key)
            if len(rows) < 2 or (key == "diverging_colors" and len(rows) % 2 == 0):
                raise ValueError(f"{key} needs at least two stops and a middle stop for a diverging scale.")
            scheme[key] = rows
    labels = scheme.get("categorical_source_labels")
    if labels is not None and ("categorical_colors" not in scheme or not isinstance(labels, list)
                               or len(labels) != len(scheme["categorical_colors"])
                               or not all(isinstance(v, str) and v for v in labels)):
        raise ValueError("Source labels must match the categorical palette rows.")
    return scheme


def select_palette(scheme, role, count=None, palette=None):
    """Select RGB rows for a role; count denotes the number of distinct colors needed."""
    if not isinstance(role, str) or role not in _ROLE_GROUPS:
        raise ValueError(f"Unknown palette role: {role}")
    if count is not None and (isinstance(count, bool) or not isinstance(count, (int, np.integer)) or count < 1):
        raise ValueError("count must be a positive integer.")
    group = _ROLE_GROUPS[role]
    if role == "objects" and palette is None:
        raise ValueError("Select an explicit object palette.")
    if palette is not None:
        if not isinstance(palette, str) or palette not in scheme.get("palette_groups", {}).get(group, ()):
            raise ValueError(f"Unknown or incompatible {group} palette: {palette}")
        rows = scheme["named_palettes"][palette]
    elif "named_palettes" in scheme:
        defaults = scheme.get("palette_defaults", {})
        key = role
        if "series_pair" in defaults and group == "series":
            if count is not None and count >= 3:
                key = "series_triple"
            elif role == "series":
                key = "series_pair"
        if key not in defaults:
            raise ValueError(f"No {role} default. Select a named palette, supply colors, or choose another scheme.")
        value = defaults[key]
        if isinstance(value, list):
            tables = scheme["named_palettes"]
            for name in value:
                if count is None or len(tables[name]) >= count:
                    rows = tables[name]
                    break
            else:
                raise ValueError(f"No {role} default provides {count} colors. Specify colors or another palette.")
        else:
            rows = scheme["named_palettes"][value]
    else:
        key = {"phase": "phase_trajectory_color", "series": "waveform_colors"}.get(role, "categorical_colors")
        if key not in scheme:
            raise ValueError(f"No {role} colors. Supply explicit colors or choose another scheme.")
        rows = [scheme[key]] if role == "phase" else scheme[key]
    if count is not None and count > len(rows):
        raise ValueError(f"The selected {role} palette contains {len(rows)} colors; {count} were requested.")
    return [row.copy() for row in rows[:count]]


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
