---
name: developing-julia-scientific-packages
description: Use for staged development of Julia scientific computing or numerical analysis packages, including feature additions, optimization and dependency migrations that require design and verification. Excludes isolated Julia fixes and standalone derivation checks, result assessments or test audits.
---

# Develop Julia Scientific Packages

The user decides and approves. Codex prepares the designs, writes tests and code, fixes defects, verifies results and reviews the work.
Read the request, prior decisions and current package sources, including Project.toml, examples, docs and tests where present.
Build directly on the README, documentation, docstrings, source and tests. Keep each decision where its users need it and avoid a parallel design document.

## Approval and revision

For a plan alone, describe the affected stages and proposed checks, then stop before editing package files or writing tests.
On resumption, locate the current feature and last explicit approval. Existing code alone does not establish approval.

- **New package.** Start at 1 and follow every approval stop below.
- **Existing package.** Check the baseline revision, downstream callers, saved formats and guarantees. Identify the first affected stage and dependent checks. Follow only affected stages, retaining 7 and 9 for each feature you implement.
- **Combined approval for an existing package.** When asked to prepare a feature's design and tests together, combine its design stops with 7. Present the proposed changes, actual main tests, baseline results and pass criteria. One explicit approval covering all four permits 8. A test outline is insufficient.

Carry forward settled decisions without asking again. Resolve routine details from the project. Ask only about consequential open choices, one at a time, with each option's benefits and drawbacks, a recommendation and its rationale.
An answer to a design question alone does not approve the stage.

| Work | Stop for explicit approval | Next applicable stage |
| --- | --- | --- |
| Package design | After each of 1, 2, 3, 4 and 5 | Advance one stage. After 5 start 6 for the first feature. |
| Feature design | 6 | Prepare 7 for this feature. |
| Main tests and acceptance criteria | 7 | Implement in 8 and continue directly through 9. |
| User review of the implemented feature | 9 | Start 6 for the next feature in dependency order. Once all features are approved, run 10 and continue directly through 11. |
| Final review | 11 | Close the development cycle. |

At each stop, show the stage and package or feature, link the actual artifacts, summarize key decisions, evidence and open issues, and wait before starting the next stage.
Apply requested revisions at the same stage and present it again for approval. If a revision affects an earlier approval, follow the reapproval rule below first.
Within approved constraints, fix and recheck autonomously.
If a change to an approved requirement, design, expected value or acceptance criterion becomes necessary, pause affected work before changing it.
Explain why, identify affected features and evidence, and return to the earliest affected stage for explicit reapproval.
For example, a tolerance change alone returns to 7, a different numerical method to 6 and a changed mathematical definition to 2.
Revisit dependent decisions and repeat invalidated checks and approvals. Retain unaffected approvals and verification evidence.

## Package design

1. **Scope.** Identify the purpose, users, use cases, requirements, inclusions and exclusions.
   Organize features hierarchically and turn them into a README outline and documentation chapters.
2. **Mathematical contract.** Define the problem, assumptions, validity conditions and inputs and outputs exchanged by features.
   Write display equations followed by bullets defining the variables and interpreting the equations.
   Use consistent notation. Map original symbols to package notation, Julia names, array indices, units and stored keys where relevant.
   Prefer Greek identifiers for corresponding mathematical symbols. Preserve public names and saved formats unless the user approves changing them. For example, map a stored `nu` to `ν` when reading it.
   Attribute original definitions and identify local modifications. Distinguish exact definitions from approximations and defer algorithm selection to 6.
3. **Public API.** Start with Julia usage examples and derive public types and function signatures.
   Write multiline docstrings for public types and functions that can serve directly as documentation.
   Include signatures, arguments, return values, preconditions, side effects and exceptions. Add short runnable examples and explain array axes, RNG use and restart state where relevant.
   Make mutation visible in examples and use Julia's `!` convention where appropriate.
4. **Internal structure.** Assign responsibilities and dependencies across files, modules, types and functions.
   Specify data representation, multiple dispatch and internal interfaces. Write type definitions and function skeletons, leaving numerical behavior for 8.
   Follow Julia conventions and reuse existing implementations, standard libraries and current dependencies. Justify any new dependency or abstraction by a concrete need.
   When optimizing or reducing custom code, include suitable library alternatives. Compare the amount of code to maintain, including adapters, and the cost of extra dependencies.
