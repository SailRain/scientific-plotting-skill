# Slice Plots

Use this workflow to render existing two-dimensional discrete categorical planes as sheared slices. Bifurcation maps and basins of attraction are examples. For a flat map of the same parameter grid, use [2D Color Maps](2d-color-maps.md). Also apply the [scientific plotting workflow](../../SKILL.md) and the selected placement file. This plot type provides placement-aware renderers for [MATLAB](../../scripts/render_slice_plots.m) and [Python](../../scripts/render_slice_plots.py), a [synthetic MATLAB demo](../../scripts/demo_bifurcation_slices.m), and a [three-slice preview](../../assets/default-three-slice-preview.png).

The current workflow focuses on faithfully displaying existing data. Do not run simulations, reclassify data, design classification criteria, or infer dynamical mechanisms. The MATLAB compatibility target is R2020a or later. The MATLAB renderer selects a full-canvas export backend for the installed release, as described in Section 8; this target does not imply that every release has been tested. See the repository README for the releases actually tested.

## 1. Data Sources and Applicability

- Inspect the user-specified data files, metadata, and applicable existing programs first. Do not infer categories, fields, units, parameters, figure count, or grids from reference examples.
- Both renderers support numeric category codes and one shared discrete colorbar. Separate colorbars, continuous numerical planes, RGB images, legends, or missing-value masks require selecting or extending the implementation for the specific task. Do not treat each continuous value as a category or infer classifications from RGB colors.
- Write a small data-adaptation entry point in the user's working directory and save results to an explicit output directory. Treat the original data files as read-only. Do not write real data or generated results into the skill directory, and preserve applicable existing program interfaces.
- Before running, load only this skill's `scripts` directory or one explicitly selected tool directory, and verify the resolved path with MATLAB's `which render_slice_plots` or the Python module's `__file__`.

## 2. Verify Data and Display Semantics

1. Inspect matrices, coordinates, metadata, and any necessary data-generation programs in the user-specified order. Identify conflicting sources. Ask about meanings that cannot be determined; do not infer periods, attractors, units, or parameters from filenames, screenshots, or numerical codes.
2. Use classification criteria from the current data and verified documentation exclusively. For data classified only through P6, do not automatically add P7–P9 or infer that the remaining codes mean MP. Do not interpret basin-of-attraction codes as period counts. If only the semantics are missing and the user accepts code labels, faithfully label the original codes without inventing names.
3. Store original codes, source category names, display names, display order, and RGB colors separately. Display aliases change labels only and do not modify classifications. Merging categories again or changing thresholds falls outside this plotting workflow.
4. The renderer requires rows of `S` to correspond to `y` and columns to `x`. A square matrix's dimensions do not establish its orientation. When coordinate grids are available, check them against the coordinate vectors; otherwise, verify orientation from the data documentation or generation program.
5. Perform coordinate conversions in the adapter. Slices may use different grid sizes and nonuniform sampling; each axis must have at least two finite, strictly increasing points. After confirming orientation, reverse descending coordinates together with the corresponding matrix rows or columns; do not sort only the coordinate vectors.
6. Before plotting, check required fields, matrix dimensions, and category-code coverage. The renderer rejects NaN, Inf, and codes absent from the category table. To display missing data, verify its meaning first, then explicitly configure a separate category or extend mask handling; do not fold it into an arbitrary existing category.

<a id="3-matlab-interface"></a>

## 3. Renderer Interfaces

```matlab
[fig, ax, cb] = render_slice_plots(slices, categories, placement, available_width_mm, options);
```

The [Python renderer](../../scripts/render_slice_plots.py) takes the same four data and placement arguments and an optional options dictionary. Put the skill's `scripts` directory on the task script's import path.

```python
from render_slice_plots import render_slice_plots

fig, ax, cb = render_slice_plots(
    slices, categories, "two-column-document-single-column",
    options={"x_label": "Input drive", "y_label": "Gain",
             "output_prefix": output_dir / "parameter_slices"},
)
```

`slices` is a nonempty MATLAB struct vector or Python sequence of dictionaries with these fields:

