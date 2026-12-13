# Circuit schematics

Use this [Scientific Diagrams](scientific-diagrams.md) workflow to turn a circuit sketch, reference figure, or description of the connections into an editable, layered SVG and a matching single-page vector PDF. A circuit may use any of the three manuscript placements.

## Select and size the symbols

For a request such as “redraw this circuit,” use the reference to identify the components, pin functions, polarities, signal directions, and connections. Use the selected template for symbol geometry and internal markings, and apply the skill's publication typography. An explicit user request overrides only the styling choices it names.

Use the user's specified template when provided. Otherwise, use the [bundled circuit symbol library](../../assets/circuits/circuit_symbols.svg). Its nominal main-text size is **10 pt**, and one local coordinate unit is one point. Each component group has an SVG `id` and a `data-pins` attribute containing a JSON object that maps pin names to local `[x, y]` coordinates.

1. When the library contains a matching component, copy its SVG group with a unique instance ID and omit its catalog placement. Preserve its outline, pin stubs, relative stroke widths, and internal markings. If the pins occupy different positions in the reference, route each wire by pin name and function. For example, an AD844 labeled Q keeps the template's `+`, `−`, `Z`, and `W`.
2. Set the scale to **final main-text size / template main-text size**. With the default **8 pt Times New Roman** main text, a symbol from the bundled library uses `scale(0.8)`. At 10 pt it uses its native size. For example, `translate(40 25) scale(0.8)` places a copy in page coordinates measured in points. Apply the same transform to pin coordinates when attaching wires. This scales the body, original strokes, pin stubs, and junction diameters together. Match external wire widths to the scaled template wiring.
3. Set added annotations as live text in `Labels`, in page points outside the symbol's scale transform so an 8 pt label prints at 8 pt. Keep labels legible when rotating a symbol. Use [Scientific Diagrams typography](../typography.md#subscript-placement-by-rendering-backend) for mathematical signs and subscripts.
4. Put each **op-amp designator inside its triangle**. Position the visible glyphs between the polarity marks and sloping edges, and check two-digit subscripts at print size. Put a function block's designator below its body so its pin names remain identifiable.

For the four symbols below, the thin end corresponds to the template's local `left` pin and the thick band to its local `right` pin. After rotation or mirroring, follow the end markings when connecting the pins. By default, the markings alone indicate polarity or signal direction.

| Component | Thin end | Thick band |
|---|---|---|
| Memristor, memcapacitor, or meminductor, when polarity matters | Positive | Negative |
| Function module (`sine-module`) | Input | Output |

The function module shows `sin(·)` as an editable example. An input of `V` at the thin end gives `sin(V)` at the band. Replace the formula with the function in the supplied circuit, such as `tanh(·)`, `abs(·)`, or `cos(·)`. Retain both leads and center the text between the thin edge and the band. Keep the formula readable when mirroring the symbol.

### Custom rectangular components

If the selected library has no matching symbol, use **AD844** or **AD844 Wide** as a guide to body proportions, pin spacing, stroke width, and clearance around labels. Take the pin names, order, and functions from the circuit. The following dimensions are starting points at 8 pt, measured between stroke centerlines.

| Reference | Body width | Body height | Pin row spacing |
|---|---:|---:|---:|
| AD844 | 14.13 pt | 19.29 pt | 10.50 pt |
| AD844 Wide | 17.45 pt | 21.54 pt | 13.44 pt |

Set the height from the number of pin rows and the width from the labels and designator at print size. Leave enough clearance around the text and trim excess space. For example, an RS trigger can use the AD844 Wide body with Q centered opposite R and S. A four-row device can use the AD844 row spacing and a wider body to fit longer labels.

Use a consistent body size for each component type. Where possible, align connected pins on neighboring components so a straight wire can replace short, unnecessary bends.

### T-shaped pin stub

To add the optional `t-shaped-pin-stub` symbol, place its `base` anchor at the component pin and rotate or mirror the stub about that anchor to point outward. Group it with the component in the `Components` layer and match the component color by default.

At the 10 pt template size, the lead is 6.5 pt long, the crossbar spans 4.125 pt, and the stroke is 1 pt wide. At 8 pt, these dimensions scale to 5.2 pt, 3.3 pt, and 0.8 pt, respectively.

## Choose the page width

Use the supplied layout when redrawing a circuit, even from a hand-drawn sketch or rough mockup. Preserve the relative positions of the panels, the order of components, the direction of signal flow, and continuous feedback paths. Adjust spacing, local wire bends, and label positions for clarity. Split a row, rearrange modules, or replace a continuous wire with matching signal labels across rows only when the user authorizes that change.

Lay out the circuit at its final type size and template scale. Trim excess space, then measure the entire drawing, including strokes, terminal labels, wiring, frames, and the margins needed for legibility. This is its compact natural width. For a one-column fit in a two-column article, use the template's actual column width when known. Otherwise use **82.5 mm** as the decision threshold for this circuit workflow.

