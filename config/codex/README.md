# Managed Codex configuration

The purpose is to reproduce the user's chosen Codex behavior across machines while preserving each target's local state.
The result must support the existing launch/profile commands, separate public policy from private data, and make an authorized update inspectable and recoverable.
The implementation uses the Python standard library; TOML validation/retention requires Python 3.11+.

## Responsibilities and dependencies

| Source or component | Responsibility / consumer |
| --- | --- |
| `config/`, `home/`, `bin/` | Managed payloads for applications, shells, and reusable commands; unrelated payloads stay independent of Codex. |
| `manifest/*.tsv`, `manifest.py`, `context.py`, `planner.py` | Select ordinary files and profiles by local/remote context, then base < private < host precedence. |
| `config.public.toml` | Shared model, execution, permission, TUI, plugin, and memory defaults; consumed by `codex_config.py`. |
| Private `config.private.toml` and optional `config.private.local.toml` | Machine/user data; the local fragment is included only in local context. |
| `*.config.toml` | Separate named profiles; a private/host manifest may replace a profile's complete source. The reviewer role points to the same reviewer file. |
| `AGENTS.common.md` and private `AGENTS.local.extra.md` | Shared working agreements plus local-only guidance; consumed by `codex_agents.py`. An older private common file remains a supported complete override. |
| `references/*.md` | On-demand model selection, worktree/Git, and execution diagnostics; ordinary manifest payloads in both contexts. |
| `codex_runtime.py` | Validate/merge TOML with allowlisted same-target state; snapshot any generated Codex file; back up and replace it safely. |
| `install` | Select sources, preflight selected files, confirm changes, apply them in order, and report status/errors. |
| `apply.py`, `settings_fragments.py`, `reporting.py` | Ordinary manifest copying, optional editor/prompt fragment composition, and text/status presentation. |
| `rules/default.rules`, `plugins/ryo-workflows/`, handoff template | Read-command approval rules, reusable domain workflows, and session handoff guidance; installed as manifest payloads. Vendor caches remain upstream-owned. |
| `../fish/functions/codex.fish`, `../fish/conf.d/95-codex-dgx.fish` | Argument forwarding and the explicit local-model launch abbreviation. Model/profile policy stays in TOML. |

```mermaid
flowchart TD
    M[Manifests + context + layer precedence] --> P[Selected profile sources]
    F[Public + private config fragments] --> T[TOML validation and retention]
    P --> T
    E[Existing same-target runtime state] --> T
    T --> S[CodexFilePlan with target snapshot]
    A[Common + optional local AGENTS text] --> S
    S --> C[Preview and confirmation]
    C --> W[Recheck, backup, atomic replacement]
    W --> D[Target .codex files]
    M --> O[Ordinary files: preview and apply_entry]
```

Config fragments concatenate; duplicate TOML keys are errors, not overrides.
Manifest precedence selects complete files, while runtime retention merges only state owned by the deployed target.
These are different contracts and must stay distinct.
All selected Codex plans are built before any file is written, including ordinary files.
Application order is ordinary payloads, base config, selected profiles, then AGENTS.

## Working Agreements and references

[Common Working Agreements](AGENTS.common.md) own the always-applicable policy:
explicit model/effort choices, older Astra restrictions, Persistent mode approval,
preservation, source ownership, skill selection, and verification/review.
The authority section governs approval and delegation across phases and skills;
the verification section owns TDD, meaningful coverage, test scope, evidence
reuse, and completion reporting.

The base configuration and general delegation default to GPT-6.3 Astra medium.
All managed OpenAI profiles request Fast. The standalone `subagent` profile
sets both efforts and speed. Check the effective planning effort and speed
separately for spawned agents. The `reviewer` profile requests read-only access,
but delegated agents inherit parent permissions. When a read-only sandbox
cannot be verified, use a separate reviewer session and check it before review.

Consult each reference when its operation is needed.

