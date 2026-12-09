"""Arrange existing categorical parameter planes at their native physical size."""

from dataclasses import dataclass
from functools import lru_cache
from math import atan2, ceil, degrees, floor
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from matplotlib.backends.backend_agg import FigureCanvasAgg
from matplotlib.colors import BoundaryNorm, ListedColormap
from matplotlib.figure import Figure
from matplotlib.text import Text
from matplotlib.transforms import IdentityTransform

from scientific_plotting import math_label, plotting_style, publish_outputs


MM = 25.4
NARROW = "two-column-document-single-column"
WIDE = ("one-column-document-full-width", "two-column-document-spanning")


@dataclass
class _Options:
    columns: int = None
    slice_width_mm: float = 23
    slice_height_mm: float = 27
    slice_drop_mm: float = 8
    slice_gap_mm: float = 2
    row_gap_mm: float = 4
    margins_mm: tuple = (0, 0, 0, 0)
    figure_mm: tuple = None
    colorbar_mm: tuple = None
    x_limits: tuple = None
    y_limits: tuple = None
    x_ticks: tuple = None
    y_ticks: tuple = None
    x_label: str = "x"
    y_label: str = "y"
    x_text_mode: str = "each-slice"
    font_name: str = "Times New Roman"
    font_size_pt: float = 8
    panel_labels: tuple = None
    text_layouts: dict = None
    x_label_offset_mm: float = 5.1
    y_label_offset_mm: float = 5.7
    x_tick_offset_mm: float = 0.8
    y_tick_offset_mm: float = 0.9
    title_offset_mm: float = 2.1
    tick_length_mm: float = 0.5
    border_color: tuple = (0.65, 0.72, 0.77)
    line_width_pt: float = 0.4
    output_prefix: str = ""
    resolution: int = 600
    preview_width_px: int = None


@dataclass(frozen=True)
class _Label:
    x: float
    y: float
    text: str
    role: str
    angle: float = 0
    ha: str = "center"
    va: str = "center"


def _numbers(values, name, size=None):
    array = np.asarray(values)
    if array.dtype.kind not in "ibuf" or not np.isfinite(array).all():
        raise ValueError(f"{name} must contain finite real numbers.")
    # NumPy can promote a mixed Python sequence of large integers to float.
    # A rounded category code must never match a different source category.
    if (not isinstance(values, np.ndarray) and array.dtype.kind == "f"
            and np.any(np.abs(array) >= 2**53)
            and not np.array_equal(np.asarray(values, dtype=object), array.astype(object))):
        raise ValueError(f"{name} loses precision when converted to a numeric array.")
    if size is not None and array.shape != (size,):
        raise ValueError(f"{name} requires a vector with {size} entries.")
    return array


def _coordinates(values, name, size=None):
    arr = _numbers(values, name, size)
    with np.errstate(over="ignore"):
        result = arr.astype(float)
    if (not np.isfinite(result).all() or
            (np.any(np.abs(result) >= 2**53) or arr.dtype.itemsize > result.dtype.itemsize)
            and not np.array_equal(arr.astype(object), result.astype(object))):
        raise ValueError(f"{name} loses precision in plotting coordinates. Convert display units in the adapter.")
    return result


def _axis(values, name):
    arr = _coordinates(values, name)
    if arr.ndim != 1 or len(arr) < 2 or np.any(arr[:-1] >= arr[1:]):
        raise ValueError(f"{name} must be a strictly increasing vector with at least two coordinates.")
    return arr


