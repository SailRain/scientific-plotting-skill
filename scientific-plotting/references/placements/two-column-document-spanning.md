# Spanning Placement in a Two-Column Document

This file applies to figures spanning both columns in a two-column document. Pure time-series plots, independent coordinate plots, bifurcation and Lyapunov exponent comparisons, Slice Plots, and 2D Color Maps have the scoped presets below. Section 7 covers sizing for Scientific Diagrams. Other plot types have no default physical dimensions. Do not use the canvas or any coordinate positions from the full-width placement for a one-column document as defaults for this placement.

Pure time-series plots, independent coordinate plots in standard single or paired layouts, and bifurcation and Lyapunov exponent comparisons use the `65 mm` default frame widths below. This placement has no automatic `60 mm` fallback when a canvas is too wide. An explicit user width of `60 mm` or another value still overrides the corresponding default.

## 1. Pure Time-Series Plots

Applies to the [pure time-series workflow](../plot-types/pure-time-series.md).

- Every internal plot box defaults to `65 mm` wide. If the entire figure contains exactly one panel and exactly one data waveform, its default height is `12 mm`; otherwise, multiple data waveforms or multiple panels make every box's default height `15 mm`. A user-specified width or height overrides only that corresponding field. These dimensions exclude tick labels, axis labels, legends, panel labels, and external annotations. Fix the inner axes rectangle (MATLAB `PositionConstraint = 'innerposition'` or Matplotlib `Figure.add_axes`) and measure between frame-line centers in the final PDF; each dimension must be within `0.1 mm` of its configured value.
- Default to one vertical plot column, preserving the specified panel order from top to bottom. Use two plot columns only when requested. For `N` panels in two columns, put the first `ceil(N / 2)` panels from top to bottom in the left column and the remaining panels from top to bottom in the right column. Align the frames in corresponding rows; an odd panel count must not create an empty axes object for the unoccupied cell. Do not automatically reorder panels.
- Apply the plot-type file's `each-panel`, `shared-bottom`, or `hidden` horizontal-axis text mode. A single panel defaults to `each-panel`; multiple panels with identical time ranges and ticks default to `shared-bottom`. In two plot columns, `shared-bottom` shows complete horizontal-axis text on the last occupied panel of each column. Do not share horizontal-axis text when the required time ranges or ticks differ. The vertical-axis mode defaults to `single-y`; use `split-y` only when explicitly requested with a confirmed curve-to-axis mapping.
- Measure all visible text in its final font, including left and right tick labels, axis labels, panel labels, and any requested legends or external annotations. Derive the four margins, vertical gaps, any horizontal gap, and complete canvas from these extents plus explicitly configured padding. Reserve complete horizontal-axis text wherever required by the selected mode, and use common row geometry to preserve frame alignment in two plot columns. Record the resulting dimensions in the task script and set an explicit PDF page size; this preset has no fixed canvas or hard-coded coordinates.
- Retain the configured internal frames and the common `Times New Roman`, `8 pt` main-text default when more surrounding space is needed. `split-y` adds the necessary space for right-axis text without changing the frame dimensions. Check the complete canvas against any known available width across both article columns; if the content and required padding exceed it, report the required and available widths and resolve the conflict with the user. Do not stretch or shrink frames, reduce the font, clip text, or silently scale the figure to fit. If no width is known, report the native canvas dimensions.
- All physical dimensions and font sizes refer to the exported file at its native size. Additional panels or plot columns change the surrounding layout, not the configured frame dimensions.

## 2. Independent Two-Dimensional Coordinate Plots

Applies to the [independent two-dimensional coordinate-plot workflow](../plot-types/independent-2d.md), without imposing a particular scientific plot family.

- Default to one plot. Use `65 mm × 45 mm` inner frames for a single plot or a requested side-by-side pair. Use the 1×3 preset below when the user requests three plots in one row. Other counts or arrangements require an explicit task configuration.
- Arrange plots from left to right in input order. Align the top and bottom edges of equal-sized frames. Keep each plot's complete axis labels, ticks, and independently configured ranges.
- Frame dimensions exclude surrounding text. Explicit user dimensions override only the corresponding fields. Fix the inner rectangle with MATLAB `PositionConstraint = 'innerposition'` or Matplotlib `Figure.add_axes`. Measure between frame-line centers in the final PDF, within `0.1 mm` of each configured dimension. Aspect-ratio constraints must not silently reduce the drawing area.
- Measure all visible text at its final size (default `8 pt Times New Roman`). Derive the four margins, gaps, and complete canvas from the measured extents and configured padding. Keep the configured frame dimensions and font size at native export size. Record the dimensions in the task script and set the PDF page size explicitly. Do not infer a fixed canvas from a screenshot or another workflow.
- Check the native PDF page against any known available width across both columns. If the content and padding do not fit, report the required and available widths and resolve the conflict with the user. Do not shrink frames, reduce the font, clip text, or silently scale the exported figure.

### Three Independent Plots in One Row (1×3)

- Use three equal `30 mm × 21 mm` inner frames for left-only, dual, or mixed y-axes. Keep both gaps equal. A user-specified frame width or height changes only that dimension for all three plots.
- Let `Li` and `Ri` be the distances that visible content extends beyond the left and right edges of frame `i`. Set both frame gaps to `max(R1 + L2, R2 + L3) + 2.4 mm`. The extra `2.4 mm` separates neighboring text. Honor an explicit gap or clearance and check for overlap.
- Add `0.7 mm` of safety padding to the left, right, and bottom of the measured content and `1.0 mm` above it. Center the complete figure at native size without spreading the frames to fill the page. Use any explicit canvas dimensions and report a conflict if the required content and padding cannot fit.
- There is no default width limit or automatic size fallback. If the available width is unknown, export and report the native canvas dimensions without asking for a reference width. If a known width is insufficient, keep the configured spacing and all labels while awaiting the user's decision.

