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
| `codex_runtime.py` | Merge managed TOML with allowlisted same-target state and report changed and retained keys. Replace generated Codex files atomically. |
| `install` | Select sources, preflight selected files, confirm changes, apply them in order, and report status/errors. |
| `apply.py`, `reporting.py` | Shared snapshots and backups, ordinary file writes, and previews and summaries. |
| `settings_fragments.py`, `toml_values.py` | Compose optional editor and prompt fragments. Starship and Codex share TOML value encoding and keep their own merge rules. |
| `plugin_cache.py`, `check_workflows.py` | Share local registration and payload verification. The comparison command only reads files. |
| `rules/default.rules`, `plugins/ryo-workflows/`, handoff template | Read-command approval rules, reusable domain workflows, and session handoff guidance; installed as manifest payloads. Vendor caches remain upstream-owned. |
| `../fish/functions/codex.fish` | Forward arguments unchanged to the Codex CLI. |
| [95-codex-dgx.fish](../fish/conf.d/95-codex-dgx.fish) | Local-only SSH tunnel and model launchers for Spark inference with a local workspace. |

```mermaid
flowchart TD
    M[Manifests + context + layer precedence] --> P[Selected profile sources]
    F[Public + private config fragments] --> T[TOML validation and retention]
    P --> T
    E[Existing same-target runtime state] --> T
    T --> S[CodexFilePlan with target snapshot]
    A[Common + optional local AGENTS text] --> S
    M --> O[EntryPlan with ordinary or composed bytes and target snapshot]
    S --> C[Ordered preview and confirmation]
    O --> C
    C --> W[Recheck target and back up existing file]
    W --> D[Atomic replacement for generated Codex files]
    W --> I[In-place write or mode change for ordinary files]
```

Config fragments concatenate; duplicate TOML keys are errors, not overrides.
Manifest precedence selects complete files, while runtime retention merges only state owned by the deployed target.
These are different contracts and must stay distinct.
All selected plans are built before the first write.
Application order is ordinary payloads, base config, selected profiles, then AGENTS.

## Local Codex with DGX Spark

Run these commands in the local project directory with OpenSSH, Linux `ss`, `flock`, GNU coreutils, Python 3, `curl`, `jq`, and Codex CLI available.
Keep the destination, identity, and `LocalForward 11434 127.0.0.1:11434` for `spark-ollama-codex` in the local SSH config.
Keep `dgx` free of static forwards. The NVFP4 launcher adds its own IPv4 loopback forward on port 18432.
Reserve `$XDG_RUNTIME_DIR/codex-dgx-local.sock` (11434), `codex-dgx-nvfp4.sock` (18432) and their `.lock` files for these functions.
If the variable is empty or unset, fish uses `/run/user/(id -u)`.
The runtime directory must be an absolute path to a private directory owned by the current user (mode 0700).
When upgrading with a running tunnel at `~/.ssh/codex-dgx-local.sock`, finish active sessions and run `dgx-disconnect` in the old shell before switching to a new shell.

### Model selection

Run `codex-muse --help` or `codex-muse -h` to see the launcher options without connecting to the DGX.
Use `codex --help` for Codex CLI options.

| Local command | Inference on the DGX |
|---|---|
| `codex-muse` | Ollama `muse-glimmer-1.5:30b` (INT4), high |
| `codex-muse --bf16` | Ollama `muse-glimmer-1.5:30b-gguf-bf16`, high |
| `codex-muse --nvfp4` | vLLM `glimmer` (NVFP4 with DFlash-2), high |
| `codex-flint` | Ollama `flint-1.1:40b-a2b-q4_K_M` |

Add `--xhigh` once to any Muse selection. Put the selection and effort first, in either order.
Use `--` for a literal prompt starting with an option.
The launchers keep the local working directory, workspace writes and on-request human review.
Use ordinary `codex` to choose a different provider, model, profile or approval policy.
A failed selection stops the launch.

```fish
dgx-connect
dgx-models
codex-muse 'Inspect the Julia project without editing it'
codex-muse --xhigh --bf16
# After all BF16 clients exit
dgx-muse-stop --bf16
codex-muse --nvfp4 --xhigh
dgx-status
# After all NVFP4 clients exit
dgx-muse-stop --nvfp4
dgx-disconnect --nvfp4
dgx-disconnect
```

### Sessions and recovery

Install the DGX host overlay's `~/.local/bin/dgx-muse` on the remote host before using BF16 or NVFP4.
INT4 and Flint work without the helper. When present, it checks memory before a cold INT4 load.
`dgx-connect` and `dgx-models` cover Ollama only. The launchers check the exact Ollama tag.
Keep installed models stable during startup because [Codex 0.180.0](https://github.com/openai/codex/blob/rust-v0.180.0/codex-rs/ollama/src/lib.rs) can pull a model if its own later check reports it missing.
[Ollama maps reasoning effort using model metadata](https://docs.ollama.com/api/openai-compatibility#responses-api).
Check the installed model's `thinking` field with [`/api/show`](https://docs.ollama.com/capabilities/thinking) before relying on a specific level.

NVFP4 uses a process-local [Responses provider](https://learn.chatgpt.com/docs/config-file/config-advanced) at `http://127.0.0.1:18432/v1` without OpenAI authentication or built-in web search.
The first launch takes several minutes. Later sessions reuse the same server and share a single inference slot.
`dgx-status` checks the DGX without starting inference.
Exit every managed session for the current model, explicitly stop it, then select the other model.
`dgx-muse-stop` refuses a busy model. It unloads just the BF16 tag or stops just the verified NVFP4 container.
Direct API clients do not hold these locks. Check other clients before stopping.

Disconnecting closes just the selected SSH tunnel. It leaves the server and loaded models in place.
A lost reservation terminates the managed client. Check `dgx-status` and start a new session after reconnecting.
The launchers serialize setup per tunnel and match the listener PID against the SSH master.
For an occupied port, check `ss -ltnp` and close a manual forward from its original terminal.
Once the old master exits and its port is free, the next connection can remove a refused, user-owned socket.
An unrecognized listener, symlink or regular file stops setup. An Ollama timeout leaves its master running.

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
Use an isolated HOME with the public base or test fixtures for apply/reapply tests.
Absolute paths in companion manifests are unaffected by HOME. Inspect real targets through dry-run until deployment is explicitly requested.
Configuration parsing and fixture tests do not establish live Codex service/account availability or successful remote deployment.
