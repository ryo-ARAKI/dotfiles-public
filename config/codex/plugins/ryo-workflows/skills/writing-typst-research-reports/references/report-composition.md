# Report Composition

## Figure Selection and Display Requirements

During [staged drafting](writing-and-tables.md#staged-drafting), show existing figures in the candidate PDF when useful for selection and label proposals clearly.
Explain what each candidate adds and when text or a table would suffice.
Wait for adoption before producing or revising a figure. Then follow the [figure workflow](#cooperation-with-figure-creation-and-packaging), including any required choice of schematic composition.

Assign each figure, table, and section a research question and a comparison role that the other material does not already provide.
Use figures for trends and method comparisons; consult [Conditions and Tables](writing-and-tables.md#conditions-and-tables) when deciding whether exact values or definitions need a table.
Cite retained figures from the body in an order the reader can follow, explaining their contribution and supported conditional answer.
Combine or omit redundant displays when the question remains answered, respecting the latest user edits and prior decisions to remove analyses.
Omission from the body does not by itself justify moving a figure to an appendix.
Give an appendix figure its own supporting role and check for redundant panels already shown in the body.
When a brief textual statement supplies the needed information, do not add a figure.
Omitting a display from the report does not authorize untracking or deleting its source, data, or standalone output.

Before requesting a figure change, identify the required conditions, series and their provenance, displayed points, horizontal-axis meaning, quantity symbols and units, comparison directions, reference values, ranges, interval endpoints, receiving dimensions, and formats from the existing inputs.
Choose a representation and panel grouping for the comparison and readability, without fixing the number of figures or panels from a previous report.
Judge information density at the receiving dimensions; split crowded overlays or panels while retaining required conditions, series, and readable labels.
Discrete condition comparisons do not automatically describe a continuous field suitable for contours or interpolation.
Keep negative values, zero, small differences, and required endpoints visible where the comparison depends on them.
A shorter report or aligned layout does not justify changing scientific quantities, selection, aggregation, or normalization.

## Cooperation with Figure Creation and Packaging

For existing figures used as-is, include and explain them using their current outputs and definitions.
Validate the body, caption, and receiving size without starting extraction, redistribution, or relocation checks.

When a numerical figure needs creation or revision, use [Create and Edit Typst Figures](../../creating-and-editing-typst-figures/SKILL.md) with the question and display requirements above.
For hierarchy, process, flow, set, or image-composite schematics, use [Create and Edit Typst Schematics](../../creating-and-editing-typst-schematics/SKILL.md) with the required elements, relationships and directions, qualitative or measured meaning, and receiving conditions.
For a new schematic, present 2–3 distinct PNG compositions with a recommendation, ask for adoption, then finish editable Typst and verify the receiving layout. Use Schemock JSON when direct browser editing is requested or an existing editable JSON is carried forward. Apply a local figure correction within its requested scope and keep a review read-only. Report arguments, contextual captions, and page composition remain here.
For mixed figures, use numerical checks for measured portions and schematic checks for relationships and layout.
Use the existing manuscript and plotting code; a portable bundle is not a prerequisite.
Receive the verified affected outputs, condition/point coverage evidence, identities, limitations, and caption ingredients referenceable through existing quantity, condition, and series definitions, then check their integration into the report.
Use [Presentation and Layout](../../creating-and-editing-typst-figures/references/presentation-and-layout.md) for drawing and exports, including connection choices in [Appearance and Series](../../creating-and-editing-typst-figures/references/presentation-and-layout.md#appearance-and-series).
[Data and Verification](../../creating-and-editing-typst-figures/references/data-and-verification.md) owns input preservation and output updates.
Read only relevant sections; reference reading does not activate the other skill's entire workflow.
If guidance or a definition is unavailable, identify the dependent operation and continue independent report work.

Use [Export Editable Typst Figures](../../export-editable-typst-figures/SKILL.md) only when creating or maintaining a portable set of source, data, settings, and helpers is requested.
Its [Data and Provenance](../../export-editable-typst-figures/references/data-and-provenance.md) owns extraction, dependencies, provenance, relocation, and recipient integration.
Report PDF validation, figure-output validation, and portability/integration checks are separate claims scoped to the affected artifacts.

## Captions and Receiving Context

Compose contextual captions from the figure's authoritative quantity, unit, condition, and series definitions, using its referenceable ingredients rather than a second hand-maintained mapping.
For a cited figure, trace the original figure number, panel or inset, the actual excerpt, its caption in the report, and the claim it supports in the body.
Check that the excerpt shows the cited evidence and include its source credit and locator.
When the original notation differs, make the [conversion](writing-and-tables.md#theoretical-derivations-and-source-conventions) visible in the body or caption so readers can map the plotted quantities to the report's definitions.

Check the caption against the displayed axes and each plotted statistic or event against its definition, including the defining equation where applicable.
Check that readers can see the evidence for each observation attributed to the displayed panels.
If identifying a period or condition requires other evidence, cite the relevant source passage or data separately.
When a numerical claim relies on another part of the original work and the plot alone cannot establish the value, give the citation and the table, section, or other precise locator in a footnote or parentheses beside the claim.
For example, “指数成長期はおよそ 0.2 ≤ τ ≤ 2.9 である（Ge らの Table 2）．”
A source comment alone leaves readers unable to check those bounds.
If that evidence is unavailable, limit new text to what readers can verify from the panels. For an existing claim, identify the unsupported part and show the original and proposed wording, with the change in scope, for the author to confirm before updating the caption or body.
A missing condition alone does not require adding or redrawing a figure.

Use the caption to supply what the axes, labels, and legend leave unclear about quantities, conditions, panel rows and columns, identifiers, insets, or series.
Keep necessary legend keys and match their samples to the plotted markers and lines.
Move long explanations and redundant drawing titles out of the plot and keep their useful content in the body or caption.
Avoid repeating unchanged defaults or series counts in each caption.
List tick values, colors, or individual times only when needed to decode the display or support the [comparison or interpretation in the body](writing-and-tables.md#prose-and-notation).

State shared conditions and definitions needed for comparison or interpretation once in the report.
Refer to the relevant passage, equation, settings table, or earlier caption and identify any changed conditions.
Check whether the normalization denominator matters to the claim.
For example, a constant positive divisor leaves the slope of log energy against time unchanged but affects absolute levels.
A time-dependent divisor can change the slope itself.

Retain the independently necessary quantities, units, and series information in standalone outputs when report captions permit shorter report labels.
Use existing caller settings or wrappers to distinguish report and standalone display without imposing a new API.
If those displays cannot be separated within scope, resolve the affected output requirement before removing standalone information.
Apply paper and placement rules to the manuscript while preserving the dimensions and export conventions of standalone figures and panels.

## Page Composition

Let body text and display equations follow the template's natural page flow.
An equation and its following predicate may fall on different pages.
Keep equation introductions and predicates in normal flow without adding `#block(breakable: false)`, `#block(sticky: true)`, or equivalent page-break suppression to bind them to a display.
Preserve consistent prose and fraction notation when a few lines flow onto the next page.
Keep short references together within lines using the [reference spacing in Prose and Notation](writing-and-tables.md#prose-and-notation).
Keep short question boxes together with their headings and let the bibliography follow the template's normal page flow.

Always use `placement: auto` for figures and tables so they appear only at the top or bottom of a page.
If a table precedes its definitions or a figure is too far from its introduction, move the `#figure` call in the source or revise the surrounding explanation.
Never remove or override `placement: auto` to adjust reading order, page breaks, or whitespace.

Judge existing deliberate section breaks in context; added forced page breaks are not a report-shortening strategy.
To reduce whitespace, inspect figure height, unbreakable groups, table width, caption length, float behavior, and the order and amount of explanation together.
Revise grouping, split an oversized figure or table, or simplify repeated explanations while preserving evidence and readable text at the receiving size.
Removing a page break or setting placement to `auto` alone does not establish that the page is well composed.
Keep the inherited page and text settings while resolving the content and layout that produce the gap.

## Report Validation

For each [drafting stage](writing-and-tables.md#staged-drafting), render the current manuscript and inspect the affected pages before presenting the candidate PDF.
Check the content expected at that stage. For example, verify the hierarchy and visibility of the outline without filling in future prose.
Keep the checked preview available to the author separately from the last successful final PDF.
If a required check fails, report the gap and keep the stage open. At the prose stage, verify the entire report before delivering the final PDF.

Capture the relevant source/input identities and existing successful outputs before editing; use the existing specification or index instead of imposing a new schema.
Compile candidate PDFs to a temporary location so compilation or inspection failure leaves successful PDFs and their records intact.
Use the project's normal Typst command and dependencies; verify relative imports and references rather than bypassing missing files with absolute paths or source-repository symlinks.
On failure, locate the missing definition, evidence, asset, or dependency, or the incorrect value, reference, or rendered output that needs repair.
Distinguish unavailable templates, packages, or fonts from manuscript formatting errors when reporting the affected check.
Keep the affected check incomplete until the issue is resolved.
Continue independent work and preserve the jointly affected successful artifacts and records if one required output fails.
After a change to a final loaded input or metadata, rerun affected checks before updating successful identities; reuse unaffected evidence when its inputs, target tree, and material environment assumptions remain unchanged.

Check meaning as well as compilation: question/answer support, saved numbers and conditions, consistent quantity symbols and definitions across body/equations/axes/legends/captions, units, statistic names and scope, comparison direction, coverage, and body/caption/panel references.
Trace quantitative claims to the saved results or original sources and check that readers can locate supporting values taken from outside the cited panels.
Follow cross-references in the rendered report to confirm that readers can recover the definitions and conditions needed to interpret or reproduce the comparison.
Distinguish notation-only changes from coordinate conversions; confirm conversion conventions and affected coordinates through [Display Quantities and Axes](../../creating-and-editing-typst-figures/references/presentation-and-layout.md#display-quantities-and-axes).
Keep any claim pending author confirmation visible in the verification report and identify the unresolved evidence or decision.
For presentation-only changes, compare scientific input bytes before and after and reconcile displayed values and selections with the saved source; hashes alone do not establish numerical correctness.
Check page count and dimensions with `pdfinfo`, extract text with `pdftotext` to check for omissions and confirm that equation references, figure references, and citations resolve, and render with `pdftoppm` or equivalent for visual inspection.
Inspect at the intended reading size for text and tick legibility, legend correspondence, clipping, excessive whitespace, and missing content.
Check that every figure and table uses `placement: auto` in the source and appears at the top or bottom of a page in the rendered PDF.
Check that figure numbers and their panel identifiers stay on the same line and that rendered arguments sit outside subscripts and superscripts.
Check that equation numbers clear the formulas and that question boxes stay with their headings.
Confirm required points, interval bounds, and zero lines in the rendered figure as well as the selected records.
When placement changes can propagate to later pages, inspect every page; a successful compile or a first-page preview does not cover that effect.
Validate affected standalone outputs through the figure workflow when figure changes affect them, keeping their labels and scientific information intact.
Update only authorized deliverables after the relevant checks pass, and report unperformed checks and environment limitations explicitly.
