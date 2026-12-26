---
name: review-scientific-claims
description: Critically assess how far evidence supports a scientific claim and which observations could distinguish competing explanations. Use for research ideas, individual claims, outlines, papers and interpretations of figures or tables across fields. Excludes tasks limited to proofreading, checking plotted values or verifying equations.
---

# Review Scientific Claims

Answer the research question as far as the evidence allows.
Start with the claim that matters most to the answer.
Work directly from the supplied material, even a single question.
Keep literature surveys, formal referee reports and full computational audits outside the review.

## Reconstruct the argument

- Locate the author's actual claim and preserve its target, conditions, comparison, quantifiers and degree of certainty.
  Distinguish an aim or conjecture from an asserted result.
  Where two readings change the verdict, give the consequences of each or ask the one question that resolves the ambiguity.
- Trace each consequential step from observation or theoretical consequence through interpretation to conclusion.
  Separate stated assumptions from those the inference requires.
  For a research idea, identify the prediction and what would count against it.
  Assess testability even when results are still pending.
- Cite the inspected evidence precisely enough to check it again, such as a source version and passage, figure panel, table row or saved condition and value.
  Distinguish what a paper reports from what you verified.
  Check a decisive premise against the relevant original source when needed and available.
  Identify shared samples, assumptions or intermediate results before treating agreement as independent support.

## Challenge the decisive step

Choose checks that could change the answer.

- **Comparison.** Match the quantity, baseline, units, normalization, sampling and conditions.
  Check whether the result depends on a selected subset, metric or time window.
  Compare the effect size with uncertainty for that same quantity and the resolution needed for the claim.
  If unresolved numerical accuracy or sampling uncertainty could change the conclusion, use [Validate Numerical Results](../validate-numerical-results/SKILL.md) on existing evidence only.
  A failure to detect a difference alone leaves equivalence open.
- **Scope.** Test a universal statement against exceptions within its stated domain.
  For a trend, judge whether exceptions change its direction, magnitude or relevance.
  Identify the argument needed to extend a finite observation to other populations, unmeasured conditions or a limit.
- **Cause or mechanism.** Ask what comparison isolates the proposed cause.
  Consider plausible confounding, reverse direction or another mechanism that predicts the same observation.
  Explain which features of the design rule these explanations in or out.
- **Assumptions.** Identify where a disputed premise enters and what survives without it.
  For a consequential mathematical step, use [Verify Mathematical Derivations](../verify-mathematical-derivations/SKILL.md) as needed.
  Assess the physical interpretation separately.

When a credible alternative would change the conclusion, state what each explanation predicts under the same conditions.
Look first for an existing contrast that separates them.
Otherwise propose the smallest useful check, specifying what to hold fixed, what to vary or measure, and which outcomes would favor each explanation or remain inconclusive.
If the available observations cannot discriminate, explain why.
Avoid inventing objections or asking for more data when the claim is already supported.
See [Claim examples](references/claim-examples.md) for cases where wording or a different prediction changes the assessment.

## Report what follows

Lead with the supported answer and prioritize findings by their effect on it.
For each material finding, connect the location and original claim to the decisive evidence, the inference and any remaining gap.
Assess parts of a compound claim separately, using only the distinctions that matter.
When an argument fails, check whether other evidence independently supports the same conclusion.

| Finding | What to show |
| --- | --- |
| Supported | Why the evidence warrants the stated scope and strength. Keep a justified assertion direct. |
| Conditional | The extra assumption or narrower range required, why it matters and what holds without it. |
| Insufficient evidence | Which step the inspected evidence cannot establish and what it still supports. |
| Refuted | A contradiction or counterexample meeting the original conditions. A failed argument alone leaves the conclusion open. |
| Unverified | Which source, definition or field-specific premise could not be checked and which judgment depends on it. |

Keep the review read-only.
Separate proposed checks from completed work and preserve manuscripts, code and data.
Review alone authorizes no new simulations, estimates or tests of statistical significance.
For a proposed change to a claim, show the original, evidence, suggested formulation and difference in meaning.
Leave adoption to the author and obtain agreement before applying a substantive change in any authorized revision.
For local prose suggestions in a Typst research report, follow the [report review instructions](../writing-typst-research-reports/SKILL.md#establish-the-task) and reuse this assessment.
Return findings to the current writing stage without advancing it.