## 3. One-Dimensional Bifurcation and Lyapunov Exponent Comparisons

Applies to the [one-dimensional bifurcation and Lyapunov exponent comparison workflow](../plot-types/bifurcation-lyapunov.md). Each comparison group contains a bifurcation plot above a Lyapunov exponent plot.

- The upper internal plot box defaults to `65 mm × 30 mm`; the lower internal plot box defaults to `65 mm × 15 mm`. These dimensions exclude tick text, axis labels, legends, panel labels, and other surrounding text. Dimensions explicitly specified by the user override the corresponding fields. Align the upper and lower frames on their left and right borders; resolve any conflict between explicit dimensions and the requested alignment. Fix the inner axes rectangle (MATLAB `PositionConstraint = 'innerposition'` or Matplotlib `Figure.add_axes`) and measure each actual box between the frame-line centers in the final PDF, within `0.1 mm` of each configured dimension. Aspect-ratio constraints must not silently reduce the actual drawing boxes.
- Default to one comparison group. When two groups are requested, arrange them from left to right in the specified input order, with the two upper boxes aligned and the two lower boxes aligned. Each group retains its own configured coordinate ranges; adjacency does not impose shared ranges between groups. More groups or another arrangement require an explicit task configuration.
- Apply the plot-type file's conditions for sharing the horizontal axis within each group. When those conditions hold, reserve horizontal-axis text only below the lower box. Otherwise reserve complete horizontal-axis text below both boxes. Keep the two vertical axes independently labeled and configured.
- Measure all visible text in its final font, including negative tick values, subscripts, and any requested outside legends or annotations. Derive the vertical gap within each group, any horizontal gap between groups, the four margins, and the complete canvas from those extents plus explicitly configured safety padding. For two groups, choose common vertical geometry that accommodates both groups' text while maintaining the frame alignments. Record the resulting dimensions in the task script and set the final PDF page size explicitly. Retain the common `Times New Roman`, `8 pt` main-text default; no fixed canvas or gap is inferred from a screenshot or borrowed from another placement.
- Preserve the internal boxes and font size when more surrounding space is needed. Check the complete canvas against any known available width across both article columns. If the content and required padding exceed that limit, report the required and available widths and resolve the conflict with the user; do not shrink the boxes, reduce the font, clip text, or silently scale the exported figure to fit. If the available width is unknown, report the final native canvas dimensions rather than promising that all possible labels fit a particular column.
- All physical dimensions and font sizes refer to the exported file at its native size. Enlarging surrounding whitespace or placing two groups side by side does not enlarge the individual plot boxes.

## 4. Other Plot Types

For plot types without placement guidance in this file, the following information sufficient to determine the layout must be obtained from the user's current instructions or a confirmed configuration before plotting:

- Canvas width and height;
- Internal width and height of each type of plot box;
- Arrangement of multiple plots and the necessary margins and gaps, or the complete position of each plot box.

## 5. Slice Plots

Applies to [Slice Plots](../plot-types/slice-plots.md). Pass `two-column-document-spanning` to the [placement-aware renderer](../../scripts/render_slice_plots.m).

- Each slice defaults to `23 mm` wide with `27 mm` vertical edges and an `8 mm` downward drop to the right. The full slice silhouette occupies `35 mm` vertically before labels. An explicit dimension overrides its corresponding field. Use `8 pt Times New Roman` by default.
- Use the actual available width across both columns in millimeters. Confirm it before plotting if it is unknown.
- Fill each row from left to right in input order. Among the layouts that fit, choose the fewest rows, then the fewest columns. For example, use four columns for eight slices when four and six columns both fit but neither can put all eight slices on one row. Check an explicitly specified column count against the available width.
- Start with `2 mm` between slices and `4 mm` between row silhouettes. Measure visible tick text, labels, titles, and the shared colorbar labels to determine the final spacing, margins, and complete canvas. Use the horizontal text mode from the plot-type reference.
- Check the complete canvas against the available width at native size. If the layouts cannot fit, report the required and available widths. Preserve the configured slice dimensions, font size, and labels.

## 6. Dimension Overrides and Missing Information

Ask only about fields that remain undetermined and affect the layout. When the user provides complete coordinate positions, use those positions; once the dimensions are obtained, apply both the main workflow and the selected plot-type file's rules. Unless otherwise specified, pure time-series plots, independent coordinate plots, and bifurcation and Lyapunov exponent comparisons use their respective internal plot-box presets in this file, with the remaining dimensions calculated from the actual text. Use Section 5 for Slice Plots. Use Section 7 for Scientific Diagrams and Section 8 for 2D Color Maps. When dimensions for plot types without a preset are incomplete, do not borrow another placement's presets to proceed with plotting.

## 7. Scientific Diagrams

Use the text width across both columns, including the gutter, as the available space when known. Apply the [diagram canvas sizing rules](../plot-types/scientific-diagrams.md#size-the-canvas) to set the figure dimensions.

## 8. 2D Color Maps

Center a single [2D Color Map](../plot-types/2d-color-maps.md) across the column gutter at a starting **100 mm** complete width. A pair placed side by side across the columns starts at **170 mm** total. Use **8 pt** Times New Roman and a right-side colorbar per panel. Honor an explicit figure width, check the complete canvas against the available width across both columns, and report the native width and height.