| Field | Contents |
|---|---|
| `x`, `y` | Coordinate vectors in display units; at least two finite, strictly increasing samples per axis |
| `S` | Matrix of discrete category codes, with rows corresponding to `y` and columns to `x` |
| `title` | Optional slice parameter text; do not include the automatically generated panel label |
| `source_file` | Optional source path for traceability |
| `metadata` | Optional scalar struct recording unit conversions, parameters, or source information |

`categories` is a scalar struct or dictionary:

- `codes`: a vector of unique numeric codes, which may be nonconsecutive;
- `labels`: display labels with the same length as the code vector;
- `colors`: an `N×3` RGB table in the same order as the codes.

`placement` is the base name of the selected placement file without `.md`: `one-column-document-full-width`, `two-column-document-single-column`, or `two-column-document-spanning`. Supply the available width for the entire canvas in millimeters. For `two-column-document-single-column`, omit the width or pass `[]` (MATLAB) or `None` (Python) to use `89 mm`. Supply the actual available width for either other placement. `options` is optional.

The returned `fig` is an editable figure, `ax` is one shared physical drawing axis containing all slices, and `cb` is the shared colorbar. Established MATLAB scripts can also call `render_bifurcation_slices(slices, categories, options)` directly for manual layout. Both entry points use the same default slice dimensions.

## 4. Category Mapping and Shared Colorbar

- Determine category counts, names, and order from the user's requirements and verified data. Do not prescribe specific categories or a maximum period. Resolve colors through the [shared color-scheme rules](../color-schemes.md): preserve explicit user colors and confirmed mappings; otherwise, select distinguishable colors from the selected scheme, with SailRain as the default. Do not require the first N colors or match scheme provenance labels to data categories. Record the selected palette indices and actual RGB values against the confirmed category display order.
- The colorbar may retain the complete verified category definition or list only the categories actually present in the current data. When the user does not specify, retain complete category metadata if available to support comparison; otherwise, use the verified categories actually present. Both approaches must cover every plotted sample.
- `codes`, `labels`, and `colors` correspond one to one, with their order determining the colorbar order from bottom to top. MATLAB assigns consecutive display indices from 1 to N, and Python uses 0 through N−1. Both place the colorbar boundaries half an index from the centers and retain the category order and source codes in the adapter.
- When the user specifies display aliases, retain source names for data verification and change only `labels`. Reorder codes, labels, and colors together.
- A shared colorbar is appropriate only when category semantics and color mappings are consistent across slices. Equivalent meanings with different codes may be explicitly mapped in the adapter. Do not force different meanings into one definition to share a colorbar.
- By default, place the colorbar on the right, center labels on the color blocks, omit short tick marks, and fix `AxisLocation = 'out'`. For many categories or long labels, increase colorbar space, margins, or canvas height without reducing the default font size.

The following illustrates the interface only and assigns no universal meaning to the codes or colors. It loads the default SailRain scheme and explicitly selects the demo's three colors; another dataset may use a different subset:

```matlab
scheme = load_color_scheme();
palette_indices = [1, 2, 12];
categories.codes = [-4, 7, 42];
categories.labels = {'A', 'B', 'C'};
categories.colors = scheme.categorical_colors(palette_indices, :);
```

The adapter selects colors and passes the explicit RGB array to the renderer. The renderer still requires `categories.colors`; it does not select a scheme or infer category semantics.

## 5. Complete Cells and Slice Rendering

- Render discrete categories as flat colored cells without interpolation, smoothing, or downsampling. MATLAB uses flat, edgeless surfaces and Python uses flat, edgeless `pcolormesh` cells. Both convert `ny×nx` samples to `(ny+1)×(nx+1)` vertices so that every sample has its own colored face and the last row and column are retained.
- Place cell boundaries at the midpoints between adjacent coordinate samples, with the outermost boundaries stopping at the original coordinate endpoints. Generate sheared slices with a two-dimensional affine shear; configure coordinate ranges separately from physical geometry.
- When display ranges are unspecified, use the exact endpoints of the union of coordinates across all slices. Do not apply the `3%` padding used for line plots. Explicit ranges may be larger but must not silently crop any slice samples.
- By default, generate panel labels such as `(a)` and `(b)` in input order. Place them above the slices together with any optional slice parameter text, rotated to match the shear angle. Continue with labels such as `(aa)` after 26 slices.
- Use manually drawn parallelogram borders, a shared hidden physical drawing axis, and a white background. Do not apply the four-sided plot boxes, `innerposition`, or labels inside plot boxes used for line plots.

