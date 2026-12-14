# Quantitative plotting with MATLAB or Python

Select the plot type and placement through the [main workflow](../SKILL.md). Use their data interpretation, dimensions, display settings, and acceptance checks in the chosen language.

## Select the runtime

| Task situation | Action |
| --- | --- |
| The user names Python or MATLAB | Use that backend directly. If unavailable, report the missing runtime or license and confirm before switching. |
| No language is specified and MATLAB can start | Use MATLAB. A local installation may be outside the shell search path. |
| No language is specified and MATLAB is missing or its license cannot be checked out | Use Python with Matplotlib and report the selection. |
| A task fails during data loading, plotting, export, or verification | Inspect the underlying error in the chosen workflow. A backend switch requires the user's agreement. |

Check the Python environment selected for the task. It needs NumPy and Matplotlib, with Times New Roman installed and visible to the renderer. Use the libraries appropriate for the supplied data format, such as SciPy for a conventional MAT file. The task script can locate the skill's installed `scripts` directory on the MATLAB path or Python import path. An explicitly requested MATLAB task can run entirely in MATLAB.

Where Python is available, the optional [preflight](../scripts/select_plot_backend.py) implements the table. From the scripts directory, run `python select_plot_backend.py auto` using the intended Python interpreter. Replace `auto` with `matlab` or `python` to check an explicit request. Pass `--matlab /path/to/matlab` for a custom installation. On success it prints the backend on standard output and the reason and executable on standard error. The preflight checks startup separately from any plotting code.

## Write the task script

For the four coordinate-based workflows, write a task-specific script reading the verified source columns. In Python, use the [shared plotting helpers](../scripts/scientific_plotting.py) during both drawing and export. Compute the complete canvas from measured labels and the selected placement. Convert millimeters to inches for the figure and to fractions of that figure for `fig.add_axes`. Preserve each data rectangle when arranging ticks, legends, split axes, or multiple panels. Saving the entire canvas preserves its physical size.

```python
from matplotlib.figure import Figure
from scientific_plotting import export_vector_pdf, load_color_scheme, math_label, plotting_style, select_palette

# The adapter has read t and signal, and computed canvas_mm and axes_rect
# from the chosen placement and the actual labels.
with plotting_style(font_size=8):
    fig = Figure(figsize=tuple(mm / 25.4 for mm in canvas_mm))
    ax = fig.add_axes(axes_rect)
    line_color = select_palette(load_color_scheme(), "series", 1)[0]
    ax.plot(t, signal, color=line_color)
    ax.set_xlabel(math_label({"text": "t", "font_angle": "italic"}))
    ax.set_ylabel(math_label({"text": "x", "font_angle": "italic", "subscript": "1"}))
    proof = export_vector_pdf(fig, output_pdf)
```

Use `math_label` for declared text, subscripts and superscripts, including literal Unicode Greek letters and U+2212. A string is a literal label. A sequence of atoms selects the typeface and attachments for each fragment. Specified custom point sizes for individual runs need a task-specific native mathematical layout and an export check. Preserve native script positions for the selected sizes. See [scientific typography](typography.md).

For [2D Color Maps](plot-types/2d-color-maps.md) and [Slice Plots](plot-types/slice-plots.md), use the selected language's reusable renderer and a task-specific data adapter by default. If the renderer cannot meet the user's requirements, use it as a reference, reuse relevant components, or write a custom plotting script as needed. All other applicable requirements remain unchanged. Both languages read the [shared colors](color-schemes.md). Supply the real input paths, verified mappings, plotting options, and destination in the delivered script.

## Export and inspect

- **Coordinate plots.** Write a single-page vector PDF. Render its PNG proof from that file with Poppler at 600 dpi or higher. Check the embedded fonts, mathematical text and physical frame dimensions in the PDF.
- **2D Color Maps.** Save a live-text SVG with vector cells and colorbars. Export that SVG page to a single-page vector PDF using Inkscape, then render the PDF proof at 600 dpi.
- **Slice Plots.** Write a native 600 dpi PNG of the complete canvas. MATLAB also saves the editable FIG by default and checks it after reopening. In Python, deliver the task script and check the exported PNG, its physical dimensions, boundary cells, and category/colorbar alignment.

Deliver the script that generated the files and identify the backend used. Preserve source sample order, units, limits, category meanings, and confirmed colors in all outputs.
