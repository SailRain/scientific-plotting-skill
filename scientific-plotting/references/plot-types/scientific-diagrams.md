# Scientific Diagrams

Draw an editable flowchart, architecture diagram, or explanatory illustration from the user's text, sketch, or confirmed relationships. Author the SVG directly using the guidance here and the selected placement. The SVG is the editable master. Export the publication PDF from that saved master. For electrical circuits, use the [circuit schematic instructions](circuit-schematics.md) for symbol selection, wiring, layers, and PDF export.

## From source to drawing

- Identify what the reader should be able to trace or recognize. Match each visible step, condition, component, connection, and label to the supplied material. A sketch can establish connectivity or spatial order without establishing dimensions. Resolve ambiguity that would change the scientific meaning.
- Choose the layout to match the relationship. Lay out a sequence of steps in one reading direction. For paired information, align each name with its value or each source item with its counterpart on the same row. For example, “Revision interval” and “Four years” form a label and value. When several participants exchange messages, give each participant a column and arrange the exchanges from top to bottom in event order.
- In a workflow, put the condition at a decision and label its exits close to the split. Show parallel operations and alternatives distinctly. Paths carrying the same input from one source to several destinations can share a line up to the branch point. Give connections with different meanings separate paths. Rejoin paths at their actual common successor. Route feedback through open space to the step it affects. If a connection takes a long detour, consider moving the related modules closer. Trace each possible path in the finished figure.
- For a structure or principle, use enclosure for membership, a labeled arrow for a directed relationship, and a plain leader to identify a part. Align comparable modules. Keep callout leaders visually distinct from arrows that denote transport or causation.
- Use the overview to locate a feature and connect that location to an inset when its structure or relationships are hard to see at publication size. A neuron overview can mark a synapse, while the detail shows the relative positions of vesicles, neurotransmitter, and receptors. When considering another panel, ask what information or visible detail the reader would lose if it were omitted.
- Illustrate an object when its silhouette, relative position, or internal structure explains the point. Draw the outer contour first, then the few internal features needed for identification. Use editable shapes for regular parts and Bézier paths for organic contours, placing anchors at meaningful changes of curvature. Keep touching and overlapping parts individually selectable. Show a scale bar, measured proportions, values, or mechanistic detail only when the source supports them.
- Place labels at final publication size while arranging the drawing. Keep port locations and arrowheads clear of text, route around unrelated structures, and minimize ambiguous crossings. Give elements at the same level with the same role a consistent style. Use local lightness contrast, stroke weight, or white space to draw attention to a focal structure. For example, accent the thalamus while keeping the surrounding brain contours recognizable and preserving their relative proportions. Use the [shared colors](../color-schemes.md) for task-defined roles and pair meaningful colors with labels, line styles, or shapes.
- When a schematic accompanies a quantitative result, link the relevant feature and data panel with a consistent variable name, symbol, or panel reference. For example, label a circuit node $V_m$ and its membrane potential trace $V_m(t)$. Prepare the data panel separately, using the supplied data and the existing rules for its quantitative plot type. If the source describes only the circuit, the schematic stands on its own.

## Size the canvas