## 6. Placement and options

The [one-column](../placements/one-column-document-full-width.md), [nonspanning two-column](../placements/two-column-document-single-column.md), and [spanning two-column](../placements/two-column-document-spanning.md) placements all start from a `23 mm` slice width, `27 mm` vertical edges, and an `8 mm` downward drop to the right. The placement-aware renderer uses the available width and measured text to choose the number of columns and calculate the spacing and canvas. Specify only the fields that the task needs to override.

Confirm that the slices use the same horizontal variable meaning, units, scale, display range, and ticks before setting `options.x_text_mode = 'bottom-per-column'`. This mode shows the horizontal tick labels and axis label on the lowest occupied slice in each column, including the slice above an empty position in the last row. Each slice retains its horizontal tick marks. Use the default `each-slice` to draw full horizontal text on every slice when sharing has not been confirmed. The vertical label and tick text appear on the leftmost slice of each row.

`options` is a MATLAB struct or Python dictionary. Omitted fields use defaults or are resolved by the placement-aware renderer. Unknown fields produce an error. Common fields are:

| Field | Purpose |
|---|---|
| `columns` | Explicit number of slices per row. Omit for automatic selection in the placement-aware renderer |
| `slice_width_mm`, `slice_height_mm`, `slice_drop_mm` | Horizontal width, vertical edge height, and downward drop of each slice |
| `slice_gap_mm`, `row_gap_mm` | Gaps between slices and between row silhouettes |
| `margins_mm` | Physical margins in `[left,bottom,right,top]` order |
| `figure_mm`, `colorbar_mm` | Canvas `[width,height]` and colorbar `[left,bottom,width,height]` |
| `x_limits`, `y_limits` | Shared display ranges; empty values use the union of coordinates across all slices |
| `x_ticks`, `y_ticks` | Shared ticks; empty values generate them automatically within the display range |
| `x_label`, `y_label` | Coordinate variables and units |
| `x_text_mode` | `each-slice` (default) or `bottom-per-column` for a verified shared horizontal axis |
| `font_name`, `font_size_pt` | Font and font size; defaults follow the main workflow |
| `panel_labels` | Panel-label list; empty values generate labels automatically in input order |
| `text_layouts` | Optional explicit scientific text layouts for selected labels; see below |
| `title_interpreter`, `label_interpreter` (MATLAB) | `none` or `tex`. Python uses literal strings or explicit `text_layouts` entries |
| `x_label_offset_mm`, `y_label_offset_mm`, `x_tick_offset_mm`, `y_tick_offset_mm`, `title_offset_mm`, `tick_length_mm` | Independent millimeter offsets for horizontal and vertical labels, tick text, titles, and tick marks |
| `border_color`, `line_width_pt` | Parallelogram border color and line width |
| `output_prefix` | Output path and filename without an extension; an empty value creates a figure only |
| `resolution` | PNG export resolution, 600 dpi by default |
| `formats` (MATLAB) | `fig`, `png`, or both |
| `export_backend` (MATLAB) | `auto` (default), `exportgraphics`, or `print`; selects full-canvas PNG export as described in Section 8 |
| `preview_width_px` | Optional preview width in pixels |
| `visible`, `figure_name` (MATLAB) | MATLAB figure visibility and window name |

The placement-aware renderer treats specified gaps and margins as minimums. Explicit `figure_mm` and `colorbar_mm` values are fixed and must fit the plot, text, and available width.

Keep the configured slice dimensions, typography, and labels when resolving fit. If no layout fits the available width, report the required and available widths. Overlapping tick labels on the same axis require a revised tick list or slice dimension. The renderer reports this conflict. See the MATLAB help for the [placement-aware renderer](../../scripts/render_slice_plots.m) and [manual renderer](../../scripts/render_bifurcation_slices.m) for interface details.

### Explicit Scientific Text Layouts