| Managed source | Read when | Ordinary deployed target |
| --- | --- | --- |
| [Model selection and launch checks](references/model-selection.md) | Recommending model/effort, constructing a launch command, or preparing a handoff | `~/.codex/references/model-selection.md` |
| [Worktree and Git procedures](references/worktree-and-git.md) | Creating a worktree or using commit/PR/merge procedures | `~/.codex/references/worktree-and-git.md` |
| [Execution diagnostics](references/execution-diagnostics.md) | Diagnosing execution-environment failures or host-job liveness | `~/.codex/references/execution-diagnostics.md` |

AGENTS is generated; these three references are copied unchanged by ordinary
`manifest/base.tsv` rows (`0644`, `always`). Both local and remote contexts
receive the same public references unless a private/host manifest overrides
the target, following base < private < host. Relative `references/<name>.md`
links resolve beside both the managed common file and generated
`~/.codex/AGENTS.md`. The local-only
[handoff template](codex-handoff-prompt.md) uses the same relative layout.
References link only to portable documents or external sources; remote use
does not assume the local-only workflow plugin exists.

```text
public AGENTS.common.md (or legacy private common override)
  + private AGENTS.local.extra.md in local context only
  -> generated ~/.codex/AGENTS.md
selected config/codex/references/*.md
  -> ordinary copies at ~/.codex/references/*.md in local and remote contexts
```

A legacy private `AGENTS.common.md` remains a complete override; public policy
is not forced into it. Installing the references does not automatically migrate
that old body. Local extra guidance is still appended only in local context.

For initial installation and reference changes, follow the
[two-stage update procedure](../../README.md#update-working-agreements-and-their-references)
with the same source/context/overlays/HOME: dry-run, apply, and verify all
references before dry-running and applying AGENTS. Concrete dotfiles procedures
remain in the repository README and existing `dotfiles-deploy` skill when
available; identify the selected checkout's documents if that plugin is absent.

`--only config/codex/references/` selects the three public reference sources;
`--only references/` can also select plugin references. `--only AGENTS.md`
retains its existing AGENTS-only behavior and does not select dependencies.
Missing or unreadable references must be reported with their paths: retain
common protections and resolve the prerequisite before the affected operation,
without guessing missing details. Unaffected investigation can continue.
An apply failure, skip, or quit is not completion of the reference stage, even
if the process exits zero after skipping. Do not continue that update to AGENTS.
The CLI provides no automatic dependency block or multi-file transaction;
earlier writes may remain after a later failure or quit, without automatic
rollback. Inspect target files, summaries, and available backups when recovering.

## Contracts that justify the remaining machinery

- Managed values win; allowlisted plugin/MCP/marketplace, trust, hook activation/state, and UI/migration data survive only from the same target.
- Unknown existing settings, invalid TOML, and type conflicts stop preflight; adding a new runtime-owned field needs an explicit classification.
- Previews for generated Codex files show paths and key names, never values; failure reports omit exception text that could contain private data.
- `--only` matches source/target substrings, including generated fragment paths. A profile-only selection does not read or change the base config.
- Every changed generated file supports preview and `y`/`n`/`q`/`a` confirmation, or `--yes`. Invalid answers reprompt.
- Dry-run does not write files or backups. Unchanged and skipped targets create no backups.
- Before a write, content and mode must still match the snapshot. The previous file is backed up before a temporary sibling is atomically replaced; existing permissions are retained.
- The guarantees are per file, not a multi-file transaction. A later failure lists previously applied/pending files and backups so recovery is explicit.
- Reapplying identical sources and target state makes no changes. Missing retained entries are not implicit deletion requests.

## Editing and verification

Edit the public/private/host source that owns the behavior, then use the installer's dry-run and existing authorization workflow described in the [repository README](../../README.md#daily-workflow).
Run `python3 -m unittest discover -s tests -v` from the repository root.
With `DOTFILES_PRIVATE_ROOT` and `DOTFILES_HOSTS_ROOT` set to existing companion checkouts, the optional real-manifest integration case also runs read-only.
Use an isolated HOME for actual apply/reapply tests; inspect real targets through dry-run until deployment is explicitly requested.
Configuration parsing and fixture tests do not establish live Codex service/account availability or successful remote deployment.
