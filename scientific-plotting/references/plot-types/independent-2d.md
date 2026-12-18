# Independent 2D Coordinate Plot Workflow

Read this file when the user requests an independent two-dimensional coordinate plot or one of its documented rendering scenarios, including high-density bifurcation scatter plots. This workflow provides a general framework with scenario-specific guidance; a plot may contain one or more series drawn with lines, markers, or both. Also apply the [main workflow](../../SKILL.md) and the selected placement file; physical plot-box dimensions and single or side-by-side arrangements belong to that placement.

Use a task-specific MATLAB or Matplotlib script with the backend selected in the [main workflow](../../SKILL.md). For dense independent samples in Matplotlib, `ax.plot(x, y, linestyle="none", marker="o", markersize=0.20, markeredgewidth=0, color=series_color)` specifies a marker diameter in points. Keep every verified sample.

## 1. Existing Data and Display Configuration

- Inspect the specified source files, metadata, and existing programs. Configure each series' paired x/y fields, units, sample order, line or marker representation, and identity from those sources or the user's instructions. Do not assume a fixed file format, variable name, scientific meaning, or equation from an example image.
- Check paired lengths and the validity of plotted coordinates. Keep source-defined gaps as gaps; do not connect across missing segments, interpolate, smooth, downsample, or sort by x. Nonmonotonic x values can be valid in a parametric curve. Preserve the original pairing and connection order.
- Keep each plot's x-axis complete and independent. By default, each plot also has its own y-axis ranges, ticks, and labels. Only the [compact side-by-side layout within one column](../placements/two-column-document-single-column.md) permits explicitly confirmed shared y under its compatibility checks. Do not hide repeated labels or link ranges across the three plots in a 1×3 row.
- Honor explicit axis ranges, scales, and any data-selection conditions. If a specified range clips data without a requested local view, report it. With no specified ranges, cover the actual displayed data with modest padding, approximately 3% of each nonzero span on linear axes; use a readable range appropriate to the magnitude and units for a constant coordinate. For logarithmic axes, calculate padding in log space with limits valid for the supplied data and requested scale; report incompatible data/scale combinations rather than discarding data or applying arithmetic padding that invalidates a limit. Do not enlarge ranges just to obtain round ticks.
- Keep scientific interpretations, classification design, model solving, and simulation outside this workflow. Retain the script that reads and plots the verified coordinates.

## 2. Axes, Typography, and Optional Annotations

- Use a white background, black axes and text, a four-sided box, inward ticks, and no grid by default. Start with a `0.35 pt` box line width and a tick length of 0.008 of the longer frame dimension. Use the user's explicitly specified styles when provided.
- Apply Times New Roman and the selected main-text size to ticks, axis labels, parameter text, panel labels, and any requested titles or legends. The common default is `8 pt`; the compact side-by-side layout within one column defaults to `7 pt`. Set `FontUnits = 'points'` and label/title font-size multipliers to `1` so MATLAB does not enlarge some text automatically. Subscripts may be smaller as needed; variables are italic and units and descriptive subscripts are upright.
- In MATLAB set `PositionConstraint = 'innerposition'` and configure the internal plot box in physical units. Keep automatic data and plot-box aspect ratios unless the user requires otherwise; `axis equal`, `axis square`, or a manual aspect ratio must not silently change the physical box required by the placement. Report incompatible range, aspect-ratio, and dimension constraints.
- Configure line widths, markers, and series identities explicitly. Use the [series palette](../color-schemes.md) for the figure-wide count of distinct plotted series.
- Add titles, legends, formulas, arrows, and other annotations only when requested or supplied in the confirmed task configuration. Reference images establish geometry only unless the user also requests their styling or content. Do not copy example equations, stability markers, colors, or legend text into unrelated plots.
- A standalone plot does not require a panel label. When labels are requested, preserve their confirmed text and plot mapping, place them in actual empty space, and avoid obscuring data or expanding axis ranges to accommodate them.

### Vertical Axes in a 1×3 Row

- Use a left y-axis by default. For each plot, add a right y-axis only when requested or specified by the verified data configuration. Confirm any unresolved series-to-axis mapping. All three plots may use the same axis configuration or a mix of single and dual y-axes. Add panel labels only on request.
- Use MATLAB `yyaxis(ax,'left')` and `yyaxis(ax,'right')` or Matplotlib `right = ax.twinx()`. Within that plot, both sides use the same x-axis and inner rectangle. Keep each series' original x/y pairs and order. Set each side's range, ticks, units, and label independently. Draw one four-sided box and retain the configured frame size when adding right-side text.

### High-Density Bifurcation Scatter Plots

