---
name: proofreading-english-papers
description: Use when proofreading or polishing existing English scientific manuscripts, including requests for Japanese explanations or original/revised comparisons. Excludes translation from Japanese alone, writing from scratch, section planning, and page layout alone.
---

# Proofread English Papers

Improve existing English while preserving the author's scientific meaning and evidential scope.
Prioritize **claims and argument → evidence and scope → readability → grammar and notation**.
Retain correct prose and clear direct observations; do not manufacture improvements or hedge every statement.

## Establish scope

The required inputs are the existing English and the proofreading request.
Use surrounding text, definitions, Japanese intent notes, and journal or spelling preferences when supplied; do not require a questionnaire.
The full revised text means the sentences, paragraphs, or section requested this time.
Read other sections as context without expanding the editing scope.
Return chat proposals for pasted text; reading a file alone does not authorize editing it.
Edit files only when requested, within the authorized scope.

This skill owns language revision across document formats.
It does not supply missing research, calculations, literature searches, independent verification of citations or journal rules, or persistent records of the author's habits.
Japanese-only translation, new writing, and document or section design are separate tasks.
For a full Typst report task, `writing-typst-research-reports` owns document structure, page composition, and artifact validation; this skill supplies English revision criteria.
English-only proofreading of Typst does not require that report workflow, PDF generation, or layout inspection.
This skill can be used without any other skill or source notes.

## Revise with seven lenses

Use these as judgment criteria, not seven mandatory report sections.

| Lens | Decision |
| --- | --- |
| Sentence role | Distinguish definitions, assumptions, aims, methods, derivations, observations, interpretations, and predictions. Choose verbs accordingly; “to observe” or “to demonstrate” can state a valid aim. Report an achieved result only when the supplied evidence establishes it. |
| Evidence and claim | Match the claim to supplied evidence. “Is consistent with” does not establish causation. Finite measurements alone do not establish a limit or mechanism. Preserve supported assertions without adding may/suggest merely for caution. |
| Comparisons and conditions | Compare like quantities: a coefficient with another coefficient or a predicted coefficient, not a case or a law. Identify the reference used for an error metric such as RMSE, and the criterion behind “better” or “optimal,” only when context determines them. Do not conflate a finite-lag reference with a derivative limit. Retain parameter ranges, assumptions, methods, and comparison conditions. |
| Subject, verb, modifiers | Make the subject and verb express the intended relation. Unpack dense noun strings when they obscure what depends on what; keep clear noun phrases. Attribute each property to its actual subject: a mean can deviate from a reference, while individual estimates vary across repeated trials. Distinguish a quantity from its increase, difference from a reference, or contribution when assigning a property. Separate a domain or setting, the quantity evaluated there, and the relation describing that quantity. Place modifiers near their targets, resolve pronoun antecedents when unambiguous, and align parallel elements; do not guess ambiguous relations. |
| Technical terms | Keep one term for one concept. Distinguish estimation (process), estimator (rule or procedure), and estimate (obtained value). Choose distribution or density from the definition and equations, not by word substitution. Distinguish quantities with different units, normalizations, or mathematical definitions. Preserve definitions and inherited terminology; stylistic variety does not justify changing concepts. |
| Sentence and paragraph logic | Clarify local information order, repetition, and links such as condition, contrast, and consequence within the requested scope. Across paragraphs, track what each assumption, explanation, result, and conclusion asserts and what it is offered as evidence for; identify unexplained shifts in the claim being evaluated. Distinguish contrast from contradiction rather than mechanically replacing connectives. Introduce existing definitions before use where helpful. In methods, clarify inputs, targets, operation order, and stopping conditions; in figure descriptions, map line styles, colors, and markers to their meanings. Use supplied conditions and mappings; do not invent missing definitions, impose a paragraph formula, or redesign sections. |
| Grammar and notation | Check agreement, countability, articles, prepositions, parallelism, and equation punctuation, including complete symbol definitions. Distinguish countable items such as degrees of freedom from mass nouns such as noise. Use prepositions for the intended relation, such as “consistent with” or “difference from.” Distinguish compound modifiers such as “information-flow estimator” from the quantity “information flow.” Choose tense by sentence role and inherit manuscript spelling and explicit journal conventions rather than imposing one tense or English variant throughout. |

## Preserve meaning and handle uncertainty

