---
name: validate-numerical-results
description: Use when assessing whether a numerical solution or a statistic estimated from simulation, experimental or observational data is reliable enough for a specific use. Covers resolution, convergence, balances, estimator bias and sampling uncertainty. Excludes tasks limited to verifying equations, checking plotted values, proofreading or interpreting an established result.
---

# Validate Numerical Results

Lead with which quantities can be used, under what conditions and to what precision.
Work directly from a question, saved results, code or a manuscript. A plot or summary alone may support only part of the answer.

## Define the decision

- Identify the quantity, units, normalization, conditions and reference. For a comparison, define the contrast, its direction and the denominator of any relative change.
- Separate uses such as reporting a saved value, resolving a sign, ranking methods, quantifying a difference and estimating a limit.
  For each, identify the error or uncertainty that would change the decision. Use a stated tolerance or justify it from the intended use.
  If the required precision is unclear, give the supported range or conditional answers. Ask only if the missing choice changes the conclusion.
- Trace the decisive values to their source, such as a run, condition key and column, the input and code version, and the selection or aggregation that produced them.
  Check missing, duplicate, excluded and nonfinite observations. Distinguish reported information, inspected evidence and independently reproduced results.
  If the link to a run or condition is uncertain, report what the saved values show and leave their attribution open.
  A reproducible calculation can still have a systematic error.

## Respect the scope of the request

By default, inspect existing evidence and check arithmetic on saved values, including differences, ratios and balance residuals.
Writing, reviewing or asking for validation alone gives no authority to regenerate estimates, bootstrap, construct intervals or run significance tests.

When explicitly asked to re-estimate from existing data, preserve the inputs and previous results.
Record the input identity, selection and preprocessing, estimator and settings, uncertainty method, material environment details, random generator and seed if used, and how to repeat the calculation.
Include a short reproducible calculation in the response where practical. Write scripts or derived outputs only to an authorized separate destination.

For new simulations or additional trials, design the comparison and assess returned results. Leave execution and job management to the project's separately authorized procedure.
Instrument calibration and whether a physical model represents reality require separate evidence. Identify any dependence on them that limits the answer.

## Select checks that could change the decision

- For discretization, solver accuracy, reference solutions or budgets, use [Numerical solutions](references/numerical-solutions.md).
- For estimated quantities, dependence, finite samples or sensitivity to estimator settings, use [Statistical estimates](references/statistical-estimates.md).
- For statistics of numerical solutions, use both. Check whether the available uncertainty estimates resolve the change between resolutions before attributing it to the grid.
  Keep error bounds, observed sensitivities and statistical intervals distinct. Combine them only with justified assumptions about their meaning and dependence.

If the disputed step is an equation or its implementation, use [Verify Mathematical Derivations](../verify-mathematical-derivations/SKILL.md) for that step.
If a broader inference is also in scope, pass these findings to [Review Scientific Claims](../review-scientific-claims/SKILL.md). Reuse checks already made for the same evidence and use.

## Return a finding for each use

Give the decisive evidence and its location, the observed value or discrepancy, the precision it supports and the main unresolved contribution.
Use only distinctions that affect the answer.

| Finding | Basis |
| --- | --- |
| Sufficient | The evidence supports the required precision over the stated conditions. |
| Conditional | Specify the narrower use, range or additional assumption under which the result holds. |
| Insufficient | A demonstrated error or instability violates the requirement. Identify which use fails. |
| Undetermined | Missing or inconclusive evidence prevents judging adequacy. Identify what remains usable. |

Separately identify what was checked, what can be checked by further analysis of saved data, what needs a new calculation and what cannot be resolved under the current conditions.
For each consequential gap, propose the smallest informative check. State what to hold fixed, what to vary or measure and which outcomes would change the finding or leave it open.
If the evidence suffices, stop there.

Keep reviews read-only. Return the evidence to the current writing stage without advancing it.
For a proposed change to an existing claim, give the original, evidence, proposed wording and change in meaning. Obtain author agreement before applying it.
