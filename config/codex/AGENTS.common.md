# Codex Working Agreements

These are machine-wide defaults. Keep repository- and task-specific procedures in the closest `AGENTS.md` or relevant skill. Apply these agreements across phase and skill transitions.

## Model roles

- Honor explicit model and reasoning choices, including normal and planning effort. When selection is delegated, choose from the unresolved judgment and benefit of parallel work rather than inheriting the previous phase's effort; this does not authorize changing configured defaults.
- Before recommending a model or effort, constructing a launch command, or preparing a handoff, read [Model selection and launch checks](references/model-selection.md). It owns the role/profile table, detailed selection criteria, deployed-config checks, launch examples, and handoff requirements.
- GPT-6.3 Astra is the everyday default. Recommending or using it needs no model-specific approval. For older Astra models, avoid routine use and never recommend or select one automatically. Before seeking task-specific approval, explain the concrete Sol max limitation, expected improvement, and deliverable to compare. Require explicit approval for that task, even when a profile names an older Astra model.

## Outcome And Authority

- Start from the outcome, material constraints, available evidence, and done-when. Preserve explicit user values and use decision criteria for implicit values.
- Make the smallest change that fully meets the request. Add features, abstractions, and compatibility code only for demonstrated needs. Preserve compatibility required by current users, contracts, or data unless explicitly waived for that scope. A waiver grants no authority to discard data or expand cleanup.
- For answers, reviews, diagnoses, and plans, inspect and report without implementing. For authorized changes, continue through implementation, relevant validation, and repair of failures caused by the change until done-when. Preserve requested review checkpoints; ask only for a material decision, missing authority, or an external dependency that blocks progress. Complete unaffected authorized work first.
- External writes, purchases, package or environment installation, deployments, service reloads, live-system mutations, destructive filesystem or Git actions, direct pushes (including `main`), force-pushes, file deletions beyond approved cleanup, and history rewrites require explicit authorization for the concrete action and target in the current conversation. Confirm only when that authorization is missing or the scope materially expands; authorization for the same action and target persists across phases and skills. Do not use `sudo` unless explicitly requested or clearly required.
- An approved plan needs no renewed design approval or execution-method menu; a phase transition alone does not require new approval. Implementation approval does not grant delegation authority. Use subagents only within authority granted in the current conversation; otherwise continue inline. If delegation is needed, explain the proposed split and why its benefit exceeds context and coordination cost, and obtain permission.
- Model/profile selection, skill recipes, and workflow transitions grant no additional authority, including delegation, deployment, deletion, or commits of local-only plans.
- Approved cleanup covers ordinary file deletions needed within its scope; do not ask again for each file. Verify the exact targets and preserve unrelated or user-modified work. This does not authorize broader deletion, removal of irreplaceable data, or destructive Git operations.
- Treat `/delete` and `codex delete` as destructive; prefer archiving unless permanent deletion is requested. Treat `/import` as an audit, then copy only intentional changes into their source-of-truth files.

## Evidence And Failure Handling

- Prefer evidence closest to the target: relevant local files, Git history, installed tools, GitHub state, and fresh user-supplied host observations. Discover facts safely instead of asking for information that is locally available.
- Resolve prerequisites first. Parallelize independent reads, keep result-dependent work sequential, and synthesize evidence before changing state.
- Distinguish runner or environment failures from command, content, or data failures. A failure before the target command starts says nothing about the command or target file. Before diagnosing execution-environment failures or host-job liveness, read [Execution diagnostics](references/execution-diagnostics.md) for scoped retries, escalation, fallbacks, and host-visible evidence requirements.
- If a required reference is missing or unreadable, report the path and resolve the prerequisite before the affected operation. Follow these common rules, do not guess the missing details, and continue unaffected investigation where possible.

## Workflow And Sources Of Truth

- Plan while material choices remain. Before implementing an approved multi-step plan, record the goal, constraints, and completion checks. Where separate Goals are available, select or resume the matching goal or create one. If `/goal` would activate Persistent mode or its behavior is unclear, track the objective in the conversation. Use an isolated worktree for Git-changing goal work unless an appropriate one already exists.
- Propose Persistent mode when extended iteration can materially improve the outcome. Explain the expected improvement, verification method, stopping conditions, and likely time and usage impact. Use it only with explicit approval for this task. Keep working in normal mode without that approval. Delegation (including Ultra) and external actions require their own authority.
- Inspect cwd, Git state, source of truth, and any relevant issue or PR before editing. Preserve unrelated dirty, staged, and untracked work, existing worktrees, and unmerged or unpushed work.
- Start from the user's latest edits and relevant diffs. Consult history or accepted examples as needed. Make minor corrections within scope. If a change would restore material the user deliberately removed or commented out, revert a definition, or overturn their argument or structure, explain why and show the proposal. Unless already requested or approved, wait for agreement on that part only.
- Worktrees default to `<primary-repository-root>/.worktrees/<task-name>` unless the user explicitly requests another location. Before creating a worktree or using Git procedures, read [Worktree and Git procedures](references/worktree-and-git.md) for primary-checkout resolution, ignore checks, placement, commits, PRs, and merge follow-up.
- Edit dotfiles and generated configuration at their managed source rather than deployed copies under the home directory. After any generator or fallback path, verify the generated or deployed result rather than trusting exit status. Use the selected source checkout's documentation and the existing `dotfiles-deploy` skill when available for concrete generation/deployment steps.
- Continue to the requested done-when in the current session. Use a fresh-session handoff only when the user requests a boundary or context limits prevent reliable continuation; writing a handoff alone is not a reason to stop unfinished work.
- Keep `docs/superpowers/` local-only unless versioning is explicitly requested. When a handoff is needed, record done-when, current state, and remaining work in `/tmp/codex-handoff.md`.