Apply the [shared typography rules](../typography.md) to all displayed mathematics, using declared mathematical fragments in `text_layouts`. The [MATLAB compositor](../../scripts/draw_scientific_text.m) raises subscripts by 2 pt relative to native placement. Python uses Matplotlib's native math layout and performs no subsequent baseline adjustment. Ordinary underscores remain literal in Python labels. Existing string inputs and the renderer signature remain supported. Empty layouts retain the original string display, so adapters must explicitly configure any mathematical subscripts in those labels.

`text_layouts` is an optional MATLAB struct or Python dictionary with the following fields:

| Field | Value |
| --- | --- |
| `x_label`, `y_label` | A scientific text atom vector, used for each displayed label on that coordinate; empty means the original string |
| `panel_labels`, `slice_titles` | Cell vectors with one entry per slice; each nonempty entry is an atom vector, and an empty entry retains the original panel label or title |
| `category_labels` | One entry per category in the verified code/display order; empty entries retain the original colorbar label |

An atom has a literal `text` field and optional `subscript`, `superscript`, font-angle, and point-size fields described in the typography reference. The MATLAB compositor measures the native expression and moves each subscript in the label's local upward direction. Python accepts lists of atom dictionaries through the [shared math label formatter](../../scripts/scientific_plotting.py). Its bundled formatter uses native script sizing; explicit per-run sizes require a task-specific native math layout. This applies equally to sheared horizontal labels, 90-degree vertical labels, titles, and category labels. Do not replace text with Unicode subscript glyphs or raster images.

For example, after verifying that the coordinate is `v_C` and its unit is `s` to the power of mathematical minus one, prepare its displayed form explicitly:

```matlab
options.x_label = 'v_C, s^-1'; % Original display alias retained for traceability.
options.text_layouts.x_label = [ ...
    struct('text', 'v', 'subscript', 'C', 'superscript', '', ...
        'font_angle', 'italic', 'subscript_angle', 'italic', 'superscript_angle', 'normal'), ...
    struct('text', ', s', 'subscript', '', 'superscript', char([8722, 49]), ...
        'font_angle', 'normal', 'subscript_angle', 'normal', 'superscript_angle', 'normal')];
options.text_layouts.slice_titles = { ...
    struct('text', 'p', 'subscript', 'in', 'font_angle', 'italic', 'subscript_angle', 'normal'), [], []};
options.text_layouts.category_labels = { ...
    struct('text', 'P', 'subscript', '1', 'font_angle', 'italic', 'subscript_angle', 'normal'), [], []};
```

Here `v`, the confirmed variable subscript `C`, `p`, and `P` are explicitly italic, while the descriptive subscript `in`, numeric index `1`, unit `s`, and negative unit exponent are upright. Configure Greek variables and other variable subscripts explicitly in the same way; do not italicize arbitrary text or infer a subscript's meaning from its spelling.

The last two lists illustrate three slices and three categories, respectively; adapt their lengths and meanings to the verified inputs. A structured slice title is composed with the original automatic panel prefix unless a structured panel prefix is also supplied. When either part of a combined panel/title is structured, a fallback part requiring TeX interpretation must also receive explicit atoms; the renderer reports this case rather than flattening or guessing its markup. Fully unselected titles retain their original interpreter behavior.

Rich labels remain editable MATLAB text groups. Category replacements occupy the same color-block centers, hide only the corresponding native tick labels, and preserve original display aliases and numeric category codes in figure/colorbar metadata. Their actual text bounds participate in clipping checks. If layout geometry changes, redraw from the original atoms rather than adding another baseline shift to existing runs.

## 7. Real MAT Adaptation and Demo

Verify field meanings, units, and matrix orientation before constructing the interface. For example, when `par_x` is confirmed to be in A, `par_y` in Hz, and rows of `S` correspond to frequency:

```matlab
saved = load(input_file, 'par_x', 'par_y', 'S');
slices(1).x = saved.par_x * 1e3;
slices(1).y = saved.par_y;
slices(1).S = saved.S;
slices(1).title = 'Example parameter label';
slices(1).source_file = input_file;
options.x_label = '{\it A}, mA';
options.y_label = '{\it f}, Hz';
output_dir = tempname(tempdir);
options.output_prefix = fullfile(output_dir, 'my_slices');
[fig, ax, cb] = render_slice_plots(slices, categories, ...
    'two-column-document-single-column', [], options);
```

