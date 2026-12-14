# 2D Color Maps

Use this workflow when each position in a flat parameter grid or labeled matrix has a value represented by color. A two-parameter scan of firing rate and a directed connection matrix both fit this description. A flat map of classified dynamical states also fits. Use [Slice Plots](slice-plots.md) when the requested view shears or stacks categorical planes. Use [Independent 2D coordinate plots](independent-2d.md) for paired coordinates drawn as points or lines.

## Map the source to the figure

Inspect the supplied data, accompanying metadata, and relevant generating program. Identify the two axes, their units or labels, the row and column order, the meaning of a cell, and how missing entries are stored. Ask only if an unresolved mapping would change the figure. Preserve the original samples and files.

- **Parameter grid.** Map columns to x and rows to y in their supplied coordinate order. Use the actual cell boundaries when supplied, including uneven intervals and outer edges. For center coordinates alone, derive interior edges halfway between neighboring centers and extend the outer edges by half the adjacent spacing. A singleton axis needs explicit bounds. Keep the first and last samples. Even a 500 × 500 grid can store numerical measurements or category codes.
- **Labeled matrix.** Display the supplied row names from top to bottom and column names from left to right. Carry the axis meanings into the figure, such as source neuron on rows and target neuron on columns. Keep rectangular matrices, the diagonal, measured zeros, and missing entries in their original positions.
- **Numerical values.** Give the colorbar numerical ticks and the quantity or unit from the metadata. Use the sequential scale for ordered magnitude. For a confirmed reference such as zero weight, align the middle color of a diverging scale with that reference, including when the endpoints are asymmetrical. Use a numerical tick at the single value for constant data with no specified limits. An all-missing numerical panel needs a supplied scale. Use the same mapping for cells and colorbar. Interpolating the colors between palette stops leaves the sampled values and cell boundaries intact.
- **Category codes.** Supply a verified code, label, and color for each category, in the intended colorbar order. If the source stores text categories, map those strings to the verified category table in the adapter, preserving order and checking for unmatched entries. Paint each cell with its category color and center its label on the matching colorbar band. Numeric storage, grid density, and palette provenance do not establish category meanings.
- **Missing values.** Carry a documented missing-value mask or convert a documented sentinel to a missing entry in the adapter. Keep zero as an observed value when the source defines it that way. Identify the missing-value treatment in the drawing or caption and keep it distinguishable from valid cells.

Use the [shared color guide](../color-schemes.md) to select the scale. Preserve verified limits, ticks, and reference values for each panel.

Set `options.scheme_id` to the requested scheme for both panels. With `categories.palette_indices`, each categorical panel can select a named discrete table via `categories.palette`. Numerical panels use sequential or diverging RGB stops, depending on the presence of a reference value.

## Fit the figure to its placement

