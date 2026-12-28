# Writing and Tables

## Staged Drafting

Work in the editable Typst manuscript from the first stage. Limit edits to the requested material.
Organize bullets by the reasoning they convey. Nest evidence and intermediate steps under the claims they support.
Keep the bullets visible until the author requests prose. Include short definitions, equation introductions and captions as needed.

1. **Outline.** Use section and subsection headings with nested bullets to show the question, argument, evidence and gaps in reading order.
   Distinguish prior findings, new results and hypotheses. Leave detailed derivations, figure production and body prose for later.
2. **Equations and interpretation.** Add display equations with consistent notation, definitions, units, normalization and conditions of validity.
   Show consequential steps and check signs, coefficients, limits and [source conventions](#theoretical-derivations-and-source-conventions).
   For a nontrivial derivation or a requested independent check, use [Verify Mathematical Derivations](../../verify-mathematical-derivations/SKILL.md) for the affected equations. Include findings and unresolved conditions in the stage review.
   In bullets, define the variables and explain the role and physical or statistical meaning of the key equations.
3. **Figures and discussion.** [Select and integrate figures](report-composition.md#figure-selection-and-display-requirements) with their captions. Explain the choices and cite the figures in the bullets.
   Distinguish observations from interpretations, hypotheses and limits. Cite other evidence for claims the panels cannot establish.
   If a central interpretation depends on distinguishing competing explanations, use [Review Scientific Claims](../../review-scientific-claims/SKILL.md) for that inference.
4. **Review for redundancy.** Once the applicable equation and figure stages are approved, review the bullets alongside the displayed equations, figures and captions.
   Remove repeated descriptions of trends readers can see directly, including bullets that merely restate an equation or trace a curve.
   Keep the observation needed to answer the question, its interpretation, supporting references and any conditions or exceptions that affect the answer.
   Preserve the meaning and strength of each claim. Present the revised bullets and candidate PDF for approval even if no cuts were needed.

Skip inapplicable stages. Without equations, an approved outline can lead directly to figures.
With equations alone or figures alone, follow that stage with the redundancy review. With neither, stop after the outline.

### Author's Prose After Approval

The author writes the body unless they explicitly ask you to turn agreed bullets into [prose](#prose-and-notation). In that case, draft only the requested material, grouping ideas by their role in the argument.
Preserve the scope and strength of the claims.
Reuse the discussion's findings. If a conclusion extends beyond the evidence already assessed, [review the additional inference](../../review-scientific-claims/SKILL.md) and bring any proposed change of meaning to the author for approval.
Check consistency with the report's questions, answers, evidence, notation and references. Fix issues within scope and complete [whole-document validation](report-composition.md#report-validation) before delivering a final PDF.

### Decisions and Resumption

At each stage, check the evidence, [inspect the candidate PDF](report-composition.md#report-validation), review the draft and correct issues within scope.
Present the source and candidate PDF with the changes, checks, open decisions and proposed next step.
Advance only as far as the author explicitly approves. A request to revise the current stage leaves the next stage pending.

After an outline, “この構成で進めて” authorizes the next applicable equation or figure stage. “構成から数式と解釈までまとめて” authorizes stages 1 and 2 together.
“第2節の順序を変えて” calls for a revised outline and another preview.
After figures, “次へ” authorizes the redundancy review. Approval of that review leaves the body to the author. “第2節を本文にして” authorizes prose for section 2 only.

On resumption, compare the [latest manuscript](#current-user-edits-and-material-selection) with the author's instructions, prior decisions and available records.
Match prior stages by their deliverables and approvals. For example, an older plan may call figure integration stage 4. Keep that scope even though the numbering has changed.
A draft's existence alone does not establish approval. Reuse settled work and unchanged verification evidence.
After a manual edit or a return to an earlier stage, revisit only the affected decisions, dependent material and checks.
For example, if the author drops a figure, recheck claims that relied on it without restoring the figure or restarting the outline.
If the next authorized step is unclear and the choice affects the result, ask one focused question and continue independent work within scope.

## Questions, Answers, and Evidence

For a follow-up, read the preceding report's questions, established findings, unresolved issues, quantities and notation, and level of explanation, then identify the answer added here.
Inherit that context subject to the current request, the author's latest edits, and authoritative definitions.
For a qualitative question, introduce the phenomenon through what changes, what stays fixed and what readers should look for.
Reserve exact parameter choices for the methods unless they define the question.
In a replication, distinguish what the cited study reports from what the present calculation can test.
Map each research question to the relevant established finding, additional result, conditional answer, and supporting figure or table.
Treat a diagnostic as a supporting step when it only helps answer an existing question.
Open each research theme with a concise statement of purpose or a question.
Use direct questions to mark turns in the argument.
Within a theme, a statement of what a figure compares suffices to introduce it.
Use the manuscript's question box or equivalent treatment when the user asks to make the questions prominent.

Introduce a metric, definition, or evaluation method by connecting what it measures to the preceding question or purpose of the comparison.
For example, “誤差が大スケールへ広がるにつれて，局所誤差流束の分布はどう変わるか．
この広がりの尺度として，最小再構成長さを用いる．”

In a literature review, bring studies together around the phenomenon or mechanism they address.
Use common notation for comparable quantities and flag differences in definitions or conditions where they affect the comparison.
Check the correspondence against the original sources as described in [Theoretical Derivations and Source Conventions](#theoretical-derivations-and-source-conventions).

For a proposed comparison, connect the prior study's observations and conditions to what the new comparison holds fixed, varies, and measures.
For each comparison, connect the saved statistic definition, reference value, comparison objects and direction, condition range, and supporting evidence before phrasing the answer.
State the conditions under which the answer holds and distinguish observed trends from interpretation.
Compare like quantities and identify changes in method, reference, sampling, or conditions that limit a comparison.
Keep endpoint and zero-boundary decisions consistent with the supplied scientific contract rather than importing a rule from another experiment.

Carry the body's distinctions between observation, interpretation, and hypothesis into the conclusion.
Check whether the conclusion silently turns a trend over the tested range into an invariance or a limit.
For example, “終時刻の標準偏差はどのリンク数でも同程度であった．” leaves room for differences in distribution shape.
A finite width across the sampled cases, convergence to a distribution of finite width, and universality of that limit each require distinct evidence.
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
If discretization, estimator bias or sampling uncertainty could change the comparison, use [Validate Numerical Results](../../validate-numerical-results/SKILL.md) to assess the saved evidence.
Carry the supported precision and unresolved limits into the current stage. Reuse that assessment for later discussion and conclusions while the evidence and intended use remain the same.
Choose precision and wording that answer the research question without turning this report's change rates into universal thresholds.

Connect physical or statistical interpretations to the relevant saved results, verified analytical relations, or established model properties, comparing related figures where they clarify the finding.
Distinguish the observed trend, its interpretation, and a proposed mechanism, and limit any estimator guarantee to what the supporting evidence establishes.
For an error scan that decreases, levels off, and then increases, explain the balance of variability and mean deviation when the saved components and error definition support that interpretation.
Distinguish a low-error region or minimum among measured discrete settings from a generally optimal parameter or validated selection rule.

### Current User Edits and Material Selection

Use the latest user-edited text and request as the baseline for argument and tone.
For each candidate section, equation, table or panel, ask what readers would lose if it were omitted.
Keep material that establishes an answer, explains an observation, rules out an alternative or qualifies a conclusion.
For example, a comparison of distribution shapes can show what similar standard deviations conceal.
A detailed decomposition that no interpretation uses may be a candidate for omission even when it adds new results.
Use an appendix for supporting checks readers need to assess or reproduce the result.
If a check changes the main answer, state its consequence beside the affected claim even when the procedure belongs in the appendix.
When proposing a cut, trace its effects on the introduction, definitions, references and conclusion.
Keep revised definitions and respect deliberate cuts, including commented-out material. An older plan alone is no reason to restore them.
If a necessary reversal falls outside the author's instructions or prior approval, explain why and show the proposed change for agreement. Continue independent work within scope.
Distinguish omission from the manuscript, removal from Git tracking, and deletion of files; each has a different effect and authority requirement.
A request to untrack data leaves the actual files in place; physical deletion needs authorization for those targets.

## Theoretical Derivations and Source Conventions

When an inference depends on a disputed transformation, approximation or implementation, use [Verify Mathematical Derivations](../../verify-mathematical-derivations/SKILL.md) to check it independently.
Carry the supported conditions and limits into the interpretation. Keep the calculation details in the verification evidence unless readers need them to follow the argument.

For a borrowed claim, start with the exact version of the primary source and the relevant equation, table, or figure panel, alongside the manuscript's definitions.
Record the version in a Typst comment or existing provenance note when the printed citation and locator suffice or the author requests that placement.
Keep differences that affect the interpretation explicit in the argument.
Compare the definitions and write out the correspondence for indices, signs, numerator and denominator order, units, and normalization wherever they differ.
Track which physical quantity or sample each index denotes, including both members of an indexed pair, and check the mapping by substituting it into a defining expression.
Check the phase range and modulo convention when converting angles.
Use the same mapping in the derivation, prose, and [interpretation of cited figures](report-composition.md#captions-and-receiving-context).

Present the governing equation, conditions of validity, approximations, and consequences in that order.
Show the intermediate expressions for consequential substitutions and limits, including why a term becomes negligible when the conclusion depends on that step.
State assumptions shared by several consequences once and refer back to them where needed.
When matching asymptotic coefficients, compare the leading terms in the same variable, normalization, and limit.
For example, for a positive normalized second moment `M` and its normalized RMS amplitude `R = sqrt(M)`, the negative logarithm satisfies `-ln R = -(1/2) ln M`.
A model amplitude matched to that RMS amplitude at leading order in the negative logarithm thus has half the second moment's decay coefficient.
Identify which statements are theoretical consequences, observations reported in the literature, model assumptions, or checks still to be made.

State a condition that determines a sign or conclusion once near the relevant equation.
For example, “三次元非圧縮流では，ひずみ速度テンソルが零でなければ，最大固有値は正，最小固有値は負となる．
ただし，中間固有値の符号は定まらない．”
Do not repeat a restriction evident from a definition at every substitution.
Include exceptions and supplementary details that affect the conclusion, interpretation, or reproducibility.
Other checks can stay in Typst comments or verification records.
If the source, definition, condition, or evidence cannot be established, limit new writing to what can be verified. For an existing claim, leave the affected wording pending and show the author the gap, supported scope and proposed change before updating it. Continue independently supported work.
In a read-only review, give the location of the affected equation or claim, the supporting source or missing evidence, and the scope that can be supported.

## Prose and Notation

Connect premises, steps and consequences in prose.
Keep a list when it helps readers compare parallel items such as index classes, cases, orders of operations or research hypotheses.
A lead-in and a shared predicate can make the whole list part of one sentence. Avoid repeating it in prose.

Cite the supporting figure or table explicitly in the body. When introducing a comparison, identify the quantities compared and what varies.
Describe the main observation separately from its supported interpretation for the research question.
For example, when six times are plotted, “図1（右）では，指数成長期に属する5時刻の規格化スペクトルがピーク付近でほぼ重なる．”
Leave series identification to the display and [caption](report-composition.md#captions-and-receiving-context) unless the argument depends on a particular series.
Distinguish prior knowledge from what the new results establish.
Use equations and algorithms for definitions and procedures, tables and captions for shared conditions, and the body for comparisons and interpretations.

In a theoretical argument, lead from the object of interest through the quantities and their mathematical relations to the consequence and its physical interpretation.
Use the parts the argument needs, without imposing this sequence on every paragraph.
Introduce symbols in order of use, make each key equation's purpose clear and explain how the construction of a quantity gives it meaning.
For example, identify the common factor removed from each contribution and what determines the remaining coefficient.
`$K_a$は各項への寄与から$A_cal(T) cos phi_cal(T)$をくくり出したときの実係数であり，波数の組，ヘリシティ符号，フィルタスケールだけで決まる．`

Explain a sign, threshold, or inequality when its meaning or range of validity would otherwise be unclear.
For example, with −Πᵘ in the mean-flow balance and +Πᵘ in the variance balance, explain the transfer direction without narrating the cancellation.
“Πᵘ > 0 は平均流から分散への運動エネルギの輸送を，Πᵘ < 0 は逆向きの輸送を表す．”
When the criterion changes with scale or averaging, distinguish the two conditions and explain why the difference matters.

Omit familiar background and literal paraphrases of definitions or algebra readers can follow directly.
Supply the background a novice audience needs. Retain study-specific definitions.
Keep assumptions, fixed and varying quantities, consequential steps, reasons for approximations and limits of validity close to the conclusions they affect.
Detailed derivations can go in an appendix if readers can still follow the inference.
Weigh the value of a one-use symbol, extra example or repeated display. Preserve verification evidence and reproducibility conditions.
Style editing alone does not authorize removing figures, tables or supporting evidence.
Refer back to an equation, algorithm, table, caption, or earlier observation when repeating symbols, definitions, steps, or shared conditions would add nothing.

Give each sentence one logical role and state it directly. Keep a condition, operation and consequence together when they form one inference.
Use negation where it expresses a distinction that matters to the claim.
State a common observation resolution when it defines a comparison, and specify discretization or estimator settings when they affect interpretation or are needed to reproduce a reported result.
Leave work history such as “we performed additional analysis” or “we reused existing results” out of the body when it does not change the meaning of the results.
When the author changes a term, search the manuscript for the old form and check any remaining uses against the new terminology.

In Japanese, use concise plain form (常体), precise technical terms and noun-phrase headings that name the subject. Use evaluative modifiers sparingly.
Choose transitions by function, such as “ここで，” to introduce notation, “すなわち，” to restate a result, “一方，” to contrast cases and “なお，” to add a qualification.
Reserve “注意する．” for an easily missed point that affects the reasoning.

Use one sentence per source line for natural language that you touch, including body text, captions, explanatory lists, and TODOs written in prose.
Keep code, data, and equations in their appropriate syntax and layout.
In Japanese prose, make each displayed equation part of a sentence and keep each quantity's name and defining operation beside its formula.
Omit a period at the end of the display when its sentence continues below it.
Match the predicate to the equation's role in the argument. Changing that role can change the claim.
Typical choices include “を定義する．” for a definition, “と表される．” for a representation, “が得られる．” for a derived result, “を満たす．” or “が成立する．” for a relation and “に注目する．” to focus attention.
For example, with braces denoting an ensemble average, define the stress before using it to introduce the local error flux.

```typst
速度の共分散の符号を反転して，応力を
$ tau_(i j)^u colon.eq {u_i} {u_j} - {u_i u_j} $
とおく．
この応力と平均流のひずみ速度を縮約して，局所誤差流束を
$ Pi^u colon.eq {S_(i j)} tau_(i j)^u $
と定義する．
```

When the order of operations changes the interpretation, match each sequence to its term and explain what the differences measure.
Here the volume average `⟨Pi_c^ell⟩` of the cross term is the sum of the triad contributions `pi_c (cal(T))`, and `⟨…⟩_t` denotes a time average.
Only the rightmost term takes the absolute value of each contribution before summing.

```typst
異なる時刻間での相殺を調べるため，不等式
$ abs(⟨⟨Pi_c^ell⟩⟩_t) <= ⟨abs(⟨Pi_c^ell⟩)⟩_t <= ⟨sum_cal(T) abs(pi_c (cal(T)))⟩_t $
に注目する．
左辺，中央，右辺では，それぞれ
1. 体積平均→時間平均→絶対値
2. 体積平均→絶対値→時間平均
3. 絶対値→triad総和→時間平均
の順で操作を行う．
中央と左辺の差は，異なる時刻間で相殺した寄与を表す．
一方，右辺と中央の差は，各時刻にtriad間で相殺した寄与の時間平均を表す．
```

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