5. **Development order.** Trace each use case through the equations, API and internal design.
   Resolve inconsistencies and set the scope and completion conditions for each feature in dependency order.

## Julia files and documentation

Apply these conventions as you write or change files, including tests, examples, validation and run scripts.

- Give each Julia file a short `#= … =#` header explaining its role and key assumptions. A module docstring serves as its header.
- Give internal functions multiline docstrings explaining their purpose and assumptions. Comment on non-obvious numerical choices and separate logical steps with blank lines.
- In Japanese Markdown, omit extra spaces around inline math and integrate display equations into sentences.

## One feature at a time

6. **Numerical algorithm.** Derive the chosen method from the approved definition and explain the selection and its limits.
   Provide pseudocode and map equations to functions. Analyze accuracy, stability, computational cost and memory use in terms of problem size.
7. **Acceptance before implementation.** Specify the observable, independent reference solution or mathematical property, expected value, comparison metric and pass condition.
   Justify tolerances from the intended precision and relevant error sources. Near zero, choose an appropriate absolute scale.
   For version comparisons, fix the baseline revision, representative inputs, accuracy and stability requirements. Choose bitwise identity, numerical tolerances or statistical equivalence per observable.
   For statistical comparisons of differing trajectories, quantify uncertainty across independent samples. For example, require the confidence interval for the difference to fit inside a prespecified margin. Leave inconclusive cases open.
   When checkpoints are affected, test same-version restart separately from cross-version agreement. Compare resumed and uninterrupted runs, including RNG state where applicable, and check rejection of corrupt or incompatible records.
   Write and run the main tests with Julia's `Test` or the package's existing harness. Identify the failure each test should detect. Derive expected results independently of the implementation.
   Cover ordinary, invalid, boundary and special inputs and applicable conservation laws, symmetries and convergence orders.
   For example, test an order claim by comparing errors under refinement against an independent solution in the regime where truncation error dominates.
   Distinguish missing behavior from broken tests, loading failures or environment problems. For tests already passing on the baseline, explain which behavior they protect.
   Present the tests, results and criteria for approval before implementing.
8. **Implementation and repair.** Implement the approved method, diagnose failures, correct defects and rerun affected checks until the criteria hold or a blocker requires a decision.
   Add regression tests for discoveries, including after implementation. Never tune the reference or loosen thresholds to fit observed output.
   When performance matters, compare equal workloads at the required accuracy. For integrators, recheck accuracy and stability after method changes and time the same physical interval with the same output schedule.
   After warm-up, check type stability and allocations. Repeat paired timings on restored inputs and report variability. Measure a dependency upgrade separately from changes to its caller.
   When speed is the goal, require gains beyond measurement noise and reject consistently slower alternatives even if they reduce code.
9. **Feature review.** Trace equations to code and tests in both directions, including assumptions, indexing, mutation and error paths.
   Consolidate redundant tests only if the remaining checks catch the same realistic failures. Check invariants such as conservation directly on computed outputs. If needed, verify detection with a temporary fault in an isolated copy.
   Remove duplication and unnecessary abstractions. Update file headers, docstrings, explanations and examples as needed. Run the affected examples.
   Format changed Julia code with the project's settings, defaulting to JuliaFormatter. Verify a second pass produces no diff and rerun affected checks.
   Inspect rendered equations for broken subscripts, unsupported macros and raw markup on the target revision. Distinguish local previews from checks on the publishing platform (e.g. GitHub). Do not publish just to verify rendering.
   Deliver the adopted code, regression tests, user documentation and reusable checks. By default, keep scripts, tests and timing tables created solely for a one-off comparison out of the package diff.
   Show results against the feature's completion conditions, reasons for rejecting alternatives and remaining issues.

## Package verification and final review

10. **Integration.** Run the full package tests, cross-feature integration tests, documented examples and documentation build for a new package.
    For changes, run required checks and cover affected features and their consumers.
    Check representative results for numerical validity and trace the evidence back to the original requirements.
11. **Final review.** Check consistency of names, notation, APIs and types. Simplify duplicate implementations, unnecessary dependencies and redundant explanations, then reverify affected behavior and documentation.
    Report software correctness separately from scientific validity. State which uses and precision the evidence supports.
    Include reproducible commands, Julia and project environment, inputs and relevant settings, measured versus estimated results, limitations, unverified items and unresolved issues.
    Preserve conditions, results and reproduction steps for one-off comparisons in local records or the report.
    Request final approval.