| User's placement or width | Action |
|---|---|
| Explicit figure width | Set both output pages to that width and derive any unspecified height from the layout. Ask only if that width conflicts with another explicit placement requirement. |
| One-column article, or permission to span both columns | Use the compact natural width, with the full text width as the upper limit when known. If the layout still exceeds that limit, report the width needed and ask which layout change is acceptable. |
| Placement unspecified, or a two-column article with spanning undecided (including a preference for one column) | If the layout fits one column, deliver directly without a sizing question or a separate width notice. If it is wider, give the estimated width, ask whether the figure may span both columns, and wait for the user's answer. |
| Spanning explicitly ruled out | Deliver directly if the layout fits one column. If it is wider, report the width needed and ask which layout change the user permits before reworking the circuit. |

An 86 mm circuit fits a known 90 mm column directly. For a circuit measuring 108 mm with unspecified placement and template, ask “At 8 pt, the original layout needs about 108 mm. May the figure span both columns?” If the user agrees, deliver it at 108 mm.

## Connect, layer, and color the circuit

Trace each input, output, and feedback path to the actual component pins. Preserve input polarity, terminal names, connection dots, and crossing conventions. Repeated signal or ground labels can establish electrical continuity across separate parts of the page. Resolve a source ambiguity with the user when it changes which pins connect.

For a nonconnecting crossover, use the scaled `crossover` curve as part of the wire in `Wires`. Draw the incoming straight segment, semicircle, and outgoing straight segment as **one continuous SVG subpath** with a single initial `M`. Join the segments at the template's two anchors with `stroke-linejoin="miter"`, a uniform stroke, and `fill="none"`. Keep the crossing wire continuous and independently selectable. Leave out junction dots, white underlays, masks, and any straight shortcut across the base of the arc.

For a current arrow, route the wire between the actual connection points. Copy only the `<polygon>` from `current-direction` at the same uniform scale as the components (0.8 at 8 pt). The sample lines and their `data-pins` show one possible wire length. Point the arrowhead along the indicated current on a straight segment clear of junctions, bends, and labels. To shorten or lengthen the wire, edit its path and reposition the arrowhead, preserving its size and shape.

Use the [SVG layer attributes](scientific-diagrams.md#build-the-editable-svg) for each top-level group. The table follows the editor's layer stack from top to bottom. Write the SVG groups in reverse order so the upper layers paint last.

| Layer | Contents |
|---|---|
| `Labels` (when annotated) | Component designators, parameter values, voltage and current labels, external polarity marks, panel letters, and module titles. |
| `Components` (required) | Symbols, pin stubs, hollow terminals, and markings intrinsic to each symbol. Group these markings with the symbol. |
| `Wires` (required) | External conductors with current arrowheads and solid junction dots above them. Keep each wire path and arrowhead separately selectable. |
| `Frames` (as needed) | Module outlines, dividers, and background fills. |

Assign text by its role. The AD844's `Z` and `W`, an op-amp's polarity signs, and a function module's formula stay in `Components`, even when `sin(·)` changes to `tanh(·)`. Added annotations such as $R_1$, $C_2$, $i_L$, and $U_i$ belong in `Labels`, including an op-amp designator inside its triangle.

For a multipanel circuit, use matching panel groups in each applicable layer, such as `(a) Common collector` and `(b) Paired transistors`. Pair components and annotations by English name, such as `Resistor R1` and `Resistor R1 label`, with unique IDs across the SVG. To move or copy a component with its annotations, select both groups across the two layers and recheck the wire endpoints.

Use black ink on white by default. With a reference, match colors by object, including signal names, component values, wire segments, junctions, and frame strokes. An explicit instruction overrides the reference for the named objects. For example, “make the wires blue” colors just the external conductors. Preserve the colors of the pin stubs, junction dots, ground symbols, and labels. Keep these styles independently editable within their layers.

## Export and check

Save a self-contained SVG with physical page dimensions, live text, selectable paths, and unique IDs. From the figure's working directory, export the SVG page at native size with the [layered circuit PDF exporter](../../scripts/export_circuit_pdf.py).

```sh
python3 /path/to/scientific-plotting/scripts/export_circuit_pdf.py amplifier.svg amplifier.pdf
pdftoppm -r 600 -png -singlefile amplifier.pdf amplifier_proof
```

The exporter preserves each layer and its initial visibility. Older SVGs with `Wires`, `Components`, and optional `Frames` export with their original text grouping.

- Check the saved SVG's layer order, matching panel groups, and live text. Trace wire ends, branch dots, crossings, and feedback returns against the supplied circuit.
- Verify that the PDF has one page matching the SVG, vector geometry, and embedded fonts at the final sizes. Check independent layer visibility in both files. When present, hide `Labels` and confirm that added annotations disappear while intrinsic markings remain. Restore the original visibility settings.
- Inspect the PDF proof for readable polarity signs, clearance around designators, and the intended colors at component-to-wire boundaries. Zoom in on each crossover to check that both ends of the arc meet the straight segments without gaps or notches and that the other wire remains visible throughout. The [editor compatibility checks](scientific-diagrams.md#editor-compatibility-checks) apply when a user requests a specific editor check or reports an editing problem.