For a circuit, apply the [circuit width decision](circuit-schematics.md#choose-the-page-width) to the complete layout at final print size.

- Use each explicitly requested figure dimension for both the SVG page and the exported PDF. For example, “make it 170 mm wide” sets the page width. If only the width is specified, derive the height from the drawing.
- Lay out the artwork and labels at their final publication size. Set each unspecified page dimension from the full extent of the artwork, text, leaders, and arrowheads, with enough margin to keep them clear of the page edge.
- Treat the space available at the selected placement as an upper limit. Use the width from the manuscript, template, or confirmed instructions when available. A compact drawing can occupy less than the available width. If the column width is unknown and the diagram is clearly readable in a single column, proceed at its natural size. A brain section with a single thalamus callout is one example.
- If the drawing exceeds a known limit, first adjust spacing or wrap labels while preserving the final font size and reading order. Ask about placement only when the remaining choice affects the composition or legibility. For example, if a five-stage flowchart fits across two columns in one row but fitting it into one column would change the reading order, describe the two layouts and ask which the user needs.

## Build the editable SVG

1. Set the root SVG namespace, physical `width` and `height` in millimeters, and a matching `viewBox`. A convenient coordinate system makes the viewBox width and height equal to the physical dimensions converted to points (`mm × 72 / 25.4`). In that coordinate system use `font-size="8"` for 8 pt text and unitless point values for geometry. Keep parent scale transforms out of type and stroke measurements, or account for them explicitly.
2. Create named top-level groups for the parts a reader will hide or lock. Inside each, group the objects the reader will move or copy together. Keep background fills behind the art, cross-module connections clear of the nodes, and annotations readable. Use the fewest layers that make editing clear. A step owns its box and editable label. An inset owns its border, local labels, and local leaders. A connection spanning two movable modules can live in a separate named group. Recheck its endpoints after a module moves.
3. Give major groups and important paths unique, readable IDs. Mark top-level groups with both `inkscape:groupmode="layer"` and `i:layer="yes"` using the namespaces below. Set `inkscape:label` and `data-name` to the human-readable name. These attributes identify the layers in Inkscape and Illustrator.
4. Write actual `<text>` and, for mixed styling, `<tspan>` elements. Use [shared typography](../typography.md) for mathematical signs, baselines, and italics. Use native paths, circles, polygons, and other vector primitives for the drawing. Keep connectors separately selectable, with their arrowheads attached or grouped. Keep the file self-contained. Rendering from an embedded screenshot or outlining every glyph loses the requested editability.

This fragment places a step and its live label inside a layer. The root dimensions illustrate the point-based coordinate system.

```xml
<svg xmlns="http://www.w3.org/2000/svg"
     xmlns:i="http://ns.adobe.com/AdobeIllustrator/10.0/"
     xmlns:inkscape="http://www.inkscape.org/namespaces/inkscape"
     width="50.8mm" height="25.4mm" viewBox="0 0 144 72">
  <g id="Process_steps" data-name="Process steps" i:layer="yes"
     inkscape:groupmode="layer" inkscape:label="Process steps">
    <g id="Review_record" inkscape:label="Review record">
      <rect x="35" y="24" width="74" height="24" rx="3" fill="white" stroke="black"/>
      <text x="72" y="39" text-anchor="middle"
            font-family="Times New Roman" font-size="8">Review record</text>
    </g>
  </g>
</svg>
```

Open the [research flowchart](../../assets/examples/research_flowchart.svg) to inspect how its two branches rejoin. Open the [neuron and synapse illustration](../../assets/examples/neuron_synapse.svg) to inspect an overview and its separately movable detail. Both are original conceptual examples. Adapt the structure to the user's material.

## Export and acceptance

- Save the editable `.svg` first. Export its **page** as a single vector PDF at native size using Inkscape or Illustrator. In Illustrator, open a copy of the SVG, retain the artboard, and save a PDF with live fonts. Keep the SVG master available for future edits. The default delivery consists of the SVG and its matching PDF.
- With Inkscape and Poppler, these commands export the saved SVG and produce a disposable proof. Use the task's actual filenames. Store the proof in a temporary or task output directory.

  ```sh
  inkscape figure.svg --export-area-page --export-type=pdf --export-filename=figure.pdf
  pdfinfo -box figure.pdf
  pdftoppm -r 600 -png -singlefile figure.pdf figure_proof
  ```

- Inspect the saved SVG source. Check that layer names describe their contents, IDs are unique, and local references resolve. For circuits, follow the [circuit layer rules](circuit-schematics.md#connect-layer-and-color-the-circuit) and match added annotations in `Labels` to their components. For other diagrams, confirm that parts that move together share a group, including their labels. Verify that labels use `<text>` (with `<tspan>` as needed) and that contours and connectors are individually selectable native vector elements.
- Confirm a single PDF page, its physical dimensions (within `0.1 mm` of explicit targets), vector paths, and fonts. Inspect the actual PDF fonts and objects, then inspect a rendering from that PDF at 600 dpi or higher. Trace every branch and callout, compare the SVG and PDF, and check line ends, glyphs, clipping, overlaps, and legibility at intended size. Correct the master and regenerate the PDF if a change is needed. Report the final page width and height in millimeters along with source mappings, placement, overrides, output paths, and checks completed. For a circuit that fits one column directly, record the dimensions in the files and omit a separate size notice.

### Editor compatibility checks

Test editing behavior on a disposable SVG copy only when the user requests a compatibility check or a specific editing problem needs investigation. Use the relevant editor and report the operation and result. For example, if a layer disappears after saving, locate it by name, save the copy, reopen it, and check its name and contents again.

When saving an edited SVG from Illustrator, enable **Preserve Illustrator Editing Capabilities** to retain native layers on reopen. Verify the root still declares the intended physical width and height. Illustrator 29.4 can retain the artboard in its editing data while exporting only a portable `viewBox`. Restore missing millimeter dimensions on the edited SVG before using it for the next PDF export.