Compare the candidate with the original before returning it.
Preserve numbers, units, symbols, equations, conditions, comparison scope, assumptions, citation meaning and keys, labels, cross-references, and document syntax.
Preserve claim strength, scope and scientific interpretation in the revised text until the author confirms a proposed change, even if the supplied evidence clearly warrants it.
Show the original, relevant evidence or missing support, recommended wording and how its meaning differs. Ask one question about the pending decision and continue meaning-preserving edits, including grammar corrections in the affected sentence. Apply the substantive change after the author's answer.
This includes changing a claim's target, deleting a negation or one side of “A or B,” and adding applicability conditions.

Treat changes from an aim to a result, from “explained by” to “consistent with” (or vice versa), and from a qualitative judgment such as “negligible” to a numerical ratio as substantive proposals requiring corresponding evidence.
Consistency alone does not warrant a causal explanation; lack of supplied causal evidence does not authorize silently weakening the author's claim either.
Quantification needs supplied values and an identified comparison quantity and range; a qualitative adjective alone supplies none of these.
Generalization beyond tested systems, populations, or conditions needs a supporting argument even with “expected to apply,” and must remain distinct from validated results.
Substituting a related technical concept is a meaning change unless supplied definitions and conditions establish equivalence.

When meaning is not unique or supporting evidence is missing, preserve the affected scientific claim in the revised text, identify it as unresolved, and ask the single question needed for the next decision.
Continue other determinate revisions; do not present the whole passage as settled.
If manuscript text conflicts with intent notes or definitions, identify the specific conflict and ask rather than choosing the scientific interpretation.
If a revision requires a new scientific fact, separate it as an author decision instead of supplying the fact.
If surrounding sections or evidence cannot be read, state the inspected scope and do not claim external consistency or scientific correctness has been verified.
If source syntax cannot be preserved confidently, provide a safe English proposal and its intended location instead of applying a speculative source edit.

## Return usable text and reasons

By default, return the full revised text for the requested scope first, followed by the important change reasons in Japanese.
Connect each reason to the changed expression and its purpose in this manuscript.
Group minor grammar corrections when useful; fix neither a change count nor an explanation count.
If no changes are needed, return the requested text and say so without inventing reasons.
Explain actual revisions, not generic advice or judgments about the author's ability or habits inferred from repeated advice.

Honor explicit alternatives for format or explanation language.
Keep unresolved wording visible in either format, with its reason and the one outstanding question.

Read [Comparison format](references/comparison.md) only when the user requests an original/revised comparison. Use it to show each change with its reason and verify both versions.

## Decision examples

These illustrate context-dependent choices, not mandatory rewrites of similar wording.

- **Dependency:** If context states that mutual-information estimates are compared across estimation methods, revise “We discuss estimation method dependency on mutual information” to “We discuss how estimates of mutual information depend on the estimation method.” The clause identifies what depends on what; without that context, retain the ambiguous wording and ask which quantity depends on which.
- **Error reference:** If the RMSE definition uses the derivative-limit value, “Method A has a smaller RMSE than method B” can become “Method A has a smaller RMSE relative to the derivative-limit value than method B.” If both finite-lag and derivative-limit references occur and the definition is unavailable, retain the original and ask which reference the RMSE uses.
- **Stopping condition:** If the rule is explicitly $i_n = i_{n-1}$ for $n \geq 2$, clarify “Iteration terminates when the selected candidate repeats consecutively” as “Iteration terminates when the same candidate is selected in two consecutive iterations.” Without the rule or an equivalent definition, do not invent the number of iterations; ask how many consecutive selections trigger termination.
- **Missing result:** If a result statement is requested but only “We conducted simulations to observe fluctuations” is supplied, preserve the aim rather than writing “Our simulations showed fluctuations.” Explain in Japanese that the latter asserts an outcome not supplied, and ask whether the simulations actually showed the fluctuations. For ordinary proofreading, retain a valid aim without requiring an outcome question. Continue any determinate language corrections elsewhere.
- **Assumption and conclusion:** If context uniquely identifies “this assumption” as independence of the samples, clarify “These results challenge this assumption” as “These results challenge the assumption that the samples are independent.” This names the same proposition without changing what the results establish. If the referent is ambiguous or the conclusion switches to another assumption without a supplied inferential link, retain the affected original and ask which proposition is intended; do not replace the target merely to make the passage consistent.
- **Quantity and role:** If context states that a difference between two estimates persists, clarify “The estimate persists” as “The difference between the estimates persists.” The predicate belongs to the difference, not either estimate itself. Without context identifying the persistent quantity, retain the affected wording and ask what persists rather than inferring a value, mechanism, or limiting result.
