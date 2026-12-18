# Writing and Tables

## Questions, Answers, and Evidence

For a follow-up, read the preceding report's questions, established findings, unresolved issues, quantities and notation, and level of explanation, then identify the answer added here.
Inherit that context subject to the current request, the author's latest edits, and authoritative definitions.
Map each research question to the relevant established finding, additional result, conditional answer, and supporting figure or table.
Open each research theme with a concise statement of purpose or a question.
Use direct questions to mark turns in the argument.
Within a theme, a statement of what a figure compares suffices to introduce it.
Use the manuscript's question box or equivalent treatment when the user asks to make the questions prominent.

In a literature review, bring studies together around the phenomenon or mechanism they address.
Use common notation for comparable quantities and flag differences in definitions or conditions where they affect the comparison.
Check the correspondence against the original sources as described in [Theoretical Derivations and Source Conventions](#theoretical-derivations-and-source-conventions).

For a proposed comparison, connect the prior study's observations and conditions to what the new comparison holds fixed, varies, and measures.
For each comparison, connect the saved statistic definition, reference value, comparison objects and direction, condition range, and supporting evidence before phrasing the answer.
State the conditions under which the answer holds and distinguish observed trends from interpretation.
Compare like quantities and identify changes in method, reference, sampling, or conditions that limit a comparison.
Keep endpoint and zero-boundary decisions consistent with the supplied scientific contract rather than importing a rule from another experiment.

Carry the body's distinctions between observation, interpretation, and hypothesis into the conclusion.
State supported associations directly and qualify hypotheses.
Claim causation only when the evidence establishes it.
Name the conditions and exceptions that change the answer and say what remains unresolved.

In a literature review's outlook, explain what the findings leave open and why resolving it matters.
Close with the broader research theme and include an experimental plan only if requested.
In sections reporting original results or proposing research, retain the specific tests needed to evaluate the claims or meet the request.

### Statistics and Counterexamples

Read the definitions and condition-level saved values behind a claim, rather than inferring another statistic from a visually similar plot.
Keep RMSE, SD, and the mean's deviation from its specified reference distinct; use the corresponding saved results, reference definitions, and uncertainty definitions for claims about each.
A smaller SD or RMSE alone does not establish reduced bias or error cancellation as a mechanism.
An interval for one quantity is not evidence for a differently named quantity.
Check claims such as “all conditions,” “always,” or “larger/smaller” against the relevant directions, observation lengths, and other condition keys, including values that reverse the ordering.
Retain condition-level counterexamples in the verification evidence while focusing the body on overall trends, scientific meaning, and essential conditions and representative values.
During review, distinguish small local ranking reversals from exceptions that change the answer to the research question.
Judge the difference's magnitude and relevance to the conclusion from the saved results without applying a universal threshold. In new writing, state conclusion-changing exceptions briefly and scope overall trends to the supported range. A minor reversal can coexist with a trend described as “generally” or “tends to.”
When revising an existing claim, show the original and the relevant conditions and values, recommend a supported formulation, and explain how the strength or scope changes. Ask the author before applying the proposed qualifier, narrower range or exception, even when the saved values settle the comparison. Continue independent edits while the affected claim is pending.
Select qualifications by their relevance to the research question and effect on the claim, keeping necessary limitations close to that claim rather than listing generic unverified properties.
Omitting detail from the body does not remove saved values or verification evidence.
Use the conditions and trends established by the saved results to make a conditional answer specific. Apply the author-confirmation rule if that specificity changes an existing claim.

### Meaning and Size of a Comparison

Distinguish finite-lag reference quantities from their derivative limits; use the intended reference for each reported error.
Keep a theoretical quantity's invariance under rescaling or standardization separate from finite-sample estimator error and its observed changes.
Separate differences between methods at a given condition from changes within each method when a condition varies.
Keep numbers whose omission would obscure the population compared, the size of the effect, the scope of the conclusion, or how to reproduce the comparison.
These include thresholds that define groups and parameter values that give a condition its scientific meaning.
When the question asks how much a choice matters, give the magnitude and range supported by the saved values as well as the ordering, using representative values and essential conditions in the body.
State the denominator for a relative change and distinguish it from a difference between methods.
Exhaustive lists of condition-specific change rates and ranking reversals are not a default reporting format.
Include an isolated example value only if it helps establish or qualify the claim.
Refer to the figure when the trend suffices and list method-specific RMSE values when the argument needs them.
A small observed change alone proves neither equivalence nor absence of a statistically significant difference.
Use the existing inferential evidence for such claims; verifying arithmetic on saved values does not authorize recomputing estimators or confidence intervals.
Choose precision and wording that answer the research question without turning this report's change rates into universal thresholds.

Connect physical or statistical interpretations to the relevant saved results, verified analytical relations, or established model properties, comparing related figures where they clarify the finding.
Distinguish the observed trend, its interpretation, and a proposed mechanism, and limit any estimator guarantee to what the supporting evidence establishes.
For an error scan that decreases, levels off, and then increases, explain the balance of variability and mean deviation when the saved components and error definition support that interpretation.
Distinguish a low-error region or minimum among measured discrete settings from a generally optimal parameter or validated selection rule.

### Current User Edits and Material Selection

Use the latest user-edited text and request as the baseline for argument and tone.
Identify what each section, table, or figure contributes to a question and retain evidence needed for the comparison, rather than restoring material from an old plan.
Honor decisions to remove details, qualifications, analyses, or appendices; an older plan alone is no reason to restore them.
Distinguish omission from the manuscript, removal from Git tracking, and deletion of files; each has a different effect and authority requirement.
A request to untrack data leaves the actual files in place; physical deletion needs authorization for those targets.

## Theoretical Derivations and Source Conventions

For a borrowed claim, start with the exact version of the primary source and the relevant equation, table, or figure panel, alongside the manuscript's definitions.
Record the version in a Typst comment or existing provenance note when the printed citation and locator suffice or the author requests that placement.
Compare the definitions and write out the correspondence for indices, signs, numerator and denominator order, units, and normalization wherever they differ.
Track which physical quantity or sample each index denotes, including both members of an indexed pair, and check the mapping by substituting it into a defining expression.
Check the phase range and modulo convention when converting angles.
Use the same mapping in the derivation, prose, and [interpretation of cited figures](report-composition.md#captions-and-receiving-context).

Present the governing equation, conditions of validity, approximations, and consequences in that order.
Show the intermediate expressions for consequential substitutions and limits, including why a term becomes negligible when the conclusion depends on that step.
State assumptions shared by several consequences once and refer back to them where used.
When matching asymptotic coefficients, compare the leading terms in the same variable, normalization, and limit.
For example, for a positive normalized second moment `M` and its normalized RMS amplitude `R = sqrt(M)`, the negative logarithm satisfies `-ln R = -(1/2) ln M`.
A model amplitude matched to that RMS amplitude at leading order in the negative logarithm thus has half the second moment's decay coefficient.
Identify which statements are theoretical consequences, observations reported in the literature, model assumptions, or checks still to be made.

Detailed conditions the author omits from the prose can be kept in a Typst comment near the dependent equation or claim.
Keep the reader-facing statement within the supported conditional scope.
If the source, definition, condition, or evidence cannot be established, limit new writing to what can be verified. For an existing claim, leave the affected wording pending and show the author the gap, supported scope and proposed change before updating it. Continue independently supported work.
In a read-only review, give the location of the affected equation or claim, the supporting source or missing evidence, and the scope that can be supported.

## Prose and Notation

At a figure's first body reference, identify which quantities the figure compares and what varies.
Describe the visible feature or trend, then explain what it means for the research question as far as the evidence allows.
Leave the details needed to decode the display to the [caption](report-composition.md#captions-and-receiving-context).
For example, introduce the comparison with “Figure … compares RMSE across methods as τ varies.”
Follow with a supported observation, such as “The results show that RMSE generally decreases over the scanned range.”
Cite the supporting figure or table explicitly from the body and adapt the opening and paragraph structure to the argument.
Distinguish prior knowledge from what the new results establish.
Use equations and algorithms for definitions and procedures, tables and captions for shared conditions, and the body for comparisons and interpretations.

Introduce symbols in order of use and state what a key equation defines or computes and how it follows.
Pair signs, thresholds, and inequalities with prose identifying the quantities compared and the conditions under which each relation holds.
When the criterion changes with scale or averaging, distinguish the two conditions and explain why the difference matters.
Omit familiar background and literal paraphrases of definitions for readers who already know the basics.
Supply the background a novice audience needs to follow the argument.
For any audience, retain study-specific definitions, consequential intermediate steps, the justification for approximations, and physical implications that are hard to infer from the formula alone.
Refer explicitly to the existing equation, algorithm, table, or caption instead of repeating its definitions, steps, or common conditions.
Restate a condition or explain a formula in the body when it changes the comparison's meaning or supplies a non-obvious interpretive link.

Give each sentence one job and state the result, condition, or action directly.
Use negation where it expresses a distinction that matters to the claim.
Keep each essential condition where it is used and limit qualifications to cases that affect interpretation or reproduction.
State a common observation resolution when it defines a comparison, and specify discretization or estimator settings when they affect interpretation or are needed to reproduce a reported result.
Leave work history such as “we performed additional analysis” or “we reused existing results” out of the body when it does not change the meaning of the results.
While drafting explanatory lists, keep them visible to the reader unless the author chooses to omit them.
When the author changes a term, search the manuscript for the old form and check any remaining uses against the new terminology.
For Japanese section headings, prefer noun phrases that describe the section's content.

Use one sentence per source line for natural language that you touch, including body text, captions, explanatory lists, and TODOs written in prose.
Keep code, data, and equations in their appropriate syntax and layout.
In Japanese prose, make a display equation part of the sentence, for example by putting `量を` before the equation and `と定義する．` after it.
Omit a period at the end of the display when its sentence continues below it.
Follow the author's spacing around English terms and inline math in Japanese text.
Use Typst's nonbreaking space where a Japanese reference attaches to the preceding phrase (`〜で~#eqref(<eq:…>)の`), between a figure number and its panel (`#ref(<fig:…>)~(b)`), and in a source equation reference such as `式~(33)`.
Follow the surrounding text's spacing when a reference starts a sentence or occurs between English words.

Use mathematical notation for quantities and powers of ten where it improves reading.
Keep quantity definitions, symbols, and units consistent across prose, equations, axes, legends, and captions.
Follow the existing alignment of operators in multiline equations and the existing notation inside subscripts, as in `U_(n,"rms")`.
In Typst math, put a space between a symbol with a subscript or superscript and its parenthesized argument, as in `C_(X Y) (n, k)` or `p_n^f (z)`.
Use call syntax for Typst functions such as `sqrt(x)`.
Express set membership with `in`, as in `n in {0, 1, dots, N-1}`.
When changing an equation label, update the definition and every reference to it.
When observation duration is the question's axis, use time after confirming the saved-sample interval and count/index/endpoint convention; retain sample count when count itself is the question.
For coefficients in theoretical formulas, use suitable general symbols after checking the assumptions and statistical denominators; state the current sample size separately as an experimental condition.
Notation-only changes preserve numerical values and scientific meaning.
Check that prose names for methods explain the relevant distinction rather than exposing opaque internal identifiers or implying unwarranted exactness.

Keep reader-facing conditions and method distinctions visible.
Move commit hashes, run IDs, internal paths, and implementation identifiers that do not help the argument into comments or existing tracking records while preserving working lookups, assertions, and provenance links.
Use the existing recording mechanism rather than adding a visible reproducibility appendix by default.

## Conditions and Tables

Present fixed and scanned conditions and reference values where they best support interpretation: body, caption, or table.
Use a concise table when exact values, conditions, or definitions are needed for a decision or comparison, or when explicitly requested.
Do not automatically add a condition table or a detailed numerical companion to a figure.
Distinguish quantities with different roles, such as integration step and saved-sample interval, even when their numeric values coincide.
Choose row/column orientation, headings, and widths for the reader's comparison; transpose only when it improves reading at the inherited page and text size.
Shorten a crowded heading before shrinking the entire table.
Put symbols, meanings, and units where they can be found easily, using the caption for shared definitions when that avoids repeated cells.
Keep condition keys traceable to their saved values even when the visible labels are simplified.

For a true scan range, a “Range” heading with minimum–maximum and an emphasized reference value can be concise.
Identify discrete scans as discrete and show actual values or selections when needed to avoid implying nonexistent measured conditions or obscuring the comparison.
An exhaustive scan listing is not required by default.
Distinguish a selected baseline from the extrema and avoid implying that it was measured when it was only a reference.
Use readable numbers or short terms in cells, mathematical powers instead of raw `1e+05` notation, and existing document conventions for emphasis.
Explain empty cells when their meaning is ambiguous; do not invent a correspondence for an unmatched method.

Consolidate shared caption definitions and use an explicit cross-reference for details supplied elsewhere, keeping each table's identity and necessary interpretation clear.