Use this scenario for existing paired parameter values and retained state samples displayed as a dense point cloud. These are coordinate samples, not the discrete category cells or sheared planes handled by the [Slice Plots workflow](slice-plots.md). The following is a starting combination for this scenario only; it does not set marker defaults for other independent curves or scatter plots. Explicit user styles take precedence.

```matlab
plot(ax, xValues, yValues, ...
    'LineStyle', 'none', ...
    'Marker', 'o', ...
    'MarkerSize', 0.20, ...
    'MarkerFaceColor', seriesColor, ...
    'MarkerEdgeColor', 'none');
```

- `xValues` and `yValues` are the complete, verified paired coordinate vectors from the existing data. Resolve `seriesColor` through the existing shared color rules; do not introduce a fixed color for bifurcation scatter plots.
- Start with `MarkerSize = 0.20` pt, filled circles, no marker edges, and no connecting lines. Adjust the marker size using the actual internal plot box, local overlap density, and visibility in the final native-size PDF and its high-resolution rendering. Do not determine marker size mechanically from total point count or introduce point-count thresholds. Record the final size and the visual reason for any adjustment.
- Preserve every supplied sample, including repeated coordinates, and its parameter-to-state pairing. Do not downsample, deduplicate, or use a restricted `MarkerIndices` selection to hide samples. Do not connect the points or generate new simulation data to replace the supplied samples.
- The user reported an approved logistic map bifurcation example using this combination in a `60 mm × 45 mm` internal plot box with `6000` parameter values and `400` retained samples per parameter. This is user-provided experience, not a repository-reproduced test or a test run during this documentation update. Its point count, matrix shape, and frame dimensions are not prerequisites for this scenario; continue to obtain geometry from the selected placement and any user overrides.
- The example uses `plot`, whose [MarkerSize is measured in points](https://www.mathworks.com/help/matlab/ref/plot.html). Do not pass `0.20` directly as the size argument or `SizeData` of [scatter, which specifies marker area in points squared](https://www.mathworks.com/help/matlab/ref/scatter.html); it is a different size parameter.

## 3. Text-Aware Layout

### Choose the Frame Height

Use the exact inner frame height when the user specifies one. Otherwise, start at the height for the selected placement and arrangement. Judge the plot at its intended print size, taking requests for a flatter, taller, or more compact plot into account.

- Keep the starting height when the plot shows detail along both axes and the features are easy to distinguish, as in a curve with several labeled branches.
- Reduce the height when the vertical structure is simple and a shorter frame removes excess space without obscuring detail.
- Increase the height when closely spaced curves, point clusters, or annotations need more vertical separation.

For side-by-side plots, assess every panel and choose one height that keeps all panels legible. Align their top and bottom edges. No fixed height limits, increments, or aspect ratio apply by default.

### Measure the Layout

- Record the final inner frame height in millimeters, the reason for any adjustment, and the chosen padding in the task script. Keep the selected height during width trials. Never shorten a frame to meet a page width limit.
- Draw the figure at the chosen height and final font size. Measure all visible text to calculate the margins, gaps, and canvas dimensions for the selected placement. In MATLAB, use `drawnow` before measuring. Supplement `TightInset` with measurements of legends, annotations, and other objects that extend beyond it. Repeat the layout calculation after changing the height, moving objects, or editing text.
- For a 1×3 row, measure each plot's visible content beyond all four frame edges in millimeters. Include horizontal and vertical tick text, axis labels, minus signs, decimals, subscripts, superscripts, scientific notation, and any panel labels, titles, legends, or external annotations. For dual y-axes, measure both sides after drawing. In MATLAB activate each side in turn and take the larger inset on each edge. In Matplotlib combine the extents of both axes. Use the placement's common gap and outer padding, then remeasure at the final positions.
- Derive explicit canvas dimensions rather than accepting automatic export cropping. Do not turn a reference image's approximate overall width into a fixed canvas. Keep the configured internal plot boxes and main font size when more text space is needed, subject to the placement's resizing permissions and any explicitly fixed canvas.
- Check the complete native canvas against the selected placement's width policy, including its default threshold where applicable. Apply only the [nonspanning two-column placement's](../placements/two-column-document-single-column.md) explicitly permitted default-width fallback; rebuild the layout and remeasure all visible text after selecting the narrower frame. A compact frame does not guarantee a fit. If the permitted fallback still exceeds the threshold, or resizing is not permitted, report the required and available widths without further shrinking frames or text, clipping labels, scaling the figure, or changing placement. For placements without a default threshold, report the native width when no limit is provided.

## 4. Export and Native-Size Placement