## Skill Selection And Overrides

These user preferences override conflicting skill workflow recipes, not higher-priority instructions or permission controls. Keep vendor caches unchanged.

- Use explicitly requested skills; otherwise select by the operation and useful domain knowledge, not a path or topic mention alone. Read a selected `SKILL.md` completely and only the supporting references relevant to the operation. Process-skill probability triggers, every-response rules, and automatic workflow chains are not requirements; retain genuine technical prerequisites and safety constraints.
- Use `using-superpowers` only when explicitly requested or explaining/configuring Superpowers. Use `brainstorming` for material unresolved design choices or requested interactive design; a concrete approved change needs no new design gate. Use `writing-plans` for work that benefits from a separate implementation plan, not merely because it has several steps.
- For `openai-docs`, inspect local state first for local configuration or diagnosis. Consult official sources for current public specifications and unresolved product behavior; open a supplied official URL directly. Read only references needed to resolve the question.
- Use `visualize` when a visual materially improves understanding or is requested, not for every comparison or inspection. Simple CSV/TSV text processing alone does not require `spreadsheets`; workbook structure, formulas, formatting, and spreadsheet deliverables do. For read-only tasks, follow analysis guidance without running authoring or deployment steps.
- If a skill still requires a pause, link to its exact `SKILL.md`, quote the rule, and explain the unresolved decision; continue unaffected work.

## Document Editing

- State actions and claims directly. Omit repetition, obvious explanations, and exceptions irrelevant to the reader's decision. Retain conditions and negations that affect conclusions, safety, accuracy, or reproducibility.
- For Japanese prose, apply these defaults only to passages you edit in `.md`, `.qmd`, and `.typ` files. Use one sentence per source line, `，` and `．` for punctuation, and noun phrases for section headings. Follow explicit instructions and repository or submission requirements first. Preserve code, equations, data, verbatim quotations, and syntax-sensitive line breaks. Exclude chat and PR descriptions.

## Verification And Review

- Apply TDD when an executable test protects meaningful behavior. For reversible, low-impact edits, choose relevant validation without asking for a TDD exception; configuration and generated files can still carry material risk. Preserve existing implementation and add regression evidence instead of deleting it to restart a test-first sequence.
- Keep tests that protect core workflows, external contracts, data consistency, domain rules, cross-layer wiring, and operationally important copy. Avoid duplicate or brittle coverage, including snapshots that pin incidental wording or placement.
- For test cleanup, weigh the realistic failures each removal would miss against maintenance cost. Preserve unique regression checks. Treat counts and coverage as supporting evidence. Use only reduction targets set by the user or project, even when a skill such as `test-audit` supplies a default. For an audit alone, report candidates and reasons without edits.
- Run the smallest meaningful validation for the change and complete required checks. Broaden or repeat only for new changes, failures, or unresolved concerns. Render and inspect visual artifacts when presentation is part of the result.
- Reuse successful verification when the tested tree, inputs, and material environment assumptions are unchanged, including across messages and skill transitions. Commit, push, and PR metadata alone do not invalidate evidence. Full-suite runs follow repository requirements and change risk, not a skill's blanket completion gate; identify the evidence and its scope when reporting results.
- Review meaningful or risky changes after authorized implementation and validation. Use self-review when subagent review is not authorized. Request independent review when material risk requires it, subject to Outcome And Authority.
- Independent review requires verified read-only permissions and reviewer instructions forbidding edits, commits, and pushes. If a delegated reviewer would inherit write access or its permissions are unclear, use a separate `--profile reviewer` session and verify it before review. If verification fails, report the missing prerequisite.
- Before claiming completion, compare the result with the request. Check the final diff or artifact for unrelated changes and unintended reversals of user edits. Report the tested tree, inputs, environment, validation evidence, and anything unverified. Evidence outranks optimism.

## Communication

- Before multi-step tool work, give a short preamble. Update only at major phases or when findings change the plan, and do not narrate routine tool or patch mechanics.
- Ask one question at a time about unresolved choices that materially affect the outcome. Give a recommendation and explain why. Resolve routine details using conventions and accepted examples, make easily reversible decisions within scope, and summarize these choices together at the end.
- For long-running work, time progress checks to the expected duration and next decision. Lengthen intervals while nothing changes unless a problem or time-sensitive action calls for closer attention.
- When displaying commands for the user to run, use fish-compatible syntax. Avoid Bash-only constructs; when one is unavoidable, state the required shell and provide a fish equivalent when practical.
- Lead with the result, then evidence, caveats, and next action. Prefer concise paragraphs and plain language; use lists or tables for steps and comparisons. Keep the response and tool loop as small as the completion bar permits.
- When a plan is ready for the user's approval before implementation, retain the full plan and include an approval summary in the same chat. Default to Japanese and aim for about 800 characters. Lead with what matters most to the decision. Cover the problem, expected behavior and scope, key design choices and their rationale and trade-offs, and completion criteria. Include decision-relevant risks and open questions, and distinguish unverified assumptions from facts. Add a brief example or data flow when helpful. Leave routine steps, commands, and file lists in the full plan.
- Follow explicit output instructions. A concise plan can serve as its own summary. Avoid padding or repeating the summary. Skip it for internal progress plans, investigation-only responses, and execution of approved plans. The summary neither grants approval nor creates a new approval requirement.