def _inputs(slices, categories):
    slices = list(slices)
    if not slices:
        raise ValueError("Supply at least one slice.")
    codes = _numbers(categories["codes"], "category codes")
    if codes.ndim != 1 or not len(codes) or len(np.unique(codes)) != len(codes):
        raise ValueError("Supply a nonempty vector of distinct category codes.")
    colors = _numbers(categories["colors"], "category colors")
    if colors.shape != (len(codes), 3) or np.any((colors < 0) | (colors > 1)):
        raise ValueError("Supply one RGB triplet in [0, 1] per category.")
    labels = categories["labels"]
    if isinstance(labels, str) or len(labels) != len(codes) or not all(isinstance(s, str) and s for s in labels):
        raise ValueError("Supply one nonempty label per category.")
    code_index = {code.item(): i for i, code in enumerate(codes)}
    planes = []
    for i, source in enumerate(slices, 1):
        x, y = (_axis(source[k], f"slice {i} {k}") for k in ("x", "y"))
        values = _numbers(source["S"], f"slice {i} S")
        if values.shape != (len(y), len(x)):
            raise ValueError(f"Slice {i} S must have one row per y and one column per x.")
        # Compare the original numeric values with Python's exact integer/float
        # equality. Vectorized search across mixed dtypes can silently round codes.
        observed, inverse = np.unique(values, return_inverse=True)
        try:
            indices = np.array([code_index[value.item()] for value in observed])[inverse].reshape(values.shape)
        except KeyError as exc:
            raise ValueError(f"Slice {i} has an unmapped category: {exc.args[0]}.") from exc
        planes.append((x, y, indices, source.get("title", "")))
    return planes, colors, list(labels)


def _ruler(planes, dimension, limits, ticks):
    low = min(p[dimension][0] for p in planes)
    high = max(p[dimension][-1] for p in planes)
    limits = np.array([low, high]) if limits is None else _coordinates(limits, "axis limits", 2)
    if limits[0] > low or limits[1] < high:
        raise ValueError("The requested limits would crop source cells.")
    with np.errstate(over="ignore"):
        span = limits[1]-limits[0]
    if not np.isfinite(span):
        raise ValueError("The displayed coordinate span overflows. Convert display units in the adapter.")
    ticks = np.linspace(*limits, 5) if ticks is None else _coordinates(ticks, "ticks")
    if ticks.ndim != 1 or np.any(ticks[:-1] >= ticks[1:]) or np.any((ticks < limits[0]) | (ticks > limits[1])):
        raise ValueError("Ticks must form an increasing vector within the limits.")
    return limits, ticks


def _panel_label(index):
    letters = ""
    while index:
        index, remainder = divmod(index-1, 26)
        letters = chr(97+remainder) + letters
    return f"({letters})"


def _display_labels(planes, category_labels, o):
    layouts = o.text_layouts or {}
    if set(layouts) - {"x_label", "y_label", "panel_labels", "slice_titles", "category_labels"}:
        raise ValueError("Unknown field in text_layouts.")

    def names(field, strings):
        entries = layouts.get(field)
        if entries is None:
            return [math_label(s) for s in strings]
        if len(entries) != len(strings):
            raise ValueError(f"text_layouts.{field} must match the number of labels.")
        return [math_label(entry) if entry else math_label(string) for string, entry in zip(strings, entries)]

    if o.panel_labels is None:
        prefixes = [_panel_label(i+1) for i in range(len(planes))]
    elif isinstance(o.panel_labels, str) or len(o.panel_labels) != len(planes):
        raise ValueError("Supply one panel label per slice.")
    else:
        prefixes = o.panel_labels
    axes = [math_label(layouts[k]) if layouts.get(k) else math_label(getattr(o, k)) for k in ("x_label", "y_label")]
    titles = [f"{a} {b}".strip() for a, b in zip(names("panel_labels", prefixes),
                                                 names("slice_titles", [p[3] for p in planes]))]
    return axes, titles, names("category_labels", category_labels)