- For Matplotlib, create axes with `fig.add_axes` at the physical positions from the placement, expressed as fractions of the configured figure width and height. Apply the selected typography with `plotting_style`, then use [`export_vector_pdf`](../../scripts/scientific_plotting.py) to save the complete page and render its PNG proof. Check artist extents after drawing, including labels outside the axes.
- Deliver the reproducible script for the selected backend, a single-page vector PDF, and a PNG rendered from that same accepted PDF at `600 dpi` or higher. An editable MATLAB FIG is optional in a MATLAB task when requested; it is not a default deliverable for this workflow.
- Preserve the full configured canvas, margins, and white background. In MATLAB R2025a or later, `exportgraphics` may be used with `ContentType = 'vector'`, `Units = 'centimeters'`, `Width = canvas_mm(1) / 10`, `Height = canvas_mm(2) / 10`, and `Padding = 'figure'`. Convert the configured millimeters to a supported export unit; do not pass `Units = 'millimeters'` to `exportgraphics`. For R2020a–R2024b, use full-canvas `print` with `-dpdf` and `-painters`, `PaperUnits = 'centimeters'`, `PaperSize = canvas_mm / 10`, `PaperPosition = [0, 0, canvas_mm / 10]`, and `PaperPositionMode = 'manual'`. The `print` backend may also be used on newer releases. MATLAB R2020a or later is a compatibility target, not a claim that every release was tested.
- Use the final PDF as the acceptance source. Check its page dimensions with `pdfinfo`, measure internal frame centerlines separately from stroke thickness, and render the PNG with `pdftoppm` at a minimum of `600 dpi`. Verify that curves and markers remain vector objects rather than assuming that the PDF extension proves it. Correct layout or export rounding if it exceeds the main workflow's `0.1 mm` dimension tolerance.
- The required frame dimensions and font size apply at the PDF's native physical size. In LaTeX, include the PDF without a resizing option when it already fits:

  ```latex
  \begin{figure}[!t]
  \centering
  \includegraphics{figures/independent_plot.pdf}
  \caption{A task-specific description.}
  \end{figure}
  ```

  Use `figure*` for a two-column spanning figure. Packages such as `graphicx` must be loaded in the manuscript. Do not stretch a smaller figure to `\columnwidth` or `\textwidth`, or shrink an oversized one to fit, while claiming that the original frame dimensions and selected text size are preserved. If resizing is explicitly requested, report its scale factor and resulting physical dimensions and font sizes.

## 5. Acceptance Checks

- Check source-to-series mappings, paired sample counts and ordering, gaps, ranges, units, colors, and any requested annotations against the confirmed configuration.
- For the high-density bifurcation scatter scenario, check the no-line, filled-circle, no-edge combination and the actual marker size, or record explicit user overrides. Verify that every supplied sample and its parameter pairing are retained, including repeated coordinates. Inspect both the complete figure and locally dense regions in the final PDF and its high-resolution rendering; record the final point size and any adjustment based on frame size, overlap, and visibility rather than total point count alone. Continue to verify vector content and use the same accepted PDF for the high-resolution preview.
- Confirm the requested arrangement and measure each inner frame between the frame-line centers in the final PDF. Verify the configured width and final height against the task script within `0.1 mm`. At native size, check that curves, point clusters, and annotations remain distinguishable and that the height matches the user's request.
- For a pair, confirm equal frame sizes, aligned top and bottom edges, left-to-right order, and complete x-axis text. Check independent y-axis text and ranges unless the compact layout's shared-y conditions are satisfied. In that case, verify matching rulers, left-only y-axis text, and retained right frame and ticks.
- For a 1×3 row, verify input order, equal frame sizes, aligned top and bottom edges, equal frame gaps, text clearance, and outer padding in the exported figure. Check each plot's x-axis and every requested y-axis against the source mapping, including the right-side scale and labels where present. Record the measured gaps and native canvas dimensions.
- Check the actual PDF fonts, main text size, subscript appearance, page size, and vector content. Inspect the PDF-derived high-resolution preview for clipping, text collisions, annotation overlap, and unnecessary whitespace. Verify the final PDF page width against the placement's applicable threshold, separately from the internal-frame tolerance; do not scale an oversized PDF to claim acceptance.
- Report the selected software and version, export backend, native canvas dimensions, frame measurements, any user overrides, and checks actually performed. When a width threshold applies, record its value and whether it was explicitly supplied or selected by default, the measured candidate widths, the final frame width, and any fallback or unresolved conflict. Keep synthetic verification inputs and outputs outside the installed skill and label them as synthetic layout examples, not scientific evidence.