The actual entry point must explicitly configure the variables in this example; do not discover or guess them automatically. Set the actual directory before calling the skill tools:

```matlab
skill_root = '/path/to/scientific-plotting';
addpath(fullfile(skill_root, 'scripts'), '-begin');
which render_slice_plots
output_dir = tempname(tempdir);
[fig, ax, cb] = demo_bifurcation_slices(3, output_dir);
```

The Python adapter can read the same verified fields with an appropriate MAT reader, or load NumPy arrays from other data formats. Set `x_text_mode="bottom-per-column"` only after confirming that horizontal semantics match. Keep the task's plotting script and the shared category mapping reproducible. When extending or saving a returned Matplotlib figure, wrap the subsequent drawing and export in the same `plotting_style` context.

By default, the demo draws five small synthetic categorical planes within an `89 mm` example column and displays horizontal text on the lowest occupied slice in each column. It loads SailRain and selects categorical palette rows `[1, 2, 12]` for the gray, bright cyan, and magenta colors of the bundled preview. The slice count and output directory may also be specified. When no output directory is provided, it creates a unique directory under MATLAB's `tempdir`, outside the installed skill directory, and reports that path. An explicitly supplied output directory is used as provided. The synthetic inputs illustrate the plotting interface and layout.

## 8. Export, Acceptance Checks, and Reporting

- Deliver the task's runnable `.m` or `.py` script. Both renderers create a figure when `output_prefix` is empty. With a prefix, both export a native 600 dpi PNG directly from the figure. MATLAB also provides editable FIG by default and accepts `formats` to select FIG, PNG, or both. Python has no FIG dependency.
- Export at the resolved canvas width and height with a white background. Optional `preview_width_px` generates a lower-resolution copy with the same physical dimensions. Use the full-resolution PNG for acceptance.
- In MATLAB, `export_backend = 'auto'` uses `exportgraphics` with explicit dimensions and padding on R2025a or later, and full-canvas `print` export on R2020a–R2024b. `export_backend = 'print'` explicitly selects the compatibility path, including on newer releases. `export_backend = 'exportgraphics'` requires R2025a or later because older releases lack the required sizing controls. The main PNG and optional preview use the same selected backend. The `print` path explicitly sets `PaperUnits`, `PaperSize`, `PaperPosition`, and `PaperPositionMode` to preserve the configured canvas; it does not substitute tight cropping for physical dimensions.
- Check file order, sources, matrix orientation, original-code-to-display-index mappings, and all samples, with particular attention to nonuniform grids and the last row and column. Invalid codes, incorrect dimensions, and cropping display ranges must produce explicit errors.
- Verify category names, aliases, colors, order, and alignment with colorbar centers. Do not validate real data against the example category table.
- Check consistency between exported pixels, physical dimensions, and DPI, allowing small differences from integer DPI and pixel rounding. For MATLAB, reopen the FIG to confirm that slices, text, and the colorbar remain editable.
- Check the native canvas against the available width and the displayed slice dimensions against the configured geometry within `0.1 mm`. Verify the selected layout, including the placement of horizontal axis text in a partial final row.
- Inspect the high-resolution PNG and, for MATLAB, the reopened FIG for clipped or overlapping text, the longest colorbar labels, boundary samples, and spacing between rows. Adjust any issues, then export and inspect again.
- For structured labels, verify MATLAB's 2 pt local upward correction or Matplotlib's native placement against the corresponding native expression. Main text and superscripts retain their positions. Check sheared and vertical labels, combined panel/title text, colorbar centers, original label/code metadata, and MATLAB editability after reopening the FIG. Literal underscores and ordinary hyphens must remain literal when configured that way.
- When modifying the general renderer, cover single-slice, three-slice, multirow, different-grid, and custom-category cases. When changing only the layout or adapter entry point, run the relevant checks. Provide program and output links, and distinguish plotting checks from numerical verification of dynamics.

The [synthetic three-slice preview](../../assets/default-three-slice-preview.png) shows the demo's example column layout and example category names, codes, and colors.
