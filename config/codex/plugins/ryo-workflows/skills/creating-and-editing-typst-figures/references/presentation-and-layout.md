# Presentation and Layout

Read only the sections for the changed features, and use [Stage, Verify, and Update](data-and-verification.md#stage-verify-and-update) before updating affected outputs.
Use the design defaults below for new figures and full redesigns.
For partial edits, change only the requested features and preserve unrelated visual meanings.
For review, report evidence and limitations only.
For extraction or relocation alone, reproduce the original appearance.
Explicit user choices and publication requirements take precedence.
Choose dimensions, panel count, palette, fonts, and stroke widths for the destination; no report-specific page format or arrangement is mandatory.
Code blocks are independent explanatory fragments, not a shared template or mandatory bundle interface.
Adapt them to the existing renderer; package-specific APIs are examples for the named version.

## Figure Information and Caption Ingredients

Keep visible figure information focused on axis symbols, units, ticks, short legends, and panel letters.
Keep titles, long condition descriptions, detailed method/quantity explanations, and reproducibility IDs out of the drawing.
Retain internal IDs and provenance in source, comments, or provenance records, separate from reader-facing information.

The figure's `.typ` retains referenceable parameters, quantity definitions/units, conditions, and series mappings needed to write a caption, rather than finished caption text.
Reuse the existing authoritative data, condition, and series definitions: expose or reference them through the figure's existing interface, without hand-copying values or maintaining a second active mapping.
Adapt exported values, functions, compiler metadata, or source references to the existing figure; do not require a new variable name, schema, or migration.
The data flow is existing data/condition definitions → drawing and referenceable parameter information → a contextual caption composed by the receiving report.
Standalone figures also retain access to these ingredients; do not restore explanatory prose inside the drawing to make them self-contained.
If quantities, units, or conditions are unknown, report the missing information rather than filling it in by inference.

## Appearance and Series

Keep figure-specific dimensions, fonts, strokes, colors, and notation easy to edit in ordinary source; judge readability at the receiving size.
Use [Inputs and Baselines](data-and-verification.md#inputs-and-baselines) to preserve the scientific inputs while changing appearance.
Bind color, shape, and line style to meaningful series identifiers or display roles, so reordering records keeps their meanings.
Consult prior publications or accepted figures from the same study and carry forward colors and shapes for the same series across comparisons.
Distinguish a method from another quantity that happens to use the same algorithm.
For new comparisons, use lightness contrast and distinct shapes so readers can follow series in grayscale.
Distinguish categories such as methods from ordered quantities such as time or parameter values when choosing visual channels.
For ordered quantities, use an appropriate colormap such as plasma, with a consistent value-to-color mapping and domain across compared figures.
Show the mapping with a short legend or colorbar; identify what each visual channel encodes and keep it consistent across curves, markers, annotations, and legends.
Verify sign, component-to-column correspondence, and units before renaming quantities.
Align legend line and marker centers, matching actual series colors, line styles, and symbols; use marker-only legend samples for point-only series.
Use short, meaningful method names and retain their definitions as caption ingredients.
Set readable text and marker sizes at publication scale first, then size the plot around point density, ticks, legends, and insets.
Prefer unused space inside the plot for the legend, wrapping entries or moving the legend to another panel or outside if it covers points, lines, or error bars.
Remove redundant headings and grid lines while retaining guides needed to judge the result, especially a zero line for signed differences.

Leave hollow interiors transparent so backgrounds and overlapping data remain visible.
Unless size encodes data, match the area enclosed by the outer edge of each marker, including its stroke, across shapes, main plots, insets, and legends.
Check apparent weight across shapes and fills at publication size.
When sizes vary unintentionally, start with the larger readable sample and adjust spacing or plot width before shrinking symbols.

Choose curves, points, or tables according to the comparison readers need to make.
Use contours primarily for spatial/field visualization; do not mechanically convert condition or method comparisons to contour plots.
Base connections on data provenance and the meaning of the horizontal axis.
For parameter studies comparing conditions from distinct calculations or experiments, use points without connecting lines by default, even when parameter values are ordered or the points form a smooth curve.
Time series or energy spectra from the same calculation or experiment may be connected along the horizontal axis within their own series.
Sharing a CSV, file, execution process, or batch does not establish that provenance.
Treat theoretical/model curves, reference lines, and error bars separately from lines connecting condition points.
If provenance is unknown, consult existing inputs and definitions; if unresolved, retain point display and report the gap rather than assume a shared calculation or experiment.
A connection or interpolation must not imply unsupported intermediate conditions.
For overlays or merged panels, reconcile every expected condition tuple, series, point, and interval endpoint against the inputs, including repeated displays.
A total count alone can hide a missing condition offset by a duplicate.
Check marker and error-bar collisions at unshifted positions for each condition in each panel and inset.
Leave sparse groups unshifted.
At receiving size, use the smallest separation that makes the series distinguishable and keeps each condition visually grouped.
If full separation would split a group, allow slight overlap only while the markers, intervals and differences needed for comparison remain readable.
Keep series order consistent across a dense sweep.
Move each point and its error bar together, storing the display offset separately from the original coordinate and applying it only once.

### Existing or Requested Default Emphasis

For existing or explicitly requested emphasis, verify all specified keys and multiplicities against the stored conditions.

For a new or fully redesigned parameter sweep, look up the value of the swept parameter held fixed when other parameters vary.
Use the experiment specification, settings, or authoritative text.
If this default is unknown, preserve any existing encoding and do not infer a highlight.
This sweep convention does not extend to other plots such as spectra or to unrelated edits.

For a known default, fill only matching points in the series color and outline all points in their series color.
Match the stored value of the swept parameter before conversion, logarithms, or offsets, using equality or tolerance appropriate to storage.
Apply the test to every series in every panel and inset, even when other fixed conditions differ from their defaults.
If the displayed sweep excludes the known default, record the expected absence and leave every marker hollow.
Never substitute the nearest point.

When the sweep default is known, reserve fill for it and distinguish direction independently by shape, color, or a short annotation beside the points.
Avoid redundant black outlines, vertical lines, or bands for the default while retaining lines and bands with independent physical meaning.
For a known sweep default, use one hollow sample with a transparent interior per series in the legend.
When fill marks a default, supply the fill meaning and default value as caption ingredients.
For standalone use, include a compact key for the fill and value when needed to interpret the figure independently.

## Display Quantities and Axes

Before changing a displayed quantity, confirm its formula, units, storage convention, and applicable series from observed inputs/settings.
Choose the displayed quantity for the research question: use observation time when duration is the comparison axis, and retain sample count when count itself is the question.
For sample-count to time conversion, check the actual integration step, saved-sample interval, index origin, and start/end inclusion convention.
For example, elapsed span can be `(last_index - first_index) * saved_interval`; use this only when the saved indexing convention establishes it.
Do not infer elapsed time from sample counts without knowing the convention, or normalize already nondimensional coordinates again.
Distinguish notation-only changes from unit, coordinate, or scale conversions.
Use mathematical notation for variables by default, and powers of ten rather than forms such as `1e+05`; display `10^0` as `1`.
Notation-only changes preserve numerical positions, scientific meaning, and scale.
Changing a label alone is not a conversion.
Apply the confirmed transformation exactly once to coordinates, error bounds, theory, ticks/labels, limits, and annotations that represent the target quantity and exist in the figure.
Preserve other quantities; update affected condition information in caption ingredients only when it expresses that quantity.

In a report, omit repeated y-axis units when the text, equations, or caption identify them unambiguously.
Retain signs and normalization denominators that define the plotted quantity.
Show necessary units for ambiguous or standalone views, including a shared output used both ways.
Omitting a unit changes only the label, leaving stored data, unit definitions, ticks, and coordinates intact.

This linear y-axis example assumes stored lengths have been confirmed to be millimetres and displays metres.
It does not change x coordinates, stored conditions, or raw data; the plotting API must receive the derived coordinates and corresponding unit label.

```typst
#let to-display(y) = y / 1000
#let raw-y = (1000, 2000)
#let display-y = raw-y.map(to-display)
#let y-ticks = raw-y.map(y => (to-display(y), [#to-display(y)]))
#let y-limits = (0, 3000).map(to-display)
```

For nonlinear conversion, transform the applicable error endpoints rather than assuming a symmetric error remains symmetric.
For log axes, distinguish package-managed scaling from manually logged coordinates; do not apply both.
Check finite coordinates and positive log inputs.
Where offsets exist, use quantity conversion, then log coordinates if applicable, then presentation offsets; offsets do not redefine scientific values or theory.
Pair numeric tick positions with labels without changing the scale to obtain a preferred label, such as `1` instead of `10^0`.
For linear RMSE axes, start at zero by default; explain the purpose and range of a magnified view when a different lower bound is needed.
Choose a linear axis when the comparison concerns absolute differences, and consider a log axis when ratios or variation across orders of magnitude are the focus.
Keep zero out of logarithmic axes.
If required points or error intervals include zero or negative values, choose a representation that retains them rather than omitting them to use a log axis.

### Package-Specific Tick Fonts

Text, math, and generated ticks may follow different rendering paths.
For Lilaq 0.6.0, the following applies a text-font wrapper to tick labels; choose installed destination fonts and retain needed language fallbacks.
It changes text-content ticks; automatically formatted math ticks may also need an equation font rule, and an already matching font produces no visible change.
This fragment was checked with Typst 0.15.1 and Lilaq 0.6.0; recheck APIs in a different environment.

```typst
#import "@preview/lilaq:0.6.0" as lq
#show: lq.show_(lq.tick-label, it => text(font: "New Computer Modern Math")[#it])
```

## Composition and Standalone Information

Preserve existing data/condition selection and share rendering logic between full and standalone outputs; let callers control dimensions and visibility.
Check whether the existing panels answer the question at publication size before rearranging them or adding a separate panel to reveal an obscured difference.
Respect the requested arrangement.
For multi-panel plots, use only the panel identifier, such as `(a)`, as the panel heading by default; keep direction and condition explanations in report captions.
Place it outside the plotting frame, above the y-axis tick labels and to the left of the y-axis, rather than centered above or inside the frame.
Adapt the horizontal offset and top spacing to the actual tick-label widths, font size, and receiving dimensions; a fixed offset from one figure is not a universal value.
Keep placement consistent across panels and leave enough outer space to avoid clipping or collisions with axis labels, legends, and neighbouring panels.
Respect the caller's paper, margins, and body settings; figure code must not change manuscript-wide settings.
Resolve fit through placement or panel splitting, without casually enlarging paper, shrinking margins, or scaling down the entire composition.
Keep explanatory prose in captions rather than adding it to the drawing to solve layout problems.
Suppress repeated labels only when the composition still identifies quantities, units, and series, with conditions available as caption ingredients.
Restore independently necessary axis/legend information for standalone outputs while keeping explanations in caption ingredients.
Different centers/ranges can require numerical tick labels even when numeric widths match.
Omitting a panel from one composition does not remove its data or existing standalone output unless that removal is requested.

To compare difference magnitudes along equivalent linear axes, match both numeric spans and physical frame lengths along that axis.
Limits may differ between panels, but consider common limits for direct comparison of absolute levels or zero positions.
Keep numerical ticks wherever scales differ.
Frame alignment alone retains numeric ranges; check actual frame edges because tick-label widths can shift them inside outer boxes.
For requested equal numeric widths on linear axes, find each needed interval including existing error bounds/theory and padding, use `D = max(high_i-low_i)`, and expand around each own center `c_i = (high_i+low_i)/2` to `[c_i-D/2, c_i+D/2]`.
This does not require common endpoints or zero symmetry, and the additive rule does not apply unconditionally to log axes.
Reject empty/non-finite intervals; finite constant series need positive finite padding appropriate to their scale.

Comparison bands and layer order apply only when those elements exist or are requested.
If a band represents another panel's interval, use that final interval consistently and keep it visible without obscuring the data.
Choose stacking to preserve the intended comparison: backgrounds behind data or markers over error bars/theory are examples, not fixed z-index requirements.
When splitting layers, reuse the same precomputed values rather than changing counts or aggregating twice.

### Overlay and Insets

Consider reducing separate panels to an overlay when the axes have the same meaning and units and the scales are comparable.
Choose panel count, axis scale, and legend placement together at the receiving size.
For example, overlay several methods' RMSE on a linear axis to compare absolute differences, or on a log axis to compare ratios across a wide range of positive values; retain separate panels when the overlay obscures the comparison.
Use line style, width, opacity, color, and symbols to preserve discrimination; split panels when overlays become crowded at publication size.
Do not drop series, conditions, data points, or error ranges to achieve a compact composition.

Distinguish three inset purposes:

- **Magnification of the same quantity:** tint the target region to match the entire inset background and omit a redundant frame.
  Match the marked bounds to the inset limits and keep main-plot data visible.
- **Values beyond the main y range:** mark the x interval with a bracket and flag individual off-scale points separately, for example with arrows.
  Show their actual values and interval endpoints in the inset, retaining the neighboring conditions on both sides and series needed for comparison.
- **A different quantity:** use axes for the specified quantity and retain its definition, conditions, and relation to the main plot as caption ingredients.
  Do not automatically draw a magnification-region frame for an unrelated quantity.

Omit labels/annotations clearly redundant with the parent panel, retaining necessary axis symbols and units.
Keep insets compact without making the figure unnecessarily tall, and keep explanatory sentences out of them.

## Panel Selection and Batch Export

Apply interface checks when adding or changing panel selection or batch export; ordinary presentation maintenance only regenerates affected delivered panels.
Keep one authoritative condition definition in its existing location, including external bundled files, and use it for full rendering, selected rendering, and the exporter.
Preserve existing selectors, ordering, filenames, and unselected compilation behavior unless changing them is requested; report any changed mapping.
Each selected output retains its data, normalization, necessary axis/legend information, and access to caption ingredients under the requested presentation changes.

For a new interface, `--input panel=1` with array-order one-based selectors is one possible design, not a migration requirement.
The following illustrates deriving a compiler-exposed map from one condition list; labels and filenames are illustrative, not required schema keys.
Real records retain their scientific conditions and references, and may be loaded from a bundled external file instead.

```typst
#let conditions = (
  (label: [A], filename: "panel-a.pdf"),
  (label: [B], filename: "panel-b.pdf"),
)
#let panel-export-map = conditions.enumerate().map(((i, condition)) => (
  selector: i + 1, condition: condition,
))
#metadata(panel-export-map) <panel-export-map>
```

An exporter may read compiler metadata using the environment's supported extraction API or read the same external condition source directly.
Do not parse source text or hand-maintain a second active condition list; recorded provenance mappings are identified snapshots.
Use meaningful, unique filenames consistent with the bundle's convention and document selector meanings, output location, commands, and overwrite behavior.
Validate selections against the actual interface; for one-based single-integer selection, reject zero, out-of-range values, and lists.
Named or other existing selectors keep their own validation rules.

Provide a batch exporter when batch export is requested, reusing an existing one where suitable.
Resolve figure and output paths independently of the caller's working directory, quote paths, and stop on compilation failure.
An executable POSIX `export-panels.sh` with `set -eu` and an optional output directory is an example, not a prerequisite for single-panel export.

## Feature-Specific Verification

For packaging alone, check fidelity to the original appearance rather than enforcing presentation improvements.
For read-only review, use the requested checks to report findings and gaps without updating outputs or attempting repairs.
For new figures and authorized edits, compile and inspect every affected output at its receiving size under the [Data and Verification](data-and-verification.md) contract.
For revisions, compare selected points, condition tuples, and error endpoints with the identified baseline; for new figures, use the input definitions and expected coverage.
Do not invent an old rendering as a fidelity baseline for a new figure.
Verify standalone output and document inclusion separately when affected; rasterize the necessary outputs and inspect them at publication size.
Apply only the rows for features that exist and are affected; a font-only edit does not require conversion, CSV reconstruction, upstream calculations, or selector-interface tests.

Check numerical fidelity and visual discrimination separately.
Where relevant, check whether readers can distinguish signed differences from zero and resolve the spread around each point at publication size.
Compare rendered endpoint separation with stroke width and marker occlusion.
Report any unresolved intervals even when both coordinates are correct.
If the required comparison remains unreadable, keep the affected output incomplete under [Failure and Scope](data-and-verification.md#failure-and-scope).

| Changed feature | Additional checks |
| --- | --- |
| Panel identifiers | Identifiers only; above the y-axis tick labels outside the frame, consistent across panels, with no clipping or collisions at receiving size; explicit user/publication placement takes precedence |
| Fonts, labels, or appearance | Applicable text/math/ticks, powers of ten with `10^0` shown as `1` at unchanged positions, page count, clipping, and readability; preserve required language fallbacks |
| Series, legends, or markers | Ordered color domain/value mapping consistent across compared figures and matching legend/colorbar; series colors, shapes, line styles and legend centers agree independently of default fill; grayscale discrimination, apparent size including outlines, transparent interiors over backgrounds and data, no legend occlusion |
| Connections between data points | Provenance and horizontal-axis meaning support the point/line choice under [Appearance and Series](#appearance-and-series); point-only legend samples match; necessary theoretical/model curves, reference lines, and error bars retained independently of data-point connections |
| Caption ingredients or visible information | Exact quantities/units/parameters/conditions/series meanings obtainable from the figure's existing definitions, sufficient for a report-side caption without duplicated values/mappings; omitted y units unambiguous in context, defining signs and denominators intact, necessary standalone units visible, no explanatory prose or internal IDs in the drawing |
| Equivalent display quantity or axis scale | Confirmed formula/units and target scope; numerical correspondence of affected coordinates, error bounds, existing theory, ticks, limits, and annotations; unchanged other quantities; no double conversion |
| Default emphasis | Stored key and expected multiplicity per series, panel, and inset; for new or redesigned sweeps, only matches filled across directions, all hollow if the known default is outside the sweep, no guessed emphasis if unknown; any fill key distinct from series samples |
| Ranges, bands, or overlays | Numeric limits, spans and measured frame dimensions, required content/padding, band-to-interval correspondence and visibility, intended overlap order; comparable quantities/units/scales, distinguishable styles/widths/opacities, each expected condition tuple and series retains every point and error endpoint, with no missing/duplicate substitution |
| Horizontal offsets | Unshifted values preserved, offsets applied once only where needed, each point and both endpoints aligned. At receiving size verify condition grouping and series identification in each view under [Appearance and Series](#appearance-and-series) |
| Insets | Zoom bounds and tint match the marked region without hiding data; for extended y ranges, check the x interval separately from each off-scale point and its actual value and endpoints; distinct axes and caption ingredients for other quantities, necessary symbols and units retained |
| Composition or standalone visibility | Requested arrangement and frame alignment, independent axis/legend information and caption ingredients, caller's paper/margins/body settings respected, fit and readability at intended size |
| Selection or batch-export interface | Valid/invalid selectors under the existing contract, exact selector-condition-filename correspondence, unique filenames, preserved full output; for batch changes, every expected panel and relocation/from-outside invocation with spaced output paths |

If formula/units/conditions are unknown, report the gap and stop the dependent change rather than guess.
Invalid coordinates, missing required defaults, unintended clipping, and missing standalone information fail the affected check.
For authorized changes, repair the failure and rerun the affected check.
Separate missing-font/compiler effects from intended presentation changes, and do not install dependencies without authorization.
For partial failure or unverified outputs, preserve delivery and success records as required by [Stage, Verify, and Update](data-and-verification.md#stage-verify-and-update).
Keep verification candidates and diagnostics outside delivery as specified by the shared update procedure.
