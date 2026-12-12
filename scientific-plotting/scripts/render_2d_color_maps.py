"""Render flat parameter grids and labeled matrices as vector SVG, PDF, and proof."""

from dataclasses import dataclass
from functools import lru_cache
from io import BytesIO
from pathlib import Path
from tempfile import TemporaryDirectory
import os
import re
import shutil
import subprocess
import xml.etree.ElementTree as ET

from matplotlib.backends.backend_agg import RendererAgg
from matplotlib.figure import Figure
from matplotlib.font_manager import FontProperties
import numpy as np

from scientific_plotting import load_color_scheme, math_label, plotting_style, publish_outputs, select_palette

PT_PER_MM = 72 / 25.4
SVG = "http://www.w3.org/2000/svg"
PLACEMENTS = ("one-column-document-full-width", "two-column-document-spanning",
              "two-column-document-single-column")


def _array(raw, name):
    a = np.asarray(raw)
    if a.dtype.kind not in "buif":
        raise ValueError(f"{name} must contain real numbers")
    out = a.astype(float)
    if a.dtype.kind in "iu" and not np.array_equal(out.astype(object), a.astype(object)):
        raise ValueError(f"{name} loses integer precision on conversion to double")
    # A mixed Python sequence can round an integer before NumPy infers its dtype.
    if not isinstance(raw, np.ndarray) and a.dtype.kind == "f" and np.any(np.abs(a) >= 2**53):
        large = np.abs(a) >= 2**53
        if not np.array_equal(np.asarray(raw, dtype=object)[large], out[large].astype(object)):
            raise ValueError(f"{name} loses integer precision on conversion to double")
    if a.dtype.kind == "f" and a.dtype.itemsize > out.dtype.itemsize:
        if not np.array_equal(out.astype(a.dtype), a, equal_nan=True):
            raise ValueError(f"{name} loses precision on conversion to double")
    return out


def _vector(raw, name, size=None):
    a = np.atleast_1d(_array(raw, name))
    if a.ndim != 1 or not a.size or not np.isfinite(a).all() or (size is not None and a.size != size):
        raise ValueError(f"Invalid number, shape, or nonfinite entry in {name}")
    return a


def _labels(raw, size, name):
    if isinstance(raw, str):
        raw = [raw]
    if len(raw) != size or any(not isinstance(s, str) or not s.strip() or any(ord(c) < 32 for c in s) for s in raw):
        raise ValueError(f"{name} must contain one nonempty text label per entry")
    return list(raw)


def _rgb(raw, name):
    colors = np.atleast_2d(_array(raw, name))
    if (colors.ndim != 2 or colors.shape[1] != 3 or not colors.size
            or not np.all((colors >= 0) & (colors <= 1))):
        raise ValueError(f"{name} must contain RGB rows in [0, 1]")
    return np.floor(colors * 255 + .5).astype(np.uint8)


def _exclude(panel, keys):
    incompatible = set(keys).intersection(panel)
    if incompatible:
        raise ValueError(f"Incompatible metadata: {', '.join(sorted(incompatible))}")


def _numbers(values):
    for precision in range(6, 18):
        labels = [format(v if v else 0., f".{precision}g").replace("-", "−") for v in values]
        if len(set(labels)) == len(values):
            return labels
    return labels