def _metric(o):
    # At native export resolution, measure unrotated text then rotate its corners
    # about the same alignment anchor used by the final Agg artist.
    probe = Figure(figsize=(1, 1), dpi=o.resolution)
    renderer = FigureCanvasAgg(probe).get_renderer()

    @lru_cache(maxsize=None)
    def offsets(string, angle, ha, va):
        artist = Text(0, 0, string, fontfamily=o.font_name, fontsize=o.font_size_pt,
                      ha=ha, va=va, transform=IdentityTransform())
        artist.set_figure(probe)
        b = artist.get_window_extent(renderer)
        rect = np.array([[b.x0, b.y0], [b.x1, b.y0], [b.x1, b.y1], [b.x0, b.y1]]) * MM / probe.dpi
        c, s = np.cos(np.radians(angle)), np.sin(np.radians(angle))
        return rect @ np.array([[c, s], [-s, c]])

    def polygon(label):
        return offsets(label.text, label.angle, label.ha, label.va) + [label.x, label.y]
    return polygon


def _tick(value):
    return f"{value:g}".replace("-", "−")


def _panel_text(o, rulers, axis_names, title, left, bottom):
    (xlim, xticks), (ylim, yticks) = rulers
    w, h, d = o.slice_width_mm, o.slice_height_mm, o.slice_drop_mm
    angle = -degrees(atan2(d, w))
    texts = [_Label(w/2, h-d/2 + o.title_offset_mm, title, "title", angle)]
    if bottom:
        for tick in xticks:
            u = (tick-xlim[0]) / (xlim[1]-xlim[0])
            texts.append(_Label(w*u, -d*u-o.x_tick_offset_mm, _tick(tick), "x_tick", angle, va="top"))
        texts.append(_Label(w/2, -d/2-o.x_label_offset_mm, axis_names[0], "x_label", angle))
    if left:
        for tick in yticks:
            v = (tick-ylim[0]) / (ylim[1]-ylim[0])
            texts.append(_Label(-o.y_tick_offset_mm, h*v, _tick(tick), "y_tick", ha="right"))
        texts.append(_Label(-o.y_label_offset_mm, h/2, axis_names[1], "y_label", 90))
    return [t for t in texts if t.text]


def _separate_labels(o, given, rulers, axis_names, polygon):
    labels = _panel_text(o, rulers, axis_names, "", True, True)
    slope = atan2(o.slice_drop_mm, o.slice_width_mm)
    for axis, along, out, projection in (
            ("x", [np.cos(slope), -np.sin(slope)], [-np.sin(slope), -np.cos(slope)], np.cos(slope)),
            ("y", [0, 1], [-1, 0], 1)):
        ticks = [polygon(t) for t in labels if t.role == axis+"_tick"]
        spans = sorted((min(p @ along), max(p @ along)) for p in ticks)
        if any(a[1] > b[0]+0.01 for a, b in zip(spans, spans[1:])):
            raise ValueError(f"The {axis} tick labels overlap. Specify fewer ticks or a larger slice.")
        opt = axis+"_label_offset_mm"
        for text in (t for t in labels if t.role == axis+"_label"):
            p = polygon(text)
            extra = max((max(t @ out) + 0.25 - min(p @ out) for t in ticks
                         if min(t @ along) < max(p @ along) and max(t @ along) > min(p @ along)), default=0)
            if extra > 0:
                if opt in given:
                    raise ValueError(f"The specified {opt} overlaps tick text.")
                setattr(o, opt, getattr(o, opt) + extra/projection)


def _clearance(first, second, axis):
    """Rightward or upward clearance for two convex shapes in adjacent slots."""
    cross = 1 - axis
    if (first[:, cross].max() <= second[:, cross].min()
            or second[:, cross].max() <= first[:, cross].min()
            or first[:, axis].max() <= second[:, axis].min()):
        return 0.
    edges = np.vstack([np.roll(p, -1, axis=0) - p for p in (first, second)])
    normals = np.column_stack((-edges[:, 1], edges[:, 0]))
    normals = normals[np.linalg.norm(normals, axis=1) > 1e-8]
    p, q = first @ normals.T, second @ normals.T
    lo, hi = p.min(0)-q.max(0), p.max(0)-q.min(0)
    move = normals[:, axis]
    valid = np.abs(move) > 1e-8
    if np.any((lo[~valid] >= 0) | (hi[~valid] <= 0)):
        return 0.
    a, b = lo[valid]/move[valid], hi[valid]/move[valid]
    start, end = max(np.minimum(a, b)), min(np.maximum(a, b))
    return max(0., end+0.1) if start < end else 0.


