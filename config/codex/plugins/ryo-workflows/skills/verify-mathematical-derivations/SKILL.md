---
name: verify-mathematical-derivations
description: Derive or independently check equations in mathematical physics and applied mathematics, including assumptions, approximations, source conventions and agreement with code. Use for standalone questions or substantive derivations in manuscripts. Ordinary proofreading, typesetting and figure edits stay with their own workflows.
---

# Verify Mathematical Derivations

Give the result, the conditions under which it holds and enough of the calculation to reproduce or challenge it.
Work directly from a question, manuscript, paper or implementation. A standalone check needs no report, typesetting or PDF production.
General pure mathematics and formal proof development are outside this workflow.

## Establish the claim

- Identify the requested quantity or statement and its scope. Distinguish an identity, a limit, an approximation and a claim about a particular implementation.
- Locate the actual equation and definitions. Cite the source version and equation or page, Typst location or code function as appropriate. Check ambiguous transcriptions against the displayed formula.
- Separate given assumptions from conditions introduced during the calculation. Track domains, boundary or initial data, units and conventions that affect the answer.
  If a definition is missing, carry out the parts that can be settled and state which conclusion still depends on it.

## Derive and challenge

Start from definitions or governing equations. Show the steps that determine the sign, coefficient, validity or order of the result.
For an existing derivation, reconstruct the disputed step without relying on it, then compare the two paths and locate the first consequential discrepancy.
For a new derivation, check the result against an independent consequence where possible.

Choose checks that could expose the suspected error. A dimensional check can catch a missing scale while leaving a wrong dimensionless factor undetected.
Identify shared assumptions and intermediate results. If both paths rely on the same unverified identity, agreement leaves that identity open.
When a separate path is unavailable, report which individual steps were checked and where independent verification stops.

- For transformations, source comparisons, approximations or counterexamples, use [Analytical checks](references/analytical-checks.md).
- For numerical checks or comparisons with code, use [Numerical checks](references/numerical-checks.md). Combine the two when the implementation and derivation both matter.

## Report the evidence

Give a conclusion for each affected claim, with the decisive calculation or counterexample and any remaining gap.
Scale the detail to the request. Several conclusions can coexist for the same equation.

| Finding | What to establish |
| --- | --- |
| Analytically established | The steps imply the stated result under the given assumptions, at the stated order for an approximation. |
| Conditional | Identify the extra condition, where it enters and what can still be said without it. |
| Numerically consistent | Give the tested inputs, precision, residuals and acceptance criterion. Finite agreement alone leaves the general claim open. |
| Refuted | Show a contradiction or a counterexample satisfying the original hypotheses. Give the corrected relation when supported. |
| Unresolved | Identify the missing evidence or shared dependency and its effect on the conclusion. |

Distinguish a faulty argument from a false conclusion. Separate mathematical validity, correspondence with a cited source, implementation agreement and physical interpretation.
For example, an identity can be established while its attribution remains unverified.
If the question also asks whether a computed solution or estimate is accurate enough for a particular use, assess that result separately with [Validate Numerical Results](../validate-numerical-results/SKILL.md).

Keep reviews read-only. Preserve manuscripts, code and saved results. Checking a formula grants no authority to rerun a research simulation, regenerate estimates or install dependencies.
If a finding would change an existing scientific claim, show the original, evidence, proposed revision and change in meaning. Obtain the author's agreement before applying it.
When working within an approved report stage, return the evidence to that stage and preserve its approval boundary.