Read the selected placement for the starting **complete** width and final type size. Center a single map in a [one-column article](../placements/one-column-document-full-width.md#8-2d-color-maps) or [across both columns](../placements/two-column-document-spanning.md#8-2d-color-maps). Both placements can also carry a full-width pair. For [one column of a two-column article](../placements/two-column-document-single-column.md#10-2d-color-maps), use the single-panel or compact paired preset as requested.

Lay out each right-side colorbar at the same time as its panel, including tick labels, units, axis titles, and margins. Keep the panels in input order. Use the user's exact figure width when specified and the template width as an upper bound when available. Preserve the final font size as the canvas changes. Report any conflicting exact width or a required width exceeding the available space.

Show matrix cell values when they can be read at publication size. Use light or dark type according to the cell background. In the compact pair, prioritize row and column labels, the missing-value mark, and both colorbars. If the user requires every number and there is insufficient room, report the required width so the user can choose a wider placement or fewer annotations.

<a id="render-from-matlab"></a>

## Render with the selected backend

Write a reproducible task script that loads the original data and applies the verified mappings. The provided [MATLAB renderer](../../scripts/render_2d_color_maps.m) supports one or two panels in display order. The following example assumes the task adapter already loaded a rate grid and its verified cell edges.

```matlab
rate = struct('geometry', 'grid', 'scale', 'numeric', 'values', rate_hz);
rate.x_edges = drive_edges;
rate.y_edges = gain_edges;
rate.x_label = 'Input drive (a.u.)';
rate.y_label = 'Coupling gain (a.u.)';
rate.color_label = 'Hz';

options.placement = 'two-column-document-single-column';
options.output_prefix = fullfile(output_directory, 'firing_rate');
files = render_2d_color_maps(rate, options);
```

The [Python renderer](../../scripts/render_2d_color_maps.py) accepts one panel dictionary or a sequence of two and an options dictionary. Add the skill’s `scripts/` directory to the task adapter’s import path. Use the same verified input fields, panel order, and one-based scheme palette indices in both languages. This adapter plots the rate grid shown above.

```python
from render_2d_color_maps import render_2d_color_maps

rate = dict(geometry="grid", scale="numeric", values=rate_hz,
            x_edges=drive_edges, y_edges=gain_edges,
            x_label="Input drive (a.u.)", y_label="Coupling gain (a.u.)", color_label="Hz")
files = render_2d_color_maps(rate, {
    "placement": "two-column-document-single-column",
    "output_prefix": output_directory / "firing_rate",
})
```

For a matrix, set `geometry = 'matrix'` and supply `row_labels` and `column_labels`. Set `reference` for a numerical diverging scale. For a categorical map, set `scale = 'categorical'` and supply matching `categories.codes`, `categories.labels`, and `categories.colors` or explicit `categories.palette_indices`. Set `width_mm` for an exact figure width or `available_width_mm` for a template limit in `options`. For example, `render_2d_color_maps({rate, weights}, options)` places the verified grid and matrix left to right. Set the matrix's `annotate` field to `'on'` when all cell values are required. Use a display format that retains the precision the comparison needs.

For mathematical titles or labels, supply structured text in `panel.display.title`, `x_label`, `y_label`, or `color_label` using the atoms defined in the [typography reference](../typography.md). MATLAB uses its measured subscript correction and Python uses native Matplotlib math placement. Plain labels preserve literal characters such as underscores. Use the following optional panel fields when the source or the task specifies them.

| Fields | Meaning |
| --- | --- |
| `x_centers`, `y_centers` | Grid sample centers as an alternative to the corresponding edge arrays. |
| `x_ticks`, `y_ticks`, `color_ticks` | Physical grid positions and numerical colorbar values. Matrix axes use the supplied names. |
| `limits`, `reference`, `colors` | Numerical color limits, an optional meaningful midpoint, and optional RGB stops in the range 0–1. |
| `missing_mask`, `missing_color`, `missing_label` | Logical mask matching the data, optional RGB swatch, and display label (default `NA`). |
| `annotate`, `value_format` | Use `'auto'`, `'on'`, or `'off'` for cell values and a numerical format such as `'%.2f'`. |

Use `options.inkscape` or `options.pdftoppm` when the exporter or PDF rasterizer needs an explicit executable path. The [synthetic demo](../../scripts/demo_2d_color_maps.m) reads a [rate grid](../../assets/examples/color_maps/synthetic_firing_rate.csv) and [weight matrix](../../assets/examples/color_maps/synthetic_connection_weights.csv) and renders the five placements.

## Export and verify

- Deliver the task script for the selected backend, the saved SVG, the single-page vector PDF exported from that SVG, and the 600 dpi PNG preview rendered from the PDF. The renderer uses Inkscape for SVG-to-PDF export and Poppler's `pdftoppm` for PDF rasterization. The MATLAB result uses structure fields and the Python result uses dictionary keys named `svg`, `pdf`, and `preview`.
- Compare grid dimensions, orientation, edge coordinates, and outermost cells with the source. For a matrix, spot-check an off-diagonal pair in both directions and inspect any missing and zero-valued cells. Check numeric endpoint and reference colors or verify every category label against its band. Inspect dense grids at enough magnification to distinguish adjacent samples.
- Verify the physical SVG and PDF sizes, one PDF page, vector data and colorbars, live text, and embedded fonts. Inspect the PDF-derived proof for edge seams, clipping, overlaps, and contrast. Check readability at the native manuscript placement and report the final width and height in millimeters, the color mapping, and any annotation choices.