def _layout(o, cols, titles, rulers, axis_names, bar_labels, polygon):
    w, h, d = o.slice_width_mm, o.slice_height_mm, o.slice_drop_mm
    n = len(titles)
    rows = ceil(n/cols)
    frame = np.array([[0, 0], [w, -d], [w, h-d], [0, h]])
    labels, shapes = [], []
    for i, title in enumerate(titles):
        texts = _panel_text(o, rulers, axis_names, title, i % cols == 0,
                            o.x_text_mode == "each-slice" or i+cols >= n)
        labels.append(texts)
        shapes.append([frame] + [polygon(t) for t in texts])

    columns = np.arange(n) % cols
    levels = rows-1-np.arange(n)//cols
    origins = np.column_stack((columns*(w+o.slice_gap_mm), levels*(h+d+o.row_gap_mm)+d)).astype(float)
    for axis, positions in ((0, columns), (1, levels)):
        extra = 0.
        for i in range(n):
            candidates = range(i+1, min(n, (i//cols+1)*cols)) if axis == 0 else range((i//cols+1)*cols, n)
            for j in candidates:
                low, high = (i, j) if axis == 0 else (j, i)
                step = positions[high]-positions[low]
                shift = origins[high]-origins[low]
                for p in shapes[low]:
                    for q in shapes[high]:
                        extra = max(extra, _clearance(p, q+shift, axis)/step)
        origins[:, axis] += extra * positions
    all_points = np.concatenate([np.concatenate(s) + xy for s, xy in zip(shapes, origins)])
    left, bottom = all_points.min(0)
    right, top = all_points.max(0)
    body_w = max(origins[:, 0]) + w
    body_h = max(origins[:, 1]) + h
    pad = .45
    margins = np.maximum(o.margins_mm, [-left+pad, -bottom+pad, right-body_w+pad, top-body_h+pad])
    bar_boxes = [polygon(_Label(0, 0, s, "category", ha="left")) for s in bar_labels]
    label_w = max(b[:, 0].max() for b in bar_boxes)
    pitch = max(o.font_size_pt*MM/72, max(np.ptp(b[:, 1]) for b in bar_boxes)+.4)
    bar_h = max(18, len(bar_labels)*pitch)
    chart_right = right+margins[0]
    bar_left = max(margins[0]+body_w+1.5, chart_right+pad)
    min_h = body_h+margins[1]+margins[3]
    if o.colorbar_mm is not None:
        bx, by, bw, bh = o.colorbar_mm
        if bx < chart_right+pad or bh < len(bar_labels)*pitch:
            return None
        min_h = max(min_h, by+bh+pad)
    else:
        bx, bw, bh = bar_left, 1.4, bar_h
        min_h = max(min_h, bh+2*pad)
    min_w = max(margins[0]+body_w+margins[2], bx+bw+1+label_w+pad)
    width, height = (min_w, min_h) if o.figure_mm is None else o.figure_mm
    if width+1e-8 < min_w or height+1e-8 < min_h:
        return None
    if o.colorbar_mm is None:
        by = (height-bh)/2
    origins += [margins[0], margins[1]+(height-body_h-margins[1]-margins[3])/2]
    return (width, height), origins, (bx, by, bw, bh), labels


def _edges(points, limits):
    # Form midpoints in normalized coordinates so a large absolute offset
    # cannot round the edge between two adjacent coordinates onto an endpoint.
    u = (points-limits[0]) / (limits[1]-limits[0])
    edges = np.r_[u[0], u[:-1]+np.diff(u)/2, u[-1]]
    if np.any(edges[:-1] >= edges[1:]):
        raise ValueError("Cell boundaries collapse in the displayed coordinates.")
    return edges


def _render(o, planes, colors, bar_labels, rulers, layout):
    (width, height), origins, bar, labels = layout
    fig = Figure(figsize=(width/MM, height/MM), facecolor="white", dpi=o.resolution)
    FigureCanvasAgg(fig)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, width), ylim=(0, height))
    ax.set_axis_off()
    cmap = ListedColormap(colors)
    bounds = np.arange(len(colors)+1)-.5
    norm = BoundaryNorm(bounds, cmap.N)
    (xlim, xticks), (ylim, yticks) = rulers
    w, h, d = o.slice_width_mm, o.slice_height_mm, o.slice_drop_mm

    def line(x, y, color):
        ax.plot(x, y, color=color, lw=o.line_width_pt, solid_capstyle="butt")

    for i, ((x, y, indices, title), (ox, oy), texts) in enumerate(zip(planes, origins, labels)):
        u, v = np.meshgrid(_edges(x, xlim), _edges(y, ylim))
        mesh = ax.pcolormesh(ox+w*u, oy+h*v-d*u, indices, cmap=cmap, norm=norm, shading="flat",
                             edgecolors="none", antialiased=False, snap=False)
        mesh.set_gid(f"slice_{i+1}")
        line([ox, ox+w, ox+w, ox, ox], [oy, oy-d, oy+h-d, oy+h, oy], o.border_color)
        for tick in xticks:
            u = (tick-xlim[0])/np.ptp(xlim)
            line([ox+w*u]*2, [oy-d*u, oy-d*u-o.tick_length_mm], "black")
        if ox == origins[0, 0]:
            for tick in yticks:
                v = (tick-ylim[0])/np.ptp(ylim)
                line([ox-o.tick_length_mm, ox], [oy+h*v]*2, "black")
        for t in texts:
            ax.text(ox+t.x, oy+t.y, t.text, rotation=t.angle, rotation_mode="anchor",
                    ha=t.ha, va=t.va, fontfamily=o.font_name, fontsize=o.font_size_pt,
                    gid=f"{t.role}_{i+1}")
    bx, by, bw, bh = bar
    cax = fig.add_axes([bx/width, by/height, bw/width, bh/height])
    cb = fig.colorbar(mesh, cax=cax, boundaries=bounds, ticks=np.arange(len(colors)), spacing="uniform")
    cb.set_ticklabels(bar_labels)
    cb.ax.minorticks_off()
    cb.ax.tick_params(which="both", length=0, pad=72/MM)
    cb.outline.set_linewidth(o.line_width_pt)
    for tick in cb.ax.get_yticklabels():
        tick.set_fontfamily(o.font_name)
        tick.set_fontsize(o.font_size_pt)
    return fig, ax, cb


def _validate(o):
    for name in ("slice_width_mm", "slice_height_mm", "font_size_pt"):
        v = getattr(o, name)
        if not np.isfinite(v) or v <= 0:
            raise ValueError(f"{name} must be positive and finite.")
    for name in ("slice_gap_mm", "row_gap_mm", "slice_drop_mm", "tick_length_mm", "line_width_pt",
                 "title_offset_mm", "x_tick_offset_mm", "y_tick_offset_mm", "x_label_offset_mm", "y_label_offset_mm"):
        v = getattr(o, name)
        if not np.isfinite(v) or v < 0:
            raise ValueError(f"{name} must be nonnegative and finite.")
    for name in ("columns", "resolution", "preview_width_px"):
        v = getattr(o, name)
        if v is not None and (not isinstance(v, (int, np.integer)) or v < 1):
            raise ValueError(f"{name} must be a positive integer.")
    if np.any(_numbers(o.margins_mm, "margins_mm", 4) < 0):
        raise ValueError("Margins must be nonnegative.")
    if o.colorbar_mm is not None:
        bar = _numbers(o.colorbar_mm, "colorbar_mm", 4)
        if np.any(bar[:2] < 0) or np.any(bar[2:] <= 0):
            raise ValueError("The colorbar needs a positive size and a nonnegative origin.")
    if o.figure_mm is not None and np.any(_numbers(o.figure_mm, "figure_mm", 2) <= 0):
        raise ValueError("The canvas size must be positive.")
    if o.x_text_mode not in ("each-slice", "bottom-per-column"):
        raise ValueError("Unknown x_text_mode.")


def render_slice_plots(slices, categories, placement, available_width_mm=None, options=None):
    """Return (figure, drawing_axes, colorbar) for ordered dictionaries of existing planes.

    Each plane supplies x, y, S (rows are y), and an optional title. The
    category dictionary supplies codes, labels, and colors in bottom-to-top
    display order. Set options['output_prefix'] to also write the native PNG.
    Lengths and coordinates in the hidden drawing axes are in millimeters.
    """
    given = {} if options is None else options
    o = _Options(**given)
    _validate(o)
    planes, colors, categories = _inputs(slices, categories)
    narrow = placement == NARROW
    if not narrow and placement not in WIDE:
        raise ValueError(f"Unknown placement: {placement}")
    limit = 89 if narrow and available_width_mm is None else available_width_mm
    if limit is None or not np.isfinite(limit) or limit <= 0:
        raise ValueError("Supply the available page width in millimeters.")
    n = len(planes)
    if o.columns is not None:
        if narrow and o.columns > 3:
            raise ValueError("A single column in a two-column document allows at most three slices per row.")
        candidates = [min(o.columns, n)]
    elif narrow:
        candidates = range(min(3, n), 0, -1)
    else:
        candidates = sorted(range(1, min(n, max(1, floor(limit/o.slice_width_mm)))+1),
                            key=lambda c: (ceil(n/c), c))
    rulers = (_ruler(planes, 0, o.x_limits, o.x_ticks), _ruler(planes, 1, o.y_limits, o.y_ticks))
    with plotting_style(o.font_size_pt, o.font_name):
        axis_names, titles, bar_labels = _display_labels(planes, categories, o)
        polygon = _metric(o)
        _separate_labels(o, given, rulers, axis_names, polygon)
        required = np.inf
        for cols in candidates:
            layout = _layout(o, cols, titles, rulers, axis_names, bar_labels, polygon)
            if layout is not None:
                required = min(required, layout[0][0])
                if layout[0][0] <= limit+1e-8:
                    break
        else:
            if not np.isfinite(required):
                raise ValueError("No layout fits the specified canvas or colorbar and its labels.")
            raise ValueError(f"The figure requires {required:.2f} mm of width; {limit:.2f} mm is available.")
        fig, ax, cb = _render(o, planes, colors, bar_labels, rulers, layout)
        # Verify the actual artists at native resolution, including the outer
        # labels that the colorbar positions independently of the slice axes.
        renderer = fig.canvas.get_renderer()
        for artist in [*ax.texts, *cb.ax.get_yticklabels()]:
            box = artist.get_window_extent(renderer)
            if not np.all(np.isfinite(box.extents)) or not np.all(
                    [fig.bbox.contains(x, y) for x, y in box.get_points()]):
                raise ValueError(f"The layout clips the label {artist.get_text()!r}.")
        if o.output_prefix:
            prefix = Path(o.output_prefix)
            prefix.parent.mkdir(parents=True, exist_ok=True)
            targets = [Path(f"{prefix}.png")]
            dpis = [o.resolution]
            if o.preview_width_px:
                targets.append(Path(f"{prefix}_preview.png"))
                dpis.append(o.preview_width_px/fig.get_figwidth())
            with TemporaryDirectory(dir=prefix.parent) as staging:
                files = [Path(staging)/p.name for p in targets]
                for path, dpi in zip(files, dpis):
                    fig.savefig(path, dpi=dpi, facecolor="white", bbox_inches=None)
                publish_outputs(files, targets)
    return fig, ax, cb
