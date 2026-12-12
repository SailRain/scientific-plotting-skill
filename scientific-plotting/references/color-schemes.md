# Shared Color Schemes

The [color scheme directory](../assets/color-schemes/) contains one JSON file per scheme. To answer “Which schemes are available?”, read the directory or call `list_color_schemes()` in MATLAB or Python. Report the display names and IDs found there. Read the selected definition for its supported roles, defaults, palette notes, and RGB values.

## Choose colors for a figure

1. Apply the user's explicit colors and confirmed task mappings first. If the user specifies only one curve color, use it for all curves in every panel, including both views of a phase/waveform pair.
2. Load the requested scheme by ID or display name. With no request, `load_color_scheme()` selects SailRain. If display names match more than one scheme, use the ID to disambiguate.
3. Select the palette for the plot role. A named palette overrides the role's default. If the scheme lacks the requested role or has too few distinct colors, use explicit task colors when available. Otherwise ask for colors or another scheme. Deliberate reuse is allowed when requested.
4. Record the scheme ID, palette, selected rows, identity-to-RGB mapping, and overrides in the task configuration. Use the verified task and dataset to interpret variables, classes, and regions. The plot type and placement govern typography, axes, geometry, and export.

| Role | Assignment |
| --- | --- |
| Series and phase trajectories | Count distinct identities across the complete figure, in confirmed order. Keep each assignment wherever that identity appears. For paired phase and waveform views, follow the scheme's usage note for shared or separate colors. Multiple trajectories can share a single phase color when distinct colors are unnecessary. |
| Flat categorical maps and slices | Choose distinguishable rows from the corresponding table. Keep codes, labels, and RGB rows together in verified display order, including when reordering. Optional source labels describe the palette's history only. |
| Numerical maps | Use sequential stops for ordered magnitude and diverging stops around a meaningful reference. The middle diverging stop aligns with that value, including for asymmetric limits. The renderer interpolates colors between stops and retains the original cells. Missing cells have a separate distinguishable key. |
| Regions and diagrams | Use a white canvas with dark text and connectors by default. For confirmed roles, use the scheme's object colors or select a small, distinguishable subset from its categorical table. Follow the palette's row notes and keep roles recognizable in grayscale with labels, shapes, or line styles. Circuits default to black on white and honor the supplied reference and explicit object colors. |

## Use the scheme in a task script

Both backends expose `list_color_schemes()`, `load_color_scheme(name)`, and `select_palette(scheme, role, count, palette)`. Discovery returns records with `id` and `display_name` sorted by ID. Add the skill's scripts directory to the MATLAB path or the Python import path. [MATLAB selector](../scripts/select_palette.m) · [Python helpers](../scripts/scientific_plotting.py)

```matlab
scheme = load_color_scheme(requested_name);
line_colors = select_palette(scheme, 'series', series_count);
```

```python
from scientific_plotting import list_color_schemes, load_color_scheme, select_palette

available = list_color_schemes()
scheme = load_color_scheme(requested_name)
line_colors = select_palette(scheme, "series", series_count)
```

Use `series` and `phase` for curves, `flat_categories` and `slice_categories` for discrete RGB tables, and `objects` with a palette name for region or diagram colors. Omit the count to get the full table, or supply a count to select that many leading rows. To select a whole named table, use `select_palette(scheme, role, [], palette_name)` in MATLAB or `select_palette(scheme, role, palette=palette_name)` in Python.

For slices, take the desired rows from the selected table and pass them as `categories.colors`. For flat maps, set `options.scheme_id` and pass one-based `categories.palette_indices` with an optional `categories.palette`. These row numbers start at one in both renderers, even though ordinary Python lists index from zero. Explicit `categories.colors` takes precedence. For numerical panels, `panel.colors` overrides the scheme's ramp.

## Add a scheme

Add one JSON file to the [color scheme directory](../assets/color-schemes/). Set its filename to its ID followed by `.json`. IDs begin with a lowercase letter and can include lowercase letters, digits, underscores, and hyphens. Use a distinct display name for easy selection. Both backends discover new files directly.

The required metadata is `id`, `display_name`, `author`, and `source_note` (a brief description of the scheme). Include only the colors the scheme supplies. RGB channels are finite numbers between 0 and 1. This complete synthetic example provides a curve palette.

```json
{
  "id": "synthetic_pair",
  "display_name": "Synthetic Pair",
  "author": "Example",
  "source_note": "Two colors for synthetic comparison curves.",
  "waveform_colors": [[0.1, 0.3, 0.6], [0.8, 0.4, 0.2]]
}
```

- **Direct tables.** Supply any of `waveform_colors`, `phase_trajectory_color` (one RGB row), or `categorical_colors` (a shared table for flat maps and slices). Optional `categorical_source_labels` align with the flat categorical rows.
- **Numerical ramps.** A scheme can consist solely of `sequential_colors` (at least two stops) or `diverging_colors` (an odd number of at least three stops). Either ramp can also accompany discrete palettes. Each ramp supports its own numerical role.
- **Named tables.** For multiple alternatives, store the RGB tables in `named_palettes` and list their IDs under the applicable `palette_groups` keys (`series`, `categories`, `objects`). Set `palette_defaults` only for roles with a default. A role can name one palette. For `series` and `phase`, an ordered list selects the first table large enough for the requested count. Without a count the first table is used. Object palettes are selected by name.
- **Scheme-specific instructions.** Put any paired-view assignment rule in `usage_note`. Use `palette_notes` to explain the purpose of a palette or the order of object colors. Keep the RGB values in their tables.

To verify a new file, list the directory through both backends, load the scheme by display name, and render synthetic data for each role it supplies. Check the exported colors against the definition and the behavior when a requested role or color count is unavailable.
