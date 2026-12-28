---
name: writing-typst-research-reports
description: Use when writing, revising, or reviewing Typst research reports, their scientific claims, prose, tables, captions, figure selection, or page composition; excludes application documents, slides, figure implementation, and portable-bundle maintenance.
---

# Write Typst Research Reports

Make the report's questions, evidence, and conditional answers easy to follow within its scientific and formatting contracts.
Use for new reports, authorized revisions, or requested reviews; ordinary proofreading in other document types is outside this skill.

## Establish the Task

- Read the request, applicable repository guidance, manuscript, inherited template, and relevant saved results before choosing changes.
  Distinguish established findings from additional results and identify the questions the report should answer.
- Follow the requested audience and level of detail.
  Otherwise infer readers' background from the manuscript, the author's latest edits, and preceding reports.
  In the absence of other cues, assume readers know the field's basics and can read its equations.
  Identify each section's purpose, especially where a report combines literature synthesis, original results, and research proposals.
- In writing, revision, and review, judge each explanation by its role in the argument, regardless of length.
  Leave obvious steps to the reader. Make clear what to notice, how it bears on the question, and which conditions and evidence support the interpretation.
  For Japanese reports, follow the author's [prose and notation](references/writing-and-tables.md#prose-and-notation) by default, subject to the audience, manuscript-specific instructions and the author's latest decisions.
  Use consistent notation throughout the report. Give the correspondence to the original papers’ symbols in footnotes at first use.
  Connect how a quantity is constructed to what it means physically or statistically.
- For new writing, draft within the scope supported by the evidence and distinguish findings from interpretations and proposals.
  When starting or resuming a report, section or chapter that needs its own outline, follow [Staged Drafting](references/writing-and-tables.md#staged-drafting) for the applicable stages, deliverables and approvals.
  Leave body prose to the author unless explicitly asked to draft it.
- A request for a specific task or an explicit combination of stages takes precedence over the default sequence. Stop at the requested boundary.
  Keep consultations in chat and handle ordinary revisions and proofreading directly.
  Approval to proceed does not authorize changes to existing scientific claims.
- In revision and review, check scientific accuracy, the reasoning from premises to interpretation, missing or redundant explanations, and style.
  Check definitions, signs, exceptions and the strength of claims. For example, can a denominator vanish? Does a result for one term hold for the total?
- In revision, carry out the requested changes and make minor corrections within scope. Preserve meaning and respect the [author's editing decisions](references/writing-and-tables.md#current-user-edits-and-material-selection).
  Even when the evidence is clear, obtain the author's agreement before strengthening or weakening a claim or changing its scope or scientific interpretation.
  Show the original, the relevant evidence, counterexample or gap, the recommended revision and how its meaning differs.
  Ask one consequential question at a time and continue independent edits while the claim is pending.
  Apply the agreed change consistently across the affected text, captions and conclusions.
- In review, leave sources and delivered outputs unchanged.
  Include purely stylistic differences as improvement suggestions even in an ordinary review. Separate them from scientific issues.
  Give the location, reason, evidence and suggested improvement for each finding. Omit categories with no findings.
  When proposing a local revision to report prose, put only the pasteable replacement in a `typst` code block unless the author requests another format.
  Preserve the latest manuscript's notation, labels, references, macros and comments.
  Put the location, explanation and evidence outside the block.
  If the proposal changes the claim, label it as awaiting author approval and explain the change before the block.
  For discussion or findings alone, omit the excerpt.
- Inherit the existing template and basic formatting. When the project provides `common/report.typ`, read it and reuse its helpers and libraries.
  Only for a new manuscript with no specified paper size, default to A4 portrait; margins, font sizes, figure counts, and page targets come from the document's requirements.
  Keep shared template settings at their source of truth; fitting content or stabilizing PDF bytes alone does not justify manuscript overrides of `set page/text/par/figure/document` or equivalent rules.
- Always set `placement: auto` on the enclosing `#figure` for every figure and table.
  Keep figures and tables at the top or bottom of a page, never between paragraphs of body text.
- Preserve saved values, conditions, units, reference definitions, comparison scope, and statistical meanings.
  A writing request alone does not authorize simulation, estimation, bootstrap, or confidence-interval generation.
  Resolve result-changing gaps in definitions or evidence before completing the affected claim; continue independently supported work.

## Read for the Changed Material

| Work | Reference |
| --- | --- |
| Framing the question, interpreting evidence, literature synthesis, conclusions, or outlook | [Questions, Answers, and Evidence](references/writing-and-tables.md#questions-answers-and-evidence) |
| Selecting material for the body or appendix, or reviewing cuts | [Current User Edits and Material Selection](references/writing-and-tables.md#current-user-edits-and-material-selection) |
| Conditions or tables | [Conditions and Tables](references/writing-and-tables.md#conditions-and-tables) |
| A requested critical assessment or a disputed inference that could change the answer to the research question | [Review Scientific Claims](../review-scientific-claims/SKILL.md) |
| Theoretical derivations or differences between source conventions | [Theoretical Derivations and Source Conventions](references/writing-and-tables.md#theoretical-derivations-and-source-conventions) |
| A nontrivial derivation or an independent check of an equation or its implementation | [Verify Mathematical Derivations](../verify-mathematical-derivations/SKILL.md) |
| A requested accuracy assessment or a result whose unresolved precision affects the answer | [Validate Numerical Results](../validate-numerical-results/SKILL.md) |
| Prose, equation formatting, notation, or reference spacing | [Prose and Notation](references/writing-and-tables.md#prose-and-notation) |
| Figure selection, cited figures or display requirements | [Figure Selection and Display Requirements](references/report-composition.md#figure-selection-and-display-requirements) |
| Captions, placement or page breaks | [Captions and Receiving Context](references/report-composition.md#captions-and-receiving-context) or [Page Composition](references/report-composition.md#page-composition) |

Read the relevant sections and combine them when a change crosses these concerns.
The composition reference explains cooperation with the numerical figure and schematic skills when a figure needs creating or changing, and with `export-editable-typst-figures` when portability is requested.
Existing figures used as-is need neither workflow; reading a technical reference does not activate another skill's entire procedure.

## Verify and Report

Validate affected sources and rendered outputs using [Report Validation](references/report-composition.md#report-validation) before replacing successful deliverables.
Report the changes or review findings, supporting evidence, checks actually performed, and concrete gaps. Identify any claim pending author confirmation and keep it out of the verified findings.
Separate missing tools, packages, or fonts from manuscript errors, and preserve existing successful artifacts on failure.
The skill supplies no additional authority for environment installation, distribution, or Git operations.