def _ticks(raw, lo, hi, compact):
    if raw is not None:
        ticks = _vector(raw, "ticks")
        if np.unique(ticks).size != ticks.size or np.any((ticks < lo) | (ticks > hi)):
            raise ValueError("Tick positions must be distinct and inside the axis")
    else:
        step = (hi - lo) / 4
        steps = np.array([1, 2, 2.5, 5, 10]) * 10. ** np.floor(np.log10(step)) if step else [0.]
        step = min(steps, key=lambda v: abs(v - step))
        ticks = np.array([lo, hi])
        if step > 0 and max(abs(lo), abs(hi)) / step < 2**53:
            candidates = np.arange(np.ceil(lo / step), np.floor(hi / step) + 1) * step
            candidates = candidates[(candidates >= lo) & (candidates <= hi)]
            if len(candidates) >= 2:
                ticks = candidates
        if compact and len(ticks) > 3:
            ticks = ticks[[0, len(ticks) // 2, -1]]
    return (ticks - lo) / (hi - lo), _numbers(ticks)


@dataclass
class Axis:
    edges: np.ndarray
    ticks: np.ndarray
    labels: list


def _grid_axis(panel, axis, count, compact):
    edge, center = f"{axis}_edges", f"{axis}_centers"
    centers = _vector(panel[center], center, count) if center in panel else None
    if centers is not None and not (np.all(np.diff(centers) > 0) or np.all(np.diff(centers) < 0)):
        raise ValueError(f"{center} must be strictly monotone")
    if edge in panel:
        edges = _vector(panel[edge], edge, count + 1)
        if centers is not None:
            low = np.minimum(edges[:-1], edges[1:])
            high = np.maximum(edges[:-1], edges[1:])
            if not np.all((centers > low) & (centers < high)):
                raise ValueError(f"Each {center} entry must lie in its cell")
    elif centers is not None and count > 1:
        half = np.diff(centers) / 2
        edges = np.r_[centers[0] - half[0], centers[:-1] + half, centers[-1] + half[-1]]
    else:
        raise ValueError(f"Supply {edge}, or at least two {center}")
    lo, hi = np.min(edges), np.max(edges)
    if not np.isfinite(hi - lo) or hi <= lo:
        raise ValueError(f"Invalid {edge} extent")
    bounds = (edges - lo) / (hi - lo)
    if not (np.all(np.diff(bounds) > 0) or np.all(np.diff(bounds) < 0)):
        raise ValueError(f"{edge} must have strictly monotone, distinguishable boundaries")
    ticks, labels = _ticks(panel.get(f"{axis}_ticks"), lo, hi, compact)
    if axis == "y":
        bounds, ticks = 1 - bounds, 1 - ticks
    return Axis(bounds, ticks, labels)


def _matrix_axis(panel, key, count):
    return Axis(np.arange(count + 1) / count, (np.arange(count) + .5) / count,
                _labels(panel[key], count, key))


@dataclass
class Scale:
    colors: np.ndarray
    stops: np.ndarray | None
    ticks: np.ndarray
    labels: list
    cells: np.ndarray
    category_names: dict | None = None


def _interpolate(values, stops, colors):
    rgb = [np.interp(values, stops, channel) for channel in colors.T]
    return np.floor(np.stack(rgb, axis=-1) + .5).astype(np.uint8)


def _numeric(panel, data, scheme, compact):
    _exclude(panel, ["categories"])
    ref = panel.get("reference")
    if ref is not None:
        ref = _vector(ref, "reference", 1)[0]
    key = "sequential_colors" if ref is None else "diverging_colors"
    if "colors" not in panel and key not in scheme:
        raise ValueError(f"Supply panel colors or select a scheme with {key}.")
    colors = _rgb(panel["colors"] if "colors" in panel else scheme[key], "colors")
    if len(colors) < 2 or (ref is not None and len(colors) % 2 != 1):
        raise ValueError("A ramp needs two stops or more, and an odd number around a reference")
    if "limits" in panel:
        lo, hi = _vector(panel["limits"], "limits", 2)
        if hi <= lo or np.any((data < lo) | (data > hi)):
            raise ValueError("Increasing limits must contain all observed values")
    elif not data.size:
        raise ValueError("Supply limits for an entirely missing numeric panel")
    elif ref is None:
        lo, hi = data.min(), data.max()
    else:
        radius = np.max(np.abs(data - ref))
        lo, hi = ref - radius, ref + radius
    if not np.isfinite(hi - lo):
        raise ValueError("Invalid numerical scale span")
    stops = np.linspace(0, 1, len(colors))
    if hi == lo:
        if "color_ticks" in panel and not np.array_equal(_vector(panel["color_ticks"], "color_ticks"), [lo]):
            raise ValueError("A constant scale has exactly one tick")
        swatch = _interpolate(.5, stops, colors)
        return Scale(np.stack([swatch, swatch]), np.array([0, 1]), np.array([.5]),
                     _numbers([lo]), np.tile(swatch, (data.size, 1)))
    if ref is not None:
        if not lo < ref < hi:
            raise ValueError("The reference must be inside the color limits")
        midpoint = (ref - lo) / (hi - lo)
        half = len(colors) // 2 + 1
        stops = np.r_[np.linspace(0, midpoint, half), np.linspace(midpoint, 1, half)[1:]]
    ticks, labels = _ticks(panel.get("color_ticks"), lo, hi, compact)
    return Scale(colors, stops, ticks, labels, _interpolate((data - lo) / (hi - lo), stops, colors))


def _categories(panel, data, scheme):
    _exclude(panel, ["reference", "limits", "color_ticks", "colors"])
    category = panel["categories"]
    codes = _vector(category["codes"], "category codes")
    names = _labels(category["labels"], len(codes), "category labels")
    if len(np.unique(codes)) != len(codes):
        raise ValueError("Category codes must be distinct")
    if "colors" in category:
        colors = _rgb(category["colors"], "category colors")
    else:
        palette = _rgb(select_palette(scheme, "flat_categories", palette=category.get("palette")),
                       "categorical palette")
        if "palette_indices" not in category:
            raise ValueError("Provide category colors or select rows with palette_indices.")
        ids = _vector(category["palette_indices"], "palette_indices", len(codes))
        if not np.all((ids == ids.astype(int)) & (ids >= 1) & (ids <= len(palette))):
            raise ValueError("palette_indices must be valid one-based scheme rows")
        colors = palette[ids.astype(int) - 1]
    if len(colors) != len(codes) or not np.all(np.isin(data, codes)):
        raise ValueError("The verified category mapping must cover every observed code")
    order = np.argsort(codes)
    pixels = colors[order[np.searchsorted(codes[order], data)]]
    return Scale(colors, None, (np.arange(len(codes)) + .5) / len(codes),
                 names, pixels, dict(zip(codes, names)))


@dataclass
class Panel:
    matrix: bool
    x: Axis
    y: Axis
    scale: Scale
    rgb: np.ndarray
    values: np.ndarray
    missing: np.ndarray
    swatch: np.ndarray
    missing_label: str
    annotate: str
    value_format: str
    labels: dict
    display: dict


def _prepare(raw, scheme, compact):
    if raw["geometry"] not in ("grid", "matrix") or raw["scale"] not in ("numeric", "categorical"):
        raise ValueError("Specify geometry ('grid' or 'matrix') and scale ('numeric' or 'categorical')")
    values = _array(raw["values"], "values")
    if values.ndim != 2 or not values.size:
        raise ValueError("values must be a nonempty 2D array")
    missing = np.isnan(values)
    if "missing_mask" in raw:
        mask = np.asarray(raw["missing_mask"])
        if mask.dtype != bool or mask.shape != values.shape:
            raise ValueError("missing_mask must be boolean and match values")
        missing |= mask
    data = values[~missing]
    if not np.isfinite(data).all():
        raise ValueError("Identify infinite values in missing_mask")
    nr, nc = values.shape
    matrix = raw["geometry"] == "matrix"
    if matrix:
        _exclude(raw, ["x_edges", "y_edges", "x_centers", "y_centers", "x_ticks", "y_ticks"])
        x, y = _matrix_axis(raw, "column_labels", nc), _matrix_axis(raw, "row_labels", nr)
    else:
        _exclude(raw, ["column_labels", "row_labels"])
        x, y = _grid_axis(raw, "x", nc, compact), _grid_axis(raw, "y", nr, compact)
    scale = (_numeric(raw, data, scheme, compact) if raw["scale"] == "numeric"
             else _categories(raw, data, scheme))
    swatch = _rgb(raw.get("missing_color", np.array([232, 232, 229]) / 255), "missing_color")
    if len(swatch) != 1:
        raise ValueError("Supply a single missing color")
    swatch = swatch[0]
    if missing.any():
        used = np.vstack((scale.cells, scale.colors))
        if np.any(np.all(used == swatch, axis=1)):
            if "missing_color" in raw:
                raise ValueError("The missing color matches an observed color")
            choices = np.array([[c]*3 for c in (250, 40, 150, 95, 210)])
            distinct = np.unique(used.astype(float), axis=0)
            distances = [np.sum((distinct - c)**2, axis=1).min() for c in choices]
            if max(distances) == 0:
                raise ValueError("Supply a distinct missing color")
            swatch = choices[np.argmax(distances)]
    rgb = np.empty((*values.shape, 3), dtype=np.uint8)
    rgb[~missing], rgb[missing] = scale.cells, swatch
    fmt, annotate = raw.get("value_format", "%g"), raw.get("annotate", "auto")
    if not re.fullmatch(r"%[+]?(?:\.(?:\d|1[0-7]))?[eEfFgG]", fmt) or annotate not in ("auto", "on", "off"):
        raise ValueError("Invalid numeric value_format or annotate mode")
    labels = {k: raw.get(k, "") for k in ("title", "x_label", "y_label", "color_label")}
    display = raw.get("display", {})
    if set(display) - labels.keys():
        raise ValueError("Unknown display label")
    if any(not isinstance(s, str) or any(ord(c) < 32 for c in s) for s in labels.values()):
        raise ValueError("Panel titles and axis labels must be single-line text")
    for k, atoms in display.items():
        labels[k] = math_label(atoms)
    missing_label = _labels(raw.get("missing_label", "NA"), 1, "missing_label")[0]
    return Panel(matrix, x, y, scale, rgb, values, missing, swatch,
                 missing_label, annotate, fmt, labels, display)


@dataclass
class View:
    panel: Panel
    left: float
    right: float
    top: float
    footer: float
    min_width: float
    min_height: float
    ann_width: float
    ann_height: float
    notes: dict
    y_gap: float
    bar_gap: float
    bar_width: float
    missing_width: float


def _span(positions, sizes):
    order = np.argsort(positions)
    if len(order) < 2:
        return 0
    sizes = np.asarray(sizes)[order]
    return np.max(((sizes[1:] + sizes[:-1]) / 2 + 1.1) / np.diff(positions[order]))


def _view(p, fs, compact, width, measure):
    lw = {k: measure(s, k in p.display, k == "title") for k, s in p.labels.items()}
    lh = {k: max(fs, metric[1]) if p.labels[k] else 0 for k, metric in lw.items()}
    tick_widths = [measure(s)[0] for s in p.x.labels]
    bar_gap, bar_width = (4.5, 3.6) if compact else (10., 5.7)
    y_gap = max(measure(s)[0] for s in p.y.labels) + 4 + .45*fs
    left = max(max(tick_widths)/2, y_gap + lh["y_label"], 3)
    right = max(max(tick_widths)/2, bar_gap + bar_width + 4 + max(measure(s)[0] for s in p.scale.labels),
                bar_gap + (bar_width + lw["color_label"][0]) / 2)
    min_w = max(2*fs, _span(p.x.ticks, tick_widths), lw["x_label"][0] - 2*min(left, right),
                lw["title"][0] - right)
    min_h = max(2*fs, _span(p.y.ticks, [fs]*len(p.y.ticks)),
                _span(p.scale.ticks, [fs]*len(p.scale.ticks)), lw["y_label"][0])
    if p.matrix:
        min_w = max(min_w, len(tick_widths)*max(tick_widths))
    if p.missing.any():
        min_w = max(min_w, measure(f"{p.missing_label} = missing")[0]+fs+4-right)
    notes = {}
    ann_w = ann_h = float("inf")
    if p.annotate == "on" or (p.annotate == "auto" and p.matrix and not compact and p.values.shape[1]*.4*fs < width):
        for value in np.unique(p.values[~p.missing]):
            notes[value] = ((p.value_format % value).replace("-", "−") if p.scale.category_names is None
                            else p.scale.category_names[value])
        text_widths = {v: measure(s)[0] for v, s in notes.items()}
        ann_w = 0
        for c, dx in enumerate(np.abs(np.diff(p.x.edges))):
            widths = [text_widths[v] for v in np.unique(p.values[~p.missing[:, c], c])]
            if p.missing[:, c].any():
                widths.append(measure(p.missing_label)[0])
            ann_w = max(ann_w, (max(widths)+2) / dx)
        ann_h = (fs+2) / np.min(np.abs(np.diff(p.y.edges)))
        if p.annotate == "on":
            min_w, min_h = max(min_w, ann_w), max(min_h, ann_h)
    top = 5 + (lh["title"]+3 if lh["title"] else 0) + max(lh["color_label"]+.6*fs, fs*.55)
    footer = fs + 8 + (lh["x_label"]+3 if lh["x_label"] else 0)
    if p.missing.any():
        footer += fs+5
    return View(p, left, right, top, footer, min_w, min_h, ann_w, ann_h, notes,
                y_gap, bar_gap, bar_width, measure(p.missing_label)[0])


def _element(parent, tag, **attrs):
    return ET.SubElement(parent, f"{{{SVG}}}{tag}", {
        name.replace("_", "-"): (f"{value:.9g}" if isinstance(value, (float, np.floating)) else str(value))
        for name, value in attrs.items()
    })


def _hex(color):
    return "#{:02x}{:02x}{:02x}".format(*color)


def _cells(group, xe, ye, rgb):
    # Draw neighboring runs of equal color as one region, retaining all outer
    # boundaries. Alternating underpaint prevents PDF-viewer hairline seams.
    keys = rgb.astype(np.uint32) @ np.array([65536, 256, 1], dtype=np.uint32)
    if xe[-1] < xe[0]:
        xe, keys = xe[::-1], keys[:, ::-1]
    if ye[-1] < ye[0]:
        ye, keys = ye[::-1], keys[::-1]
    nr, nc = keys.shape
    row, col = np.nonzero(np.c_[np.ones(nr, dtype=bool), keys[:, 1:] != keys[:, :-1]])
    last = np.r_[col[1:], nc]
    end_row = np.r_[row[1:] != row[:-1], True]
    last[end_row] = nc
    colors = keys[row, col]
    x0, x1, y0, y1 = xe[col], xe[last], ye[row], ye[row+1]
    start = np.flatnonzero(np.r_[True, end_row[:-1]])
    under_x = (np.arange(len(row)) - start[row]) % 2 == 0
    under_y = row % 2 == 0
    low, high = under_x & (col > 0), under_x & (last < nc)
    x0[low] -= np.minimum(.65, (x0[low] - xe[col[low]-1])/2)
    x1[high] += np.minimum(.65, (xe[last[high]+1] - x1[high])/2)
    low, high = under_y & (row > 0), under_y & (row+1 < nr)
    y0[low] -= np.minimum(.65, (y0[low] - ye[row[low]-1])/2)
    y1[high] += np.minimum(.65, (ye[row[high]+2] - y1[high])/2)
    layer = 2*(~under_y).astype(np.uint32) + (~under_x).astype(np.uint32)
    group_keys = (layer << 24) + colors
    order = np.argsort(group_keys)
    partitions = np.flatnonzero(np.r_[True, np.diff(group_keys[order]) != 0, True])
    for first, end in zip(partitions[:-1], partitions[1:]):
        for idx in range(first, end, 1024):
            selected = order[idx:min(idx+1024, end)]
            commands = (f"M{a:.6f},{b:.6f}H{c:.6f}V{d:.6f}H{a:.6f}Z"
                        for a, b, c, d in zip(x0[selected], y0[selected], x1[selected], y1[selected]))
            _element(group, "path", fill=f"#{colors[selected[0]]:06x}", d="".join(commands))


def _frame(group, name, x, y, w, h):
    _element(group, "rect", id=name, x=x, y=y, width=w, height=h, fill="none")
    _element(group, "rect", x=x-.25, y=y-.25, width=w+.5, height=h+.5,
             fill="none", stroke="#29373c", stroke_width=.5)


def _draw_panel(fig, group, view, index, x, y, w, h, fs):
    p = view.panel
    name = f"panel-{index}"
    g = _element(group, "g", id=name)
    W, H = fig.get_size_inches()*72

    def text(xp, yp, s, *, align="center", va="baseline", rotation=0, color="#172429", key=None):
        if s:
            fig.text(xp/W, 1-yp/H, s, ha=align, va=va, rotation=rotation,
                     rotation_mode="anchor",
                     fontweight="bold" if key == "title" and key not in p.display else "normal",
                     fontsize=fs, color=color, parse_math=key in p.display)

    def tick(x1, y1, x2, y2):
        _element(g, "path", d=f"M{x1:.7f},{y1:.7f}L{x2:.7f},{y2:.7f}",
                 stroke="#29373c", stroke_width=.5)

    xe, ye = x+w*p.x.edges, y+h*p.y.edges
    _cells(_element(g, "g", id=name+"-cells"), xe, ye, p.rgb)
    if p.matrix and min(np.min(abs(np.diff(xe))), np.min(abs(np.diff(ye)))) >= fs:
        commands = ([f"M{pos:.6f},{y:.6f}v{h:.6f}" for pos in xe[1:-1]]
                    + [f"M{x:.6f},{pos:.6f}h{w:.6f}" for pos in ye[1:-1]])
        if commands:
            _element(g, "path", d="".join(commands), fill="none", stroke="white", stroke_width=.4)
    annotate = view.ann_width <= w+1e-6 and view.ann_height <= h+1e-6
    if annotate:
        cells = np.ndindex(p.values.shape)
    else:
        room = (np.abs(np.diff(xe)) >= view.missing_width+.5) & (np.abs(np.diff(ye))[:, None] >= fs)
        cells = zip(*np.nonzero(p.missing & room)) if p.matrix else ()
    for r, c in cells:
        color = p.rgb[r,c]/255
        linear = np.where(color <= .04045, color/12.92, ((color+.055)/1.055)**2.4)
        ink = "#101418" if linear @ [.2126,.7152,.0722] > .179 else "white"
        label = p.missing_label if p.missing[r, c] else view.notes[p.values[r, c]]
        text((xe[c]+xe[c+1])/2, (ye[r]+ye[r+1])/2, label, va="center", color=ink)
    _frame(g, name+"-frame", x, y, w, h)
    for at, label in zip(p.x.ticks, p.x.labels):
        pos = x + w*at
        if not p.matrix:
            tick(pos, y+h, pos, y+h+1.7)
        text(pos, y+h+fs+1.2, label)
    for at, label in zip(p.y.ticks, p.y.labels):
        pos = y+h*at
        if not p.matrix:
            tick(x, pos, x-1.7, pos)
        text(x-2.8, pos, label, align="right", va="center")

    text(x, 2+fs, p.labels["title"], align="left", key="title")
    text(x+w/2, y+h+2*fs+5, p.labels["x_label"], key="x_label")
    text(x-view.y_gap, y+h/2, p.labels["y_label"], rotation=90, va="bottom", key="y_label")
    xb = x+w+view.bar_gap
    if p.scale.stops is None:
        count = len(p.scale.colors)
        for i in reversed(range(count)):
            _element(g, "rect", x=xb, y=y+h*(1-(i+1)/count), width=view.bar_width,
                     height=h/count+min(.5,h/count)*(i>0), fill=_hex(p.scale.colors[i]))
    else:
        grad = _element(_element(g, "defs"), "linearGradient", id=name+"-scale",
                        x1="0", y1="1", x2="0", y2="0", color_interpolation="sRGB")
        for stop, color in zip(p.scale.stops, p.scale.colors):
            _element(grad, "stop", offset=stop, stop_color=_hex(color))
        _element(g, "rect", x=xb, y=y, width=view.bar_width, height=h, fill=f"url(#{name}-scale)")
    _frame(g, name+"-colorbar-frame", xb, y, view.bar_width, h)
    text(xb+view.bar_width/2, y-4, p.labels["color_label"], key="color_label")
    for at, label in zip(p.scale.ticks, p.scale.labels):
        pos = y+h*(1-at)
        if p.scale.stops is not None:
            tick(xb+view.bar_width, pos, xb+view.bar_width+2, pos)
        text(xb+view.bar_width+3.6, pos, label, align="left", va="center")
    if p.missing.any():
        yp = y+h+view.footer-fs-1
        _element(g, "rect", x=x, y=yp, width=fs, height=fs, fill=_hex(p.swatch))
        text(x+fs+3, yp+.85*fs, f"{p.missing_label} = missing", align="left")


def _svg(panels, options, target):
    count = len(panels)
    placement = options.get("placement", PLACEMENTS[0])
    if placement not in PLACEMENTS:
        raise ValueError(f"Unknown placement: {placement}")
    in_column = placement == "two-column-document-single-column"
    compact = in_column and count == 2
    standard = 82.5 if in_column else (100 if count == 1 else 170)
    limit = options.get("available_width_mm", float("inf"))
    exact = options.get("width_mm")
    width = min(standard, limit) if exact is None else exact
    fs = options.get("font_size_pt", 7 if compact else 8)
    if not np.isfinite([fs, width]).all() or min(fs, width) <= 0 or np.isnan(limit) or width > limit:
        raise ValueError(f"Invalid font size or requested/available width ({width}, {limit} mm)")
    width *= PT_PER_MM
    max_w = (standard * PT_PER_MM if in_column and "available_width_mm" not in options
             else limit * PT_PER_MM)
    if exact is not None:
        max_w = width
    gutter, pad = (5 if compact else 5*PT_PER_MM), 2
    with plotting_style(fs):
        # Measure at 72 dpi, where one display unit is one publication point.
        renderer = RendererAgg(1, 1, 72)

        @lru_cache(maxsize=None)
        def measure(s, math=False, bold=False):
            if not s:
                return 0., 0.
            prop = FontProperties(family="Times New Roman", size=fs, weight="bold" if bold else "normal")
            w, h, _ = renderer.get_text_width_height_descent(s, prop, ismath=math)
            return w, h

        scheme = load_color_scheme(options["scheme_id"]) if "scheme_id" in options else load_color_scheme()
        views = [_view(_prepare(panel, scheme, compact), fs, compact, width, measure) for panel in panels]
        extras = sum(v.left+v.right for v in views) + 2*pad + (count-1)*gutter
        min_frame = max(v.min_width for v in views)
        required = extras + count*min_frame
        if required > max_w+1e-7:
            raise ValueError(f"At {fs:g} pt the layout requires at least {np.ceil(required/PT_PER_MM*100)/100:.2f} mm; "
                             f"the available width is {max_w/PT_PER_MM:.2f} mm")
        width = max(width, required)
        frame_w = (width-extras)/count
        if exact is None:
            nominal = 64 if compact else (71 if count==1 and not in_column else 55)*PT_PER_MM
            frame_w = min(frame_w, max(min_frame, nominal))
        frame_h = frame_w
        if count == 1 and not in_column and not views[0].panel.matrix:
            frame_h *= 61/71
        frame_h = max(frame_h, *(v.min_height for v in views))
        y = max(v.top for v in views)
        height = y+frame_h+max(v.footer for v in views)+pad
        figure = Figure(figsize=(width/72, height/72), facecolor="white")
        shapes = ET.Element(f"{{{SVG}}}g", id="map-geometry")
        left = (width-extras-count*frame_w)/2 + pad
        for i, v in enumerate(views, 1):
            _draw_panel(figure, shapes, v, i, left+v.left, y, frame_w, frame_h, fs)
            left += v.left+frame_w+v.right+gutter
        buf = BytesIO()
        figure.savefig(buf, format="svg", bbox_inches=None)
        root = ET.fromstring(buf.getvalue())
        root.set("width", f"{width/PT_PER_MM:.9f}mm")
        root.set("height", f"{height/PT_PER_MM:.9f}mm")
        layer = root.find(f"{{{SVG}}}g[@id='figure_1']")
        # Put vector geometry above the white paper and below the live labels.
        layer.insert(1, shapes)
        ET.register_namespace("", SVG)
        ET.register_namespace("xlink", "http://www.w3.org/1999/xlink")
        ET.ElementTree(root).write(target, encoding="utf-8", xml_declaration=True)
    return width/PT_PER_MM, height/PT_PER_MM


def render_2d_color_maps(panels, options):
    """Render one panel dictionary or a sequence of two in publication order.

    Return absolute paths (svg, pdf, preview) and dimensions (width_mm, height_mm).
    See references/plot-types/2d-color-maps.md for panel and placement fields.
    """
    panels = [panels] if isinstance(panels, dict) else list(panels)
    if len(panels) not in (1, 2) or not all(isinstance(p, dict) for p in panels):
        raise ValueError("Supply one or two panel dictionaries")
    raw_prefix = os.fspath(options["output_prefix"])
    if not raw_prefix.strip() or Path(raw_prefix).is_dir():
        raise ValueError("Supply a filename stem for output_prefix")
    prefix = Path(raw_prefix).expanduser().resolve()
    prefix.parent.mkdir(exist_ok=True, parents=True)
    targets = [Path(str(prefix)+end) for end in (".svg", ".pdf", "_preview.png")]
    with TemporaryDirectory(prefix=".color-map-", dir=prefix.parent) as temp:
        svg, pdf, proof = (Path(temp)/n for n in ("figure.svg", "figure.pdf", "proof.png"))
        w, h = _svg(panels, options, svg)
        inkscape = options.get("inkscape") or shutil.which("inkscape")
        if not inkscape:
            mac = Path("/Applications/Inkscape.app/Contents/MacOS/inkscape")
            inkscape = str(mac) if mac.is_file() else "inkscape"
        subprocess.run([inkscape, str(svg), "--export-area-page", "--export-type=pdf",
                        f"--export-filename={pdf}"], check=True)
        subprocess.run([options.get("pdftoppm", "pdftoppm"), "-f", "1", "-l", "1", "-singlefile",
                        "-r", "600", "-png", str(pdf), str(proof.with_suffix(""))], check=True)
        publish_outputs([svg, pdf, proof], targets)
    return dict(zip(("svg","pdf","preview"), targets), width_mm=w, height_mm=h)
