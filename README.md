<h1 align="center">Scientific Plotting</h1>

<p align="center">
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-MIT-97CA00?style=flat" alt="License: MIT" /></a>
  <a href="#plot-types"><img src="https://img.shields.io/badge/scientific-plotting-FE7D37?style=flat" alt="Scientific plotting" /></a>
  <a href="scientific-plotting/SKILL.md"><img src="https://img.shields.io/badge/AI%20agent-skill-007EC6?style=flat" alt="AI agent: skill" /></a>
  <a href="https://sailrain.github.io/"><img src="https://img.shields.io/badge/A%20SailRain-work-00897B?style=flat" alt="A SailRain work" /></a>
</p>

<p align="center">
  Quantitative plots and editable scientific diagrams for research papers.
</p>

## Overview

Use existing numerical data to plot time series, phase trajectories, or parameter maps. From a sketch or written description, draw a process flowchart, an explanatory illustration, or a circuit schematic with editable components and wires.

Choose a **plot type** for what you want to show. Then choose a **placement** to fit the figure within one column or across both columns of your paper.

## Plot Types

The first four examples use numerical data from the [symmetric map of Field and Golubitsky](https://www.asc.ohio-state.edu/golubitsky.4/reprintweb-0.5/output/papers/symmetric_chaos.pdf), the [Lorenz system](https://cmp.phys.ufl.edu/PHZ4710/files/unit5/Lorenz-system.html), and the [logistic map](https://web.physics.rutgers.edu/grad/509/Logistic%20map.html). The color maps and slices use synthetic grids and a sample matrix. Select a plot name for its workflow.

<table>
  <thead>
    <tr><th width="19%">Plot type</th><th width="45%">Description</th><th width="36%">Example&nbsp;(view&nbsp;full&nbsp;size)</th></tr>
  </thead>
  <tbody>
    <tr>
      <td><a href="scientific-plotting/references/plot-types/independent-2d.md">Independent 2D Plots</a></td>
      <td>Plot successive points of a discrete map in the plane. The Field–Golubitsky attractor shows six lobes around the origin.</td>
      <td align="center"><a href="docs/gallery/independent_2d.png"><img src="docs/gallery/independent_2d.png" width="290" alt="Blue orbit points trace a sixfold attractor with six curved lobes around the center." /></a></td>
    </tr>
    <tr>
      <td><a href="scientific-plotting/references/plot-types/pure-time-series.md">Pure Time Series</a></td>
      <td>Track the Lorenz coordinate <i>x</i> over time. Its sign changes as the orbit switches between the two lobes of the attractor.</td>
      <td align="center"><a href="docs/gallery/pure_time_series.png"><img src="docs/gallery/pure_time_series.png" width="290" alt="Lorenz x oscillates on either side of zero over an interval of dimensionless time." /></a></td>
    </tr>
    <tr>
      <td><a href="scientific-plotting/references/plot-types/phase-waveform.md">Phase Trajectory + Waveform</a></td>
      <td>Read the same Lorenz orbit in two views. The <i>x</i>–<i>z</i> projection shows both lobes, and the waveform shows when the orbit moves between them.</td>
      <td align="center"><a href="docs/gallery/phase_waveform.png"><img src="docs/gallery/phase_waveform.png" width="290" alt="Two lobes of a Lorenz trajectory in the x–z plane beside the same x time series shown above." /></a></td>
    </tr>
    <tr>
      <td><a href="scientific-plotting/references/plot-types/bifurcation-lyapunov.md">Bifurcation + Lyapunov Exponents</a></td>
      <td>Compare period doubling and periodic windows in the logistic map with the sign of its Lyapunov exponent at the same parameter value.</td>
      <td align="center"><a href="docs/gallery/bifurcation_lyapunov.png"><img src="docs/gallery/bifurcation_lyapunov.png" width="290" alt="Logistic-map iterates branch as r increases from 2.8 to 4. The Lyapunov exponent is plotted below against a dashed zero line." /></a></td>
    </tr>
    <tr>
      <td><a href="scientific-plotting/references/plot-types/2d-color-maps.md">2D Color Maps</a></td>
      <td>Use color to show values or categories on a flat grid or matrix. The examples map firing rates and signed connection weights.</td>
      <td align="center"><a href="docs/gallery/color_maps.png"><img src="docs/gallery/color_maps.png" width="290" alt="A firing-rate heatmap beside a connection-weight matrix with one missing entry." /></a></td>
    </tr>
    <tr>
      <td><a href="scientific-plotting/references/plot-types/slice-plots.md">Slice Plots</a></td>
      <td>Compare categorical regions across parameter slices. The three tilted planes use the same color for each category.</td>
      <td align="center"><a href="docs/gallery/slice_plots.png"><img src="docs/gallery/slice_plots.png" width="290" alt="Three inclined parameter planes with one shared categorical colorbar." /></a></td>
    </tr>
    <tr>
      <td><a href="scientific-plotting/references/plot-types/scientific-diagrams.md">Scientific Diagrams</a></td>
      <td>Show how parts fit together or how a process unfolds. Explore the editable <a href="scientific-plotting/assets/examples/neuron_synapse.svg">neuron schematic</a> and <a href="scientific-plotting/assets/examples/research_flowchart.svg">decision flowchart</a>, or draw a <a href="scientific-plotting/references/plot-types/circuit-schematics.md">layered circuit schematic</a>.</td>
      <td align="center">
        <p><a href="docs/gallery/scientific_diagrams.png"><img src="docs/gallery/scientific_diagrams.png" width="290" alt="A neuron with a callout from the axon terminal to an enlarged synapse." /></a></p>
        <p><a href="docs/gallery/feedback_diode_circuit.png"><img src="docs/gallery/feedback_diode_circuit.png" width="290" alt="Two left-facing diodes and an op-amp connected by blue wires, with a feedback resistor across the top." /></a></p>
      </td>
    </tr>
  </tbody>
</table>

💡 **Need to add complex equations to your figures?** Convert them to vector graphics with the [**Formula Studio** online converter](https://sailrain.github.io/formula-studio/) ([source code](https://github.com/SailRain/formula-studio)).

## Quick Start

[Install the skill in Codex](#use-as-a-codex-skill), then attach the [sample connection weights](scientific-plotting/assets/examples/color_maps/synthetic_connection_weights.csv) and try this prompt.

```text
Use $scientific-plotting to draw the attached weights as a 2D color map
for one 82.5 mm column. Rows are source neurons and columns are targets.
Center the color scale at zero, mark NA as missing, and save the figure
and plotting script to results/weights/.
```

For a Python task, add “Use Python with Matplotlib” to the prompt. Quantitative plots default to MATLAB and use Python automatically if MATLAB is missing or its license is unavailable. An explicit language choice takes precedence. See the [backend guide](scientific-plotting/references/quantitative-backends.md) and [example prompts](#use-as-a-codex-skill).

## Two-Dimensional Design

| Dimension | Responsibility | Current options |
| --- | --- | --- |
| Plot type | Input interpretation, plotting behavior, data checks, and export requirements | Independent 2D coordinate plots; pure time series; paired phase trajectory and waveform; one-dimensional bifurcation and Lyapunov exponent comparison; 2D Color Maps; Slice Plots; Scientific Diagrams |
| Placement | Target document context, physical dimensions, panel arrangement, margins, and spacing | Full width in a one-column document; one column in a two-column document; spanning both columns in a two-column document |

The agent applies the common rules in [SKILL.md](scientific-plotting/SKILL.md) alongside the available references for the selected plot type and placement. For example, the same time-series workflow can produce a full-width figure for a one-column article or a vertically stacked figure occupying one column of a two-column article.

The default placement is full width in a one-column document. For a circuit with unspecified placement, check its complete width before applying that default. Explicit user dimensions override the corresponding preset fields. For cases without a matching preset, existing plot types and dimensions serve as flexible guides to visual consistency.

<details>
<summary>Placement presets and native figure dimensions</summary>

| Placement | Available presets |
| --- | --- |
| [One-column document, full width](scientific-plotting/references/placements/one-column-document-full-width.md) | Pure time series: 65 × 12 mm for one panel with one waveform; otherwise every frame is 65 × 15 mm. One vertical plot column by default, or two on request. Independent 2D frames start at 65 × 45 mm for one plot (default) or a requested pair, and at 30 × 21 mm for a requested 1×3 row. Bifurcation/Lyapunov comparisons with a 65 × 30 mm upper box and 65 × 15 mm lower box per group: one group by default, or two groups side by side when requested. These workflows use a text-derived canvas. Four phase/waveform pairs with shared vertical axes within each pair on a 148 × 55 mm canvas. Slice Plots fit the fewest rows within the available full text width. |
| [Two-column document, one column](scientific-plotting/references/placements/two-column-document-single-column.md) | Standard layout: 65 × 12 mm for one time-series panel with one waveform, or 65 × 15 mm per frame otherwise; one independent 2D plot starting at 65 × 45 mm; or one comparison group with 65 × 30 mm and 65 × 15 mm frames. Standard widths may fall back to 60 mm. On request, a compact 1×2 layout places two plots, two time-series panels, or two comparison groups side by side at 7 pt. Slice Plots allow up to three slices per row within 89 mm or the specified column width. |
| [Two-column document, spanning both columns](scientific-plotting/references/placements/two-column-document-spanning.md) | Pure time series: 65 × 12 mm for one panel with one waveform; otherwise every frame is 65 × 15 mm. One vertical plot column by default, or two on request. Independent 2D frames start at 65 × 45 mm for one plot (default) or a requested pair, and at 30 × 21 mm for a requested 1×3 row. Bifurcation/Lyapunov comparisons with a 65 × 30 mm upper box and 65 × 15 mm lower box per group: one group by default, or two groups side by side when requested. These workflows use a text-derived canvas. Slice Plots fit the fewest rows within the available width across both columns. |

For [Independent 2D plots](scientific-plotting/references/plot-types/independent-2d.md#choose-the-frame-height), the listed frame heights are starting points. You can specify an exact height, ask for a flatter or taller plot, or let the skill choose a height based on the data and annotations. The placement’s width rules still apply.

For [2D Color Maps](scientific-plotting/references/plot-types/2d-color-maps.md), the starting widths include axes, labels, and each panel’s right-side colorbar. Set an explicit figure width or supply the available width from the template.

| Figure placement | Starting canvas width | Figure type size |
| --- | ---: | ---: |
| One-column article, single centered map | 100 mm | 8 pt |
| Two-column article, single map centered across both columns | 100 mm | 8 pt |
| Full text width, two maps side by side in either article format | 170 mm | 8 pt |
| Two-column article, one map in one column | 82.5 mm | 8 pt |
| Two-column article, two maps side by side in one column | 82.5 mm | 7 pt |

For [Scientific Diagrams](scientific-plotting/references/plot-types/scientific-diagrams.md#size-the-canvas), an explicitly requested figure width sets the SVG and PDF page width. Otherwise, the drawing, labels at publication size, and margins determine the canvas within the available space. A compact single-column illustration can be drawn at its natural size even when the exact column width is unknown. For a [circuit schematic](scientific-plotting/references/plot-types/circuit-schematics.md#choose-the-page-width) with unspecified placement, compare its natural width with the actual column width, or with 82.5 mm if the template is unknown. A circuit that fits goes straight to delivery. A wider circuit needs confirmation first.

</details>

These presets are this skill's bundled defaults. Confirm any additional journal requirements and resolve missing dimensions required by the selected workflow.

### Frame Width and Column Fit

<details>
<summary>Frame dimensions and width checks by plot type</summary>

In standard layouts, independent 2D plots, pure time series, and bifurcation/Lyapunov comparisons start with 65 mm internal frame widths. Only the nonspanning two-column placement may automatically select the 60 mm alternative. Its complete-canvas threshold is 89 mm unless the user explicitly specifies a different threshold; do not replace it with a width inferred from a screenshot or template.

1. Measure the full 65 mm layout, including tick text, axis labels, legends, annotations, safety padding, and export rounding. If the complete figure fits, retain 65 mm frames.
2. Otherwise, change every default-width frame in the figure to 60 mm together, rebuild the layout, and measure again. Comparison groups change their upper and lower widths together. Preserve heights, typography, data, ranges, and confirmed ticks; recalculate geometry-dependent text layout and zero-reference segments.
3. If 60 mm still cannot fit, report the conflict without further shrinking, clipping, scaling, or changing placement.

Explicit user widths remain fixed and do not automatically fall back; a height-only override retains this width-selection policy. Verify the actual final PDF page width against the threshold, separately from the 0.1 mm internal-frame tolerance. The 89 mm value is a default reference for complete figures, not a universal journal standard. One-column and spanning placements retain 65 mm defaults without automatic fallback, while allowing an explicit 60 mm user override.

For standard pure time series, dimensions refer only to the internal coordinate frame measured at the box-line centerlines, excluding tick numbers, axis labels, legends, and external annotations. Select the default height from the entire figure: exactly one panel and one waveform uses 12 mm; multiple data waveforms or multiple panels make every frame 15 mm high. Reference lines, legend samples, and annotations do not count as waveforms. All three placements default to a vertical stack; one-column and spanning placements permit two plot columns on request. Fill the left column top to bottom with `ceil(N/2)` panels before filling the right, unless the user specifies another order. Align corresponding rows and omit empty frames. When horizontal axes can be shared, show complete horizontal text on the last actual panel in each column. Calculate margins, gaps, and the complete canvas from actual text and configured safety padding; apply only the selected placement's permitted width fallback. Do not stretch frames to fill the article, reduce text, or automatically switch placement. The phase/waveform workflow retains its separate fixed-canvas presets.

For a single independent 2D plot or a full-width pair, the default inner width is **65 mm** and the starting height is **45 mm**. An explicit numeric height stays fixed. Otherwise, keep the starting height when details along both axes are clear, increase it to separate closely spaced curves, or reduce it to remove excess vertical space. All frames in a row share one height and align at the top and bottom. Keep the chosen height through any width trials and export.

The inner dimensions exclude tick text, axis labels, legends, and surrounding annotations. Measure these at the chosen frame height to set the margins, gaps, and canvas size. A single plot can remain compact even when the full text width is available. Follow the selected placement's width check and report unresolved conflicts without further resizing.

Request **three independent 2D plots in one row (1×3)** in a one-column article or across both columns of a two-column article. Each inner frame defaults to **30 mm** wide. The common height starts at **21 mm**. Use **8 pt Times New Roman**. Keep the plots in input order with complete, independent axes. Any plot can use a left y-axis alone or a second y-axis on the right.

Use the larger of the two space requirements between neighboring frames, then add **2.4 mm** of text clearance to set both gaps. Allow **0.7 mm** beyond the visible content on the left, right, and bottom and **1.0 mm** on top. Center the native figure without widening the gaps. This preset has no default width limit or automatic fallback. Report the actual size when the available width is unknown. If a known width is insufficient, report both widths and ask the user how to adjust the layout.

For bifurcation/Lyapunov comparisons, each group aligns the left and right edges of its upper and lower internal boxes. These boxes exclude external text and retain their configured heights and text size while the placement selects their width and the measured text determines vertical gaps, intergroup gaps, margins, and the canvas. Two requested groups align their corresponding boxes and retain independent ranges by default. Apply the selected placement's width policy and report unresolved conflicts without further resizing. For placements without a default threshold, report native canvas dimensions when no width limit is supplied rather than promising a fit.

For Slice Plots, each slice defaults to 23 mm wide with 27 mm vertical edges and an 8 mm downward drop to the right. Its silhouette is 35 mm high before labels. All three placements default to 8 pt Times New Roman and fill each row from left to right in input order. Wider placements break ties between layouts with the same row count by choosing the fewest columns. Measured text and the shared colorbar determine spacing and the complete canvas. If the layout cannot fit, report its required and available widths while retaining the configured slice dimensions, labels, and font size.

</details>

### Compact Side-by-Side Layout Within One Column

<details>
<summary>Compact panel dimensions and shared-axis rules</summary>

Request this layout explicitly for two independent 2D plots, two pure time-series panels, or two bifurcation/Lyapunov comparison groups within one column of a two-column article. Place them left to right in input order at native **7 pt Times New Roman**. Independent 2D plots start at a common height of **22 mm**, adjustable to the content. Time-series panels default to 22 mm. Both layouts offer an **11 mm** height only on request. Comparison groups use 22 mm upper frames and 11 mm lower frames.

- With independent y-axes, try **33 → 29 mm** inner widths. With confirmed compatible shared y, try **35 → 33 → 29 mm**. Rebuild and measure each candidate, including labels and padding, against the default **89 mm** complete PDF page width or the explicitly specified limit. Keep explicit dimensions fixed and report a conflict if no candidate fits legibly.
- Shared y suppresses only duplicate right-panel y text when the variable, units, scale, display multiplier, limits, and ticks agree. Keep the right frame and ticks. Time-series `split-y` retains both labeled rulers. In comparisons, share only corresponding rows across groups; one shared row is enough to try 35 mm. Each group retains its own horizontal axis and its existing within-group x-sharing rule.

</details>

## Current Plotting Workflows

| Workflow | Source and default outputs |
| --- | --- |
| Independent 2D, time series, phase trajectory with waveform, and bifurcation with Lyapunov exponents | Task-specific MATLAB or Python script, single-page vector PDF, and a preview rendered from the PDF at 600 dpi or higher. |
| 2D Color Maps | MATLAB or Python adapter, live-text SVG, single-page vector PDF exported from that SVG, and a 600 dpi preview rendered from the PDF. |
| Slice Plots | MATLAB or Python script and native 600 dpi PNG. MATLAB also delivers an editable FIG. A smaller PNG preview is optional. |
| Scientific Diagrams | Editable SVG with named groups, selectable paths, and live text, plus a single-page vector PDF exported from the SVG. |

A standalone bifurcation scatter plot uses the Independent 2D workflow. Pairing the scatter plot with Lyapunov exponents selects the comparison workflow. Other specialized plots keep their own placement presets even when the figure has only one panel.

The comparison workflow plots existing data without computing bifurcations or Lyapunov exponents. Its upper scatter plot starts with 0.20 pt filled circles, no edges, and no connecting lines, preserving all samples. Its lower plot includes all confirmed exponent curves by default and a black short-dashed zero reference line, starting at approximately 0.8 mm dashes and 0.5 mm gaps with a 0.35 pt line width at native size; ordinary grids are off. A shared horizontal axis is used only when the two views have the same parameter meaning, units, transformation, and scale. Their parameter sampling grids may differ without interpolation or forced row pairing.

Label the exponent axis `LLE` when drawing only the confirmed largest exponent, or `LEs` when drawing multiple exponents; do not infer that an arbitrary single series is the largest. Unless the user specifies a scale, choose a display multiplier only when it improves readability and append it to the label, such as `LEs, ×10^3`, with superscript typesetting. The tick values and multiplier must recover the original values, without changing source data or duplicating the multiplier elsewhere on the axis. Explicit user labels and scales take precedence.

The [bundled three-slice preview](scientific-plotting/assets/default-three-slice-preview.png) shows the original slice demo in an 89 mm column with three colors from the SailRain palette.

### Editable scientific diagram examples

Open the SVG originals in a vector editor to explore the layers and modify the drawing.

- [Research flowchart](scientific-plotting/assets/examples/research_flowchart.svg) follows both outcomes of a decision to a common next step. Each step owns its box and label. Its connecting arrows can be edited separately.
- [Neuron and synapse](scientific-plotting/assets/examples/neuron_synapse.svg) pairs a conceptual neuron overview with a local detail. Hide the overview, expand the soma or axon group, or move the detail together with its labels and leaders. The geometry is schematic. The vesicles, transmitter release, and postsynaptic receptor follow the description in [Purves et al., *Chemical Synapses*](https://www.ncbi.nlm.nih.gov/books/NBK11009/).

Both examples were edited, saved, and reopened in Inkscape 1.4.4 and Illustrator 29.4.0. Illustrator opened three native layers in the flowchart and four in the neuron drawing. Its SVG save with **Preserve Illustrator Editing Capabilities** kept those layers after reopening. Inkscape exported the single-page vector PDFs at 88.9 × 63.5 mm and 152.4 × 57.15 mm, respectively. All 21 labels were retained as 8 pt text with embedded Times New Roman fonts. The 600 dpi proofs were rendered from those PDFs.

The [circuit symbol library](scientific-plotting/assets/circuits/circuit_symbols.svg) supplies editable parts and named pin positions. Its symbols have a 10 pt design size. At 8 pt, scale them to 80% and place the finished SVG or PDF in the paper at 100%.

## Shared Typography

Every plot type and placement uses the mathematical minus sign `−` (`U+2212`) for displayed negatives and subtraction, including negative ticks, unit exponents such as `s^{−1}`, scientific exponents such as `10^{−3}`, formulas, legends, and annotations. The common font remains Times New Roman with 8 pt main text by default, or 7 pt in the compact side-by-side layout within one column.

This is display formatting: original numerical data and arithmetic operators remain unchanged. Preserve English hyphens, filenames, identifiers, and range punctuation. Task scripts construct verified mathematical display strings explicitly; the slice renderer normalizes the numeric ticks it generates, while adapters prepare mathematical content in caller-provided labels and display aliases. Do not replace hyphens throughout arbitrary text. See the [shared typography reference](scientific-plotting/references/typography.md) for numeric rulers, scientific multipliers, mixed text, and export checks.

MATLAB raises mathematical subscripts by 2 pt from their native positions at every figure size. The [measured text compositor](scientific-plotting/scripts/draw_scientific_text.m) moves each declared subscript in the label’s local upward direction. Matplotlib uses native math placement, including for rotated labels. The 8 pt main-text and 6 pt subscript comparison is a visual reference. Directly authored Scientific Diagrams retain a 1 pt upward adjustment in live SVG text. Main symbols, units, and superscripts keep their positions. See the [typography reference](scientific-plotting/references/typography.md) for the export checks.

## Color Schemes

Choose a scheme by name from the [color scheme directory](scientific-plotting/assets/color-schemes/), or ask the skill which schemes are available. Each JSON file describes its palettes and supported uses. See the [shared color guide](scientific-plotting/references/color-schemes.md) for selection and examples.

## Requirements

Install the runtime you intend to use. Both quantitative backends use the same plot types, placement presets, and color definitions.

- **An SVG-to-PDF exporter** for Scientific Diagrams. Inkscape can export the saved SVG page from the command line. Adobe Illustrator can also export the page as a vector PDF. The [layered circuit PDF exporter](scientific-plotting/scripts/export_circuit_pdf.py) uses Inkscape and PyMuPDF (`python -m pip install pymupdf`) to preserve independent visibility for `Components`, `Wires`, and, when present, `Labels` and `Frames`. Hide `Labels` to remove annotations and titles from view while keeping pin names and function formulas visible.
- **Python backend.** The verified environment uses Python 3.12.16, NumPy 2.3.5, and Matplotlib 3.11.2. Install NumPy and Matplotlib in the environment that will run the task script (`python -m pip install numpy matplotlib`). Add an appropriate reader for the input format when needed.
- **2D Color Maps in either language** use Inkscape to convert the saved SVG to a vector PDF and Poppler (`pdftoppm`) to render the 600 dpi proof. The dense-grid regression uses Poppler's `pdfimages -list` to check that the cells and colorbar remain vector objects.
- **MATLAB R2020a or later** is the compatibility target for the five earlier quantitative workflows. This is a target, not a claim that every release has been tested; see the release-specific verification status below.
- **Times New Roman** installed for figure text. Use the selected placement's main-text size (8 pt by default, 7 pt for a compact pair within one column). The slice renderer reports an error if the requested font is unavailable.
- **MATLAB's JVM and native SVG export** for measured structured text in MATLAB figures. The compositor uses built-in XML reading to measure temporary native references. It accepts mapped text nodes or strictly matched original-glyph outlines and does not require an external SVG or PDF editor. Its calibration must be validated for the installed release and actual export settings. Temporary references stay outside the installed skill.
- **Poppler tools**, including `pdfinfo` and `pdftoppm`, for page-size checks and PDF-derived previews in the independent-plot, time-series, phase/waveform, and bifurcation/Lyapunov workflows, and for verification proofs from Scientific Diagram PDFs. The slice demo does not require them.
- **An agent that supports local skills**, such as Codex, when using the guided workflow. The slice and color map renderers also have direct MATLAB and Python interfaces.

The skill instructions, detailed workflow references, code comments, and usage examples use American English.

### MATLAB Compatibility

<details>
<summary>Tested MATLAB releases, export backends, and verification records</summary>

Each dated verification record describes the presets and width policy used for that run. Earlier 60 mm results remain historical evidence rather than verification of the later 65 mm defaults.

| MATLAB release | Slice PNG export with `export_backend = 'auto'` | Verification status |
| --- | --- | --- |
| R2020a–R2024b | Full-canvas `print`, using explicit paper dimensions and DPI | Compatibility target; not run in these releases |
| R2025a, version 25.1.0.2943329, macOS | Sized `exportgraphics`; the `print` backend can also be selected explicitly | 26 regression checks passed on 2026-10-20: 12 slice checks, 7 color-scheme checks, and 7 measured-text checks, covering both PNG backends, mathematical minus signs, structured subscripts, and reopened editable FIGs |
| Other newer releases | Sized `exportgraphics` | Compatibility target; not run in these releases |

Independent-plot layout verification on 2026-10-19 used a temporary task script in MATLAB R2025a, version 25.1.0.2943329, with both `print -dpdf -painters` and sized vector `exportgraphics`. Three synthetic cases per backend covered a single plot, long labels with negative ticks and subscripts, and two independent plots side by side. All six final PDFs preserved vector content and embedded Times New Roman with 8 pt main text; measured frames were within 0.1 mm of 60 × 45 mm after correcting export rounding, and the PDF-derived 600 dpi previews were checked for clipping and overlap. Deliberately insufficient available widths were reported while retaining frame and font targets. These checks do not certify older MATLAB releases.

Bifurcation/Lyapunov comparison verification on 2026-10-20 used a temporary task script in MATLAB R2025a, version 25.1.0.2943329, with `print -dpdf -painters -r600` and sized vector `exportgraphics`. Seven synthetic coordinate cases per backend covered single and side-by-side groups, one and multiple exponents, positive/negative/crossing data, distinct parameter grids, nonshared axes with long labels, and a thousands-scale label. All 14 final PDFs retained vector content and embedded Times New Roman with 8 pt main text; 36 measured frames had a maximum dimension error of approximately 0.028 mm after correcting export rounding. The compact zero references measured approximately 0.8 mm dashes and 0.5 mm gaps. Checks also covered LLE/LEs labels and display-factor consistency without changing source samples, zero-range and width conflicts, and nonfinite-value reporting. All accepted PDFs produced same-source 600 dpi PNGs, inspected for clipping and overlap. These were synthetic layout checks without model simulation or exponent computation; older MATLAB releases were not run.

Mathematical-minus verification on 2026-10-20 used the same MATLAB release and both vector PDF backends. Temporary synthetic fixtures covered all five plot types, with an additional logarithmic-axis and numeric-colorbar case. The four PDF workflows plus that extra case produced 10 single-page vector PDFs with embedded Times New Roman, 8 pt main text, actual U+2212 characters, and same-source 600 dpi previews. Sixteen measured frames had a maximum dimension error of approximately 0.099 mm after correcting export rounding. Native 600 dpi slice PNGs and reopened editable FIGs passed with both PNG backends. Checks covered right-side axes, unit and scientific exponents, formulas, legends, annotations, hidden labels, preserved English hyphens, and unchanged numeric data, limits, ticks, and category mappings. The phase/waveform fixture used an explicitly configured temporary single-pair canvas; placement presets were unchanged. These fixtures involved no scientific simulation, and older releases were not run.

Subscript verification on 2026-10-20 also used this release, `print -dpdf -painters`, and sized vector `exportgraphics`. Independent final-PDF comparisons covered 14 unmodified native expressions per backend, including Greek and multi-character subscripts, simultaneous scripts, negative exponents, rotations of 0, 90, −15, and 30 degrees, and 8 and 10 pt main text. Maximum subscript displacement error from 1 pt was below 0.0001 pt; main text, units, and superscripts also stayed within 0.0001 pt, with matching fonts and sizes. The four PDF workflows, native-reference comparisons, and editable legend fixture produced 12 single-page vector PDFs with embedded Times New Roman and same-source 600 dpi PNGs. Fourteen measured plot boxes had a maximum dimension error of approximately 0.078 mm. Synthetic fixtures also checked explicit italic variables and variable subscripts, upright units and descriptive or numeric scripts, shared/hidden labels, dual vertical axes, slice labels and colorbar centers, preserved sample/category mappings, and both native 600 dpi slice PNG backends with reopened editable FIGs. SVG text calibration and strict original-outline registration were both exercised. An additional print-only probe of fractional axes geometry and a manual aspect ratio remained within 0.022 pt of the expected positions. No scientific simulation or older-release execution was performed.

Pure-time-series layout verification on 2026-10-21 used MATLAB R2025a, version 25.1.0.2943329, with `print -dpdf -painters -r600` and sized vector `exportgraphics`. Twelve synthetic coordinate fixtures covered single-waveform figures in all three placements, multiple curves, multiple panels, default vertical stacks, requested two-column layouts with odd panel counts, separate width and height overrides, long labels, explicit split y-axes, different time windows, and hidden horizontal text. A requested reference line did not change the single-waveform height classification. Source arrays, curve order, and time-window sample mappings were preserved; multiple curves retained a single y-axis unless split axes were explicitly configured. Nonspanning two-column and insufficient-width requests reported conflicts while preserving the frame and font targets. All 24 accepted PDFs retained vector content and embedded Times New Roman with 8 pt main text, semantic italics, and actual U+2212 characters. After correcting export rounding, 52 measured frames had a maximum dimension error of approximately 0.066 mm; subscript corrections and unchanged glyph positions matched independent native controls within 0.0001 pt. Same-PDF 600 dpi PNGs were checked for alignment, clipping, and overlap. These were layout checks without scientific simulation; older releases were not run.

Default-width and fallback verification on 2026-10-29 used MATLAB R2025a, version 25.1.0.2943329, with `print -dpdf -painters -r600` and sized vector `exportgraphics`. Nineteen accepted synthetic coordinate cases covered all three affected plot types in all three placements, 65 mm defaults, coordinated 60 mm fallbacks, the default 89 mm and an explicit 79 mm threshold, user widths, a height-only override, multiple panels, split y-axes, external annotations, and wide paired layouts. Six expected conflicts covered layouts still too wide at 60 mm, a locked explicit 65 mm width, and both wide placements retaining 65 mm without automatic fallback. Independent checks of 44 preliminary candidate PDFs verified width decisions against actual page sizes, including export rounding; source mappings, ranges, and ticks stayed unchanged across candidates. The 38 accepted vector PDFs preserved embedded Times New Roman, 8 pt main text, semantic italics, and actual U+2212; 66 measured frames had a maximum dimension error of approximately 0.088 mm. Subscript corrections and unchanged glyph positions matched independent native controls within 0.001 pt. Original coordinates and series order were verified against 86 vector series, and same-PDF 600 dpi PNGs were inspected for clipping and overlap. Zero-reference dashes remained approximately 0.8 mm with 0.5 mm gaps at both widths. These were synthetic layout checks without scientific simulation; older releases were not run.

Compact side-by-side verification on 2026-11-11 used synthetic coordinates and MATLAB R2025a, version 25.1.0.2943329, with `print -dpdf -painters` and sized vector `exportgraphics`. The fixtures covered all three compact plot types, both width sequences, incompatible sharing, separate split y-axes, sharing only one comparison row, the 11 mm height, explicit width and threshold settings, and two intentional overflow conflicts. Twelve accepted layouts produced 24 vector PDFs with 52 frames, with a maximum frame dimension error below 0.076 mm. Actual PDF page widths were checked against the configured threshold. Checks covered embedded Times New Roman at 7 pt, mathematical minus signs, italic variables, the fixed 1 pt subscript correction, source coordinate preservation, and alignment. The 600 dpi PNGs were rendered from their respective PDFs and inspected for clipping and overlap. These checks do not certify older MATLAB releases.

Slice Plot placement verification on 2026-11-17 used synthetic categorical grids in MATLAB R2025a, version 25.1.0.2943329. Both `print` and sized `exportgraphics` produced native 600 dpi PNGs and editable FIGs for three layouts. Six slices fit in two rows within an 89 mm column, eight slices fit in two balanced rows in a one-column document, and six slices fit in one row across both columns. Canvas widths were 88.94 mm, 114.53 mm, and 165.70 mm, respectively. The largest slice-dimension deviation measured from the exported PNGs was 0.061 mm. The checks covered sample-to-color mapping, colorbar centers, editable axis labels, and native-size placement in manuscript proofs. Additional regression cases exercised partial rows, measured label spacing, explicit geometry, and width conflicts.

The renderer uses `ax.CLim` rather than the newer `clim` function name. It selects an export path that preserves the full physical canvas, including margins. The sizing and padding options used by [`exportgraphics`](https://www.mathworks.com/help/matlab/ref/exportgraphics.html) require R2025a or later; older releases use [`print`](https://www.mathworks.com/help/matlab/ref/print.html) instead. Explicit `export_backend = 'exportgraphics'` therefore requires R2025a or later. `export_backend = 'print'` is available for compatibility checks and manual selection on newer releases too.

Running the `print` backend on R2025a checks that export path on R2025a; it does not constitute an execution test on R2020a–R2024b. The task-specific PDF workflows, including bifurcation/Lyapunov comparisons, also permit full-canvas vector PDF export through `print` when the installed release cannot preserve the required canvas with `exportgraphics`. Final PDF page dimensions and internal plot-box dimensions still require separate measurement and, where necessary, correction for MATLAB coordinate rounding; choosing a backend alone does not establish dimensional acceptance.

2D Color Maps were tested on macOS with MATLAB R2025a, Inkscape 1.4.4, and Poppler 26.11.0. Five manuscript placements used the same synthetic rate grid and connection matrix. PDF checks covered the first and last cells of 500 × 500 numerical and categorical grids, descending nonuniform coordinates, zero and missing entries, and a diverging scale with asymmetric limits.

</details>

### Cross-backend verification

MATLAB R2025a and Matplotlib 3.11.2 rendered all six quantitative plot types from paired inputs on macOS. The Lorenz time series and the Logistic bifurcation and Lyapunov panels used the same samples in both languages. Measurements in the exported PDFs confirmed the specified inner frames within 0.1 mm. At both 7 and 8 pt, individual PDF glyphs showed the 2 pt MATLAB subscript adjustment and native Matplotlib placement for horizontal and rotated labels. Both color map renderers produced all five placements from the same fixtures. Both slice renderers preserved the boundary cells of five nonuniform grids in two rows, and the MATLAB FIG reopened with five editable surfaces.

### Environment Checks

Before rendering a diagram, check Times New Roman in the SVG export environment. For Python, the shared `plotting_style()` checks the font before drawing. For MATLAB, check it in the active session.

```matlab
assert(any(strcmpi(listfonts, 'Times New Roman')), ...
    'Install Times New Roman before rendering these figures.');
```

If the font is missing, install it through your operating system's font manager or explicitly agree on a different font for the task. Do not silently substitute one. For the PDF workflow checks, install Poppler through your platform's package manager and make its executables available on `PATH`. Verify them from your terminal:

```text
pdfinfo -v
pdftoppm -v
```

These PDF tools are not needed for the slice renderer or its demo.

## Use as a Codex Skill

Copy the entire `scientific-plotting/` directory into your research project's `.agents/skills/` directory. You can copy the folder with your file manager on any platform. The following shell commands are an alternative on macOS and Linux, run from this repository's root:

```bash
mkdir -p /path/to/your/project/.agents/skills
cp -R scientific-plotting /path/to/your/project/.agents/skills/
cp LICENSE /path/to/your/project/.agents/skills/scientific-plotting/
```

For a user-wide installation, use `~/.agents/skills/` as the destination and include the license in the installed skill folder. Keep its `SKILL.md`, `references/`, `scripts/`, `assets/`, and `agents/` files together. See the [official Codex skill documentation](https://developers.openai.com/codex/skills/) for discovery locations and invocation details. If the newly installed skill does not appear, restart Codex.

For an agent without local skill discovery, provide `scientific-plotting/SKILL.md` as the workflow instructions, with access to the source material and the tools for the chosen plot type.

Invoke `$scientific-plotting` and specify the plot type, placement, source, and output location. For quantitative plots, include variable mappings, units, ranges, file order, and category definitions where relevant.

**Editable research flowchart**

```text
Use $scientific-plotting to draw this review process as a flowchart for
an 85 mm column. A record with complete metadata goes straight to review.
For an incomplete record, request the missing fields before review.
Label both branches and group each step with its text. Save the editable
SVG and its matching vector PDF to results/review_process/.
```

**Scientific illustration with a detail view**

```text
Use $scientific-plotting to draw a schematic neuron and a magnified view
of one axon terminal from my annotated sketch. Use 150 mm of text width.
Preserve the supplied labels and keep the overview and detail separately
selectable. Save the SVG and its vector PDF to results/synapse/.
```

**Circuit schematic from a sketch**

```text
Use $scientific-plotting to redraw the attached amplifier circuit at 8 pt.
Use the component library, put the op-amp IDs inside the triangles, and
make only the external wires blue. Save the layered SVG and PDF.
```

**One independent plot**

```text
Use $scientific-plotting to create an independent 2D coordinate plot from
data/coordinates.csv, occupying one column in a two-column article.
Use input_V and response_V as paired coordinates, both in volts, and
connect the samples in their original order. Use 88.5 mm as this task's
explicit complete-canvas width threshold. Apply the placement's default
65 mm frame width and conditional 60 mm fallback. Keep the inner frame
38 mm high at either width and preserve the text size.
Use Python with Matplotlib. Write the .py script, vector PDF, and
PDF-derived preview to results/independent/.
```

**Two independent plots side by side**

```text
Use $scientific-plotting to place independent plots from data/first.csv
and data/second.csv side by side, in that order, spanning both columns
of a two-column article. Each file has paired position_mm and force_N
columns. Keep complete axes and independent ranges on both plots.
Make both plots a little flatter, keeping the default 65 mm width.
Choose a common height that keeps both curves easy to read. Size the
canvas from the actual labels. Write the plotting script, vector PDF,
and PDF-derived preview to results/independent_pair/.
```

**Three independent plots in one row with mixed y-axes**

```text
Use $scientific-plotting to arrange three independent 2D plots in a 1×3
row across the full width of a one-column article. Read the synthetic
files data/first.csv, data/second.csv, and data/third.csv in that order.
In each panel, plot force_N against position_mm on the left axis. In
the middle panel only, also plot torque_Nm against position_mm on the
right axis. Preserve sample order. Keep the default 30 mm width and
choose a common height based on the data in all three plots.
Save the script, vector PDF, and 600 dpi preview rendered from that PDF
to results/independent_row/. Report the native canvas dimensions.
```

**High-density bifurcation scatter**

```text
Use $scientific-plotting to create a high-density bifurcation scatter plot
from the existing paired parameter and retained_sample columns in
data/bifurcation_samples.csv, occupying one column of a two-column article.
Use the variable definitions and units in data/metadata.txt and keep the
default internal frame. Apply the scenario's starting combination:
LineStyle = 'none', Marker = 'o', MarkerSize = 0.20 pt,
MarkerFaceColor = seriesColor, and MarkerEdgeColor = 'none'.
Choose seriesColor using the existing shared color rules. Retain every
original sample and its parameter pairing. Inspect the actual frame and
local density in the exported figure; adjust the starting marker size
when needed rather than determining it from the total point count.
Write the reproducible plotting script, single-page vector PDF, and PNG
rendered from that same PDF at 600 dpi or higher to results/bifurcation_scatter/.
```

**One bifurcation/Lyapunov comparison group**

```text
Use $scientific-plotting to create a one-dimensional bifurcation and
Lyapunov exponent comparison occupying one column of a two-column article.
Plot the existing paired parameter and retained_sample columns in
data/bif.csv in the upper frame. In the lower frame, use parameter as
the horizontal coordinate and LE1 and LE2 from data/le.csv as all confirmed
exponent series, in that order. Obtain variable meanings, exponent identities,
units, and parameter scales from data/metadata.txt before plotting.
Use the default frame-width policy, starting with 65 × 30 mm upper and
65 × 15 mm lower internal frames and allowing the placement's conditional
60 mm fallback for both widths together. Keep the default marker and line
styles and retain all original samples.
Share the horizontal axis if both sources describe the same parameter,
units, transformation, and scale; their sampling grids may differ.
Use the shared color rules, show the zero reference line, and keep grids off.
Write the reproducible plotting script, single-page vector PDF, and PNG
rendered from that same PDF at 600 dpi or higher to results/bifurcation_lyapunov/.
```

**Two bifurcation/Lyapunov comparison groups side by side**

```text
Use $scientific-plotting to place two one-dimensional bifurcation and
Lyapunov exponent comparison groups side by side, spanning both columns
of a two-column article. The first group uses data/first_bif.csv and
data/first_le.csv; the second uses data/second_bif.csv and data/second_le.csv.
Use the verified parameter, retained-sample, and exponent mappings, units,
series identities, and group-specific ranges in data/metadata.txt.
Plot all confirmed exponent series and preserve all original samples.
Within each group, share the horizontal axis only when its two sources
meet the comparison workflow's conditions. Keep ranges independent between
groups and retain each identity's color across both groups.
Align the corresponding default 65 × 30 mm upper and 65 × 15 mm lower frames.
Calculate gaps, margins, and the canvas from actual labels and padding;
report any conflict with the available width without resizing frames or text.
Write the reproducible plotting script, single-page vector PDF, and PNG
rendered from that same PDF at 600 dpi or higher to results/comparison_pair/.
```

**Pure time series**

```text
Use $scientific-plotting to plot data/voltage.csv as a pure time series
occupying one column of a two-column article. Use time_s for time in seconds
and voltage_V for voltage in volts. Show 0.2 to 0.4 s with a blue curve.
Use the default 65 × 12 mm internal frame with this placement's conditional
60 mm width fallback. Calculate the complete canvas separately from the
actual text and padding; use the default 89 mm complete-canvas threshold.
Write the MATLAB script, vector PDF, and PDF-derived preview to results/voltage/.
```

**Multiple waveforms or panels**

```text
Use $scientific-plotting to plot data/run_1.csv through data/run_4.csv,
in that order, as four pure time-series panels in a one-column article.
Use time_s and voltage_V, both with the units indicated by their headers.
Show 0.2 to 0.4 s in every panel. Use the default single vertical column,
with a 65 × 15 mm internal frame for every panel and shared-bottom x-axis
text where the ranges and ticks match. Calculate the canvas from the text.
Write the reproducible script, vector PDF, and same-PDF 600 dpi PNG
to results/time_series_stack/.
```

Two or more waveforms in a single panel also start with a 65 × 15 mm frame, subject to the selected placement's width policy. Keep the default single y-axis unless the user explicitly requests `split-y` and confirms each curve's axis mapping.

**Nonspanning width fallback with split y-axes**

```text
Use $scientific-plotting to plot data/run_1.csv through data/run_3.csv,
in that order, as three vertically stacked pure time-series panels
occupying one column in a two-column article. Use the confirmed time,
voltage, and current mappings and units in data/metadata.txt. I explicitly
request split-y: place voltage on the left axis and current on the right.
Apply the default frame-width policy and the default 89 mm complete-canvas
threshold. Begin with 65 × 15 mm internal frames. If the measured complete
canvas exceeds the threshold, change all three widths to 60 mm together
and rebuild the layout. Preserve the 15 mm heights, text size, and data.
If the 60 mm layout still exceeds the threshold, report the conflict.
Write the reproducible script, accepted vector PDF, and same-PDF 600 dpi
PNG to results/time_series_split_y/.
```

To choose another threshold, explicitly add, for example, `Use 86 mm as the complete-canvas width threshold.` To fix a frame width instead, add `Use an internal frame width of 60 mm.` An explicit frame width disables automatic fallback, while the final canvas must still fit the applicable threshold.

**Two plot columns and user-specified dimensions**

```text
Use $scientific-plotting to plot data/run_1.csv through data/run_5.csv
as five pure time-series panels in a one-column article. Use the verified
time and signal mappings in data/metadata.txt. Arrange two plot columns:
panels 1, 2, and 3 down the left, then 4 and 5 down the right. Keep every
internal frame at the default 65 × 15 mm and align corresponding rows.
When the time ranges and ticks match, use shared-bottom text on panels 3
and 5. Do not create an empty sixth frame. Check the full canvas against
the available width of 150 mm and report any conflict without resizing.
Write the script, vector PDF, and same-PDF 600 dpi PNG to results/time_pair/.
```

For the same five-panel arrangement spanning both columns of a two-column article, replace the placement in that request with the spanning placement. The nonspanning compact layout below is for exactly two panels, so it does not apply to the five-panel example. To override a dimension, add an explicit instruction such as `Use an internal frame height of 18 mm, keeping the default width policy.` This changes only the height. A fixed explicit width disables automatic width fallback for that frame.

**Two plots side by side within one column**

```text
Use $scientific-plotting to place two independent 2D plots from
data/first.csv and data/second.csv side by side, in that order, within
one column of a two-column article. Use the compact 1×2 layout at 7 pt.
Use the mappings and units in data/metadata.txt. Keep both x-axes complete.
Share y only if the confirmed y variable, units, scale, display multiplier,
limits, and ticks match; otherwise report why and keep both y-axes labeled.
Use the placement's width trials and check the final PDF against 89 mm.
Write the script, native-size vector PDF, and same-PDF 600 dpi PNG
to results/compact_pair/.
```

For two pure time-series panels, use the same placement and specify the time windows and signal mappings. Request 11 mm frame height for a shorter pair. For two comparison groups, supply each group's bifurcation samples and exponent series; the compact preset uses 22 mm upper and 11 mm lower frames.

**Paired phase trajectory and waveform**

```text
Use $scientific-plotting to create four phase-trajectory-and-waveform pairs
from data/run_1.csv through data/run_4.csv, in that order. Use the full-width
placement for a one-column article. Each file contains time_s, x_V, and y_V.
Use x_V as the horizontal coordinate and y_V as the vertical coordinate of
each phase plot; plot y_V against time_s in each waveform. Both variables
are voltages in volts; use 1 to 2 s for both views and black curves.
Write the reproducible script and final figures to results/phase/.
```

**2D Color Maps**

```text
Use $scientific-plotting to place the firing-rate grid and connection matrix
side by side across both columns at 170 mm. Read the parameter edges and
rate units from the MAT file. Keep the CSV row and column labels in order.
Weights are directed from row to column, with zero as the reference and NA
as missing. Use Python and export the adapter, SVG, vector PDF, and PDF-derived
600 dpi preview to results/color_maps/.
```

For a flat 500 × 500 bifurcation map, supply the parameter coordinates and the verified category definitions with their color order. Request Slice Plots when the intended figure uses sheared planes. To reproduce the five map layouts with synthetic data, add the skill’s `scripts` directory to the MATLAB path and run `demo_2d_color_maps(output_directory)`. See the [2D Color Maps interface and example](scientific-plotting/references/plot-types/2d-color-maps.md#render-with-the-selected-backend).

**Slice Plots**

```text
Use $scientific-plotting to render data/map_1.mat, data/map_2.mat, and
data/map_3.mat as Slice Plots, in that order, within one 89 mm column of a
two-column article. Use the coordinate vectors, matrix orientation, category
definitions, and colors documented in data/metadata.txt. Share horizontal
text by column if the horizontal axes have the same meaning, units, scale,
display range, and ticks. Use MATLAB and write the adapter, editable FIG, and
600 dpi PNG to results/slices/.
```

Relative data and output paths in these requests refer to the research project. Keep source data, task-specific scripts, and generated figures outside the installed skill directory.

### Place Independent and Bifurcation/Lyapunov Figures at Native Size in LaTeX

Frame dimensions and the selected font size refer to the PDF's native physical size. Once its measured total width fits the intended column or document width, include it without a resizing option:

```latex
% In the preamble:
\usepackage{graphicx}

% In the document:
\begin{figure}[!t]
\centering
\includegraphics{figures/independent_plot.pdf}
\caption{A task-specific description.}
\end{figure}
```

Replace the example filename with the accepted comparison PDF when placing a bifurcation/Lyapunov figure. Use `figure*` instead of `figure` for a figure spanning both columns. Setting `width=\columnwidth` or `width=\textwidth` changes the frame dimensions and text size unless the PDF already has exactly that width; do not use it to imply that the original dimensions are preserved. If the figure does not fit, resolve the layout constraints before placing it. The single-plot and side-by-side examples do not impose a universal journal column width.

## Run the MATLAB Demo

Set `skill_root` to the actual skill directory, then run:

```matlab
skill_root = '/absolute/path/to/scientific-plotting-skill/scientific-plotting';
addpath(fullfile(skill_root, 'scripts'), '-begin');
which render_slice_plots

output_dir = tempname(tempdir);
[fig, ax, cb] = demo_bifurcation_slices(3, output_dir);
```

The demo creates three small synthetic MAT files, reloads them through an explicit field mapping, and renders three slices within an 89 mm example column. The output directory contains:

- `synthetic_slice_01.mat`, `synthetic_slice_02.mat`, and `synthetic_slice_03.mat`.
- `demo_3_slices.fig`, an editable MATLAB figure.
- `demo_3_slices.png`, the main 600 dpi export.
- `demo_3_slices_preview.png`, a smaller preview approximately 1,000 pixels wide.

The no-argument call, `demo_bifurcation_slices()`, creates **five** slices in a new unique directory under MATLAB's `tempdir` and prints that directory's path. The default does not depend on MATLAB's current working directory. An explicitly supplied output directory is used as provided; keep it outside the installed skill.

The demo loads the SailRain scheme and explicitly selects palette rows `[1, 2, 12]`, retaining the gray, bright cyan, and magenta colors shown in the bundled preview. This selection is an example, not a rule for all three-category datasets.

These synthetic inputs demonstrate plotting and layout only. They are not simulation results, measurements, or evidence of dynamical behavior.

## Slice Plots MATLAB Interface

After adapting your verified data to the required structures, call:

```matlab
[fig, ax, cb] = render_slice_plots(slices, categories, ...
    'two-column-document-single-column', [], options);
```

| Input | Required contents |
| --- | --- |
| `slices` | A nonempty struct vector. Each element has coordinate vectors `x` and `y`, plus a categorical matrix `S` with size `[numel(y), numel(x)]`. Optional fields are `title`, `source_file`, and a scalar `metadata` struct. |
| `categories` | A scalar struct containing unique numeric `codes`, matching display `labels`, and an N × 3 RGB `colors` array with values in `[0, 1]`. Their order determines the shared colorbar order from bottom to top. |
| `placement` | Placement file base name without `.md`. |
| `available_width_mm` | Available width for the complete canvas. Pass `[]` to use 89 mm for `two-column-document-single-column`. Supply a width for the other two placements. |
| `options` | An optional scalar struct for layout, axis labels, display ranges, typography, and export settings. Unknown option names are rejected. |

Coordinates must already be in display units, finite, and strictly increasing, with at least two points per axis. **Rows of `S` correspond to `y`; columns correspond to `x`.** Different slices may use different grid sizes and nonuniform sampling. Every matrix entry must be finite and covered by `categories.codes`.

The renderer preserves each original classification sample as a flat colored cell, including the last row and column. All slices share one colorbar, so their category definitions and colors must be consistent. It returns an editable `fig`, one shared physical drawing axis `ax`, and the colorbar `cb`.

Frequently used options include:

| Options | Purpose |
| --- | --- |
| `columns`, `slice_width_mm`, `slice_height_mm`, `slice_drop_mm` | Number of columns and slice geometry |
| `slice_gap_mm`, `row_gap_mm`, `margins_mm` | Minimum spacing and margins for automatic placement. Margin order is `[left, bottom, right, top]`. |
| `figure_mm`, `colorbar_mm` | Canvas `[width, height]` and colorbar `[left, bottom, width, height]`, in millimeters |
| `x_limits`, `y_limits`, `x_ticks`, `y_ticks`, `x_label`, `y_label` | Coordinate display and labeling |
| `x_text_mode` | `each-slice` (default). Use `bottom-per-column` for confirmed compatible horizontal axes. All slices retain their tick marks. |
| `output_prefix`, `formats`, `resolution`, `preview_width_px` | Output path without an extension, FIG/PNG format selection, resolution, and optional preview width |
| `export_backend` | `auto` (default), `exportgraphics`, or `print`; the selected PNG backend is recorded in `fig.UserData.export_backend` |

An empty `output_prefix` creates a figure without writing files. With a nonempty prefix, the defaults export FIG and PNG at 600 dpi. Omit `columns` for automatic selection under the chosen placement. Existing scripts can also call `render_bifurcation_slices(slices, categories, options)` directly for manual layout with the same default slice dimensions.

See the [Slice Plots reference](scientific-plotting/references/plot-types/slice-plots.md) for MAT adaptation and detailed checks, and the [placement-aware renderer](scientific-plotting/scripts/render_slice_plots.m) for MATLAB help.

## Data Preservation and Verification

- Treat original files as read-only and preserve their verified sample order, category definitions, and provenance. Default rendering uses the original samples without interpolation, smoothing, or downsampling.
- Confirm variables, units, coordinate orientation, and category meanings from the actual source. Keep unit conversions and display mappings explicit in the task-specific adapter.
- For 2D Color Maps, check outer cells, orientation, missing values, and the colorbar against the source. Inspect the SVG, vector PDF, and PDF-derived 600 dpi proof at native placement size.
- For Scientific Diagrams, verify steps, components, connections, and labels against the supplied material. Inspect the saved SVG for named layers, correctly grouped parts, live text, and individually selectable paths. Check the single-page vector PDF at its intended size and inspect a proof rendered from it at 600 dpi or higher. For [circuit schematics](scientific-plotting/references/plot-types/circuit-schematics.md#export-and-check), check that toggling `Labels` in the SVG and PDF leaves the symbols and their internal markings intact. Test a copy in the relevant editor only for a requested compatibility check or a specific editing issue.
- Use existing data for quantitative plotting. Simulation, model changes, numerical solving, classification design, and dynamical interpretation fall outside the current workflows.
- Check the selected samples or category cells, figure dimensions, fonts, labels, colors, and output files. Inspect a high-resolution rendering for clipping, overlap, and unnecessary whitespace. Explicit millimeter dimensions have a 0.1 mm tolerance.
- Follow the selected plot type's export checks: inspect the final vector PDF and its derived preview for independent plots, time series, phase/waveform composites, and bifurcation/Lyapunov comparisons; inspect the native PNG for slices and reopen the editable FIG when using MATLAB.

## Extending the Skill

Extend the two dimensions independently:

1. **Add a plot type** under `scientific-plotting/references/plot-types/`, defining its input contract, rendering behavior, outputs, and verification. Document both quantitative backends and add reusable renderers when the workflow benefits from them.
2. **Add a placement** under `scientific-plotting/references/placements/`, defining the target context, dimensions, arrangement, and required user inputs. Presentation slides and other output contexts are possible future placements.
3. Register the new route in `SKILL.md` and document any compatibility requirements between the new reference and existing references. Update examples and verification as needed.

The current package supplies the seven plot types and three article placements listed above. Additional plot families and presentation-oriented placements remain future extensions.

To add a color scheme, place its JSON definition in the [color scheme directory](scientific-plotting/assets/color-schemes/). The [shared color guide](scientific-plotting/references/color-schemes.md#add-a-scheme) includes a minimal example.

## Run the Regression Checks

For the Python runtime, typography, and renderer tests, run from the repository root with the Python plotting and export prerequisites installed.

```bash
python -m unittest discover -s tests -p 'test_*.py' -v
```

The MATLAB tests cover color scheme discovery and selection, slice layouts and export, measured text, and [2D Color Maps](tests/test_2d_color_maps.m). Run the suite from the repository checkout.

```matlab
repo_root = '/absolute/path/to/scientific-plotting-skill';
results = runtests(fullfile(repo_root, 'tests'));
assert(all([results.Passed]), 'Plotting regression checks failed.');
```

Tests require Times New Roman and write outputs to new temporary directories. The main output directory is printed so that high-resolution files can also be inspected visually. Running these checks in an older MATLAB release is required before claiming that release has been tested.

## Repository Layout

```text
.
├── .gitignore
├── LICENSE
├── README.md
├── tests/
│   ├── test_2d_color_maps.m
│   ├── test_bifurcation_slices.m
│   ├── test_color_schemes.m
│   ├── test_scientific_text.m
│   ├── test_python_backend.py
│   ├── test_slice_plots.py
│   └── test_2d_color_maps.py
└── scientific-plotting/
    ├── SKILL.md
    ├── agents/
    │   └── openai.yaml
    ├── assets/
    │   ├── color-schemes/
    │   ├── default-three-slice-preview.png
    │   └── examples/
    │       ├── color_maps/
    │       │   ├── synthetic_connection_weights.csv
    │       │   └── synthetic_firing_rate.csv
    │       ├── neuron_synapse.svg
    │       └── research_flowchart.svg
    ├── references/
    │   ├── color-schemes.md
    │   ├── quantitative-backends.md
    │   ├── typography.md
    │   ├── placements/
    │   └── plot-types/
    └── scripts/
        ├── demo_2d_color_maps.m
        ├── demo_bifurcation_slices.m
        ├── draw_scientific_text.m
        ├── list_color_schemes.m
        ├── load_color_scheme.m
        ├── select_palette.m
        ├── render_2d_color_maps.m
        ├── render_bifurcation_slices.m
        ├── render_slice_plots.m
        ├── render_slice_plots.py
        ├── render_2d_color_maps.py
        ├── scientific_plotting.py
        ├── select_plot_backend.py
        └── private/
            ├── draw_color_map_cells.m
            ├── prepare_color_map_panel.m
            ├── render_slice_plot_figure.m
            └── space_slice_plot_panels.m
```

## License

Copyright (c) 2026 Pierson Bian. Released under the [MIT License](LICENSE).
