# dotfiles-public

This repository reproduces shared shell, desktop, editor, and Codex settings across local and remote machines.
Keep publishable defaults here, personal data and environment dependencies in `dotfiles-private`, and machine overrides in `dotfiles-hosts`.

## Repository Topology

| Layer (lowest priority first) | Manifest | Selection |
| --- | --- | --- |
| Public base | `manifest/base.tsv` | Always |
| Private | `manifest/private.tsv` | `--private <checkout>` |
| Host | `manifest/<host>.tsv` | `--hosts <checkout>` and optionally `--host-name <host>` |

## Directory Layout

- `home/`, `config/`, and `bin/` contain the managed files, including shell startup files, fish snippets, desktop services, icons, editor settings and reusable commands.
- [The manifest](manifest/base.tsv) maps files to their destinations, permissions and contexts.
  Most destinations are under `$HOME`. An overlay can specify an absolute system path, which changing `HOME` will **not** redirect.
- [Codex configuration](config/codex/README.md) includes generated settings, separate profiles, working agreements and [local workflows](config/codex/plugins/ryo-workflows/README.md).
- `install` drives the standard-library Python modules in `dotfiles_installer/`.
  Use Python 3.11+ for TOML processing and the [test suite](#verification).
- `tests/` covers the installer and individual shell, application and workflow contracts.

## Herdr terminal workflow

`config/herdr/config.toml` uses `Ctrl+z`, matching `.screenrc` and `.tmux.conf`.
Press the prefix, release it, then press the action key.
Herdr tabs serve as screen/tmux windows; Herdr's indexed tab jumps use 1-9.

| After `Ctrl+z` | Action |
| --- | --- |
| `c`, `n`, `p`, `1`-`9` | Create, cycle, or select a tab |
| `,`, `A` | Rename a tab (tmux / screen) |
| <code>&#124;</code> | Split side by side |
| `S` (Shift+s) | Split above/below |
| Arrow keys | Focus a pane |
| `o`, `Tab`; `Shift+Tab` | Cycle panes forward; backward |
| `z`, `r` | Zoom a pane; enter resize mode |
| `[`; `e` | Enter copy mode; open scrollback in `$EDITOR` |
| `k`; `&` | Close a pane; close a tab |
| `d` | Detach and leave programs running |
| `b`, `w`, `?` | Toggle sidebar, navigate workspaces, show active bindings |
| `O` | Jump to the visible notification's target |

The sidebar starts hidden, while a bottom tab/status row remains visible even
with one tab. It shows zoom state, the server hostname, and load averages.
Mouse pane selection, divider dragging, and scrolling remain enabled;
scrollback is retained up to 50 MB per pane, rather than a fixed number of lines.
New panes and tabs follow the source pane's working directory and start fish.
The Nord theme, in-app notifications, and muted sounds remain configured.

The configuration follows the official
[keybinding reference](https://herdr.dev/docs/config-reference/#keybindings) and
[UI configuration guide](https://herdr.dev/docs/configuration/#ui-and-sidebar).

## Herdr worktrees

Use `herdr-worktree feature/my-task` from a repository or one of its linked
worktrees to create and open `<primary-repo>/.worktrees/feature/my-task`.
The helper supports `--base`, `--label`, `--focus`, `--no-focus`, and
`--trust-repository`; Git and Herdr must be installed.
Ensure `.worktrees/` is ignored in each repository.

Herdr’s built-in sidebar creation still uses its global worktree directory.
This helper passes an explicit `--path` instead; `worktrees.directory` cannot
select each repository’s root dynamically.
Bare repositories and primary checkouts with a separate Git directory are unsupported.

## Manifest Format

The installer uses a tab-separated manifest with four columns:

```text
source<TAB>target<TAB>mode<TAB>when
```

Example:

```text
home/.bashrc	~/.bashrc	0644	always
home/.bashrc_remote	~/.bashrc	0644	remote
config/fish/config.fish	~/.config/fish/config.fish	0644	always
```

Column meanings:

- `source`: path inside the repository
- `target`: destination path on the target machine
- `mode`: octal file permissions to apply after installation
- `when`: one of `always`, `local`, or `remote`

## How `install` Works

`./install` selects ordinary files and Codex profiles from manifests.
Codex base configuration and working agreements are composed from named fragments.
See the [Codex configuration design](config/codex/README.md) for responsibilities, data flow, and preservation contracts.

1. Detect the execution context, load the requested manifests and validate their rows.
   Missing source/target fields, invalid modes or conditions, and duplicate target/condition pairs within one manifest stop the run.
2. Select matching rows by target. Higher layers win (`base < private < host`).
   Within a layer, an exact context wins over `always` regardless of row order.
   Apply `--only` after selection so a matching lower-layer source cannot bypass an override.
3. Read the selected files, compose fragments and snapshot target contents and permissions before the first write.
   Unreadable inputs and duplicate selected destinations stop the run here.
4. Preview and confirm changes in order: ordinary files (including composed settings), Codex base config, profiles, then `AGENTS.md`.
   Recheck each changed target before writing. A content or permission change since planning stops application.
   Existing files are backed up before installing the previewed bytes. A mode-only change leaves the content intact.
   Ordinary copies use the planned source timestamps and the manifest mode. Source extended attributes are outside the manifest contract.
5. For local workflow updates, [refresh the enabled plugin cache](#reusable-workflows-and-scripts), then report the run summary.

Generated-file previews show paths and changed/retained key names without printing values.
Confirmation accepts `y`, `n`, `q`, or `a` (all remaining changes); `--yes` skips prompts.
`--only` uses substring matching on source/target paths and generated fragments, including `config.private.local.toml`.
For example, `--only config.toml` includes the base config, profiles, and any ordinary manifest path containing that substring; `--only '~/.codex/config.toml'` selects just the base target.

Codex profile files such as `~/.codex/quick.config.toml`,
`~/.codex/deep.config.toml`, `~/.codex/subagent.config.toml`, and
`~/.codex/reviewer.config.toml` are standalone manifest-managed files.
They are not
embedded in generated `~/.codex/config.toml`, matching Codex `--profile`
behavior in current releases.

The fish wrapper forwards model and profile arguments unchanged.
For [DGX Spark inference with a local workspace](config/codex/README.md#local-codex-with-dgx-spark), use `codex-muse` or `codex-flint`.
Both launchers set `approvals_reviewer = "user"` for the session.
Raw `--oss` launches inherit the base automatic reviewer unless a profile or override changes it.

Model/profile roles, effort selection, launch examples, and deployed-profile
checks are maintained in
[Model selection and launch checks](config/codex/references/model-selection.md).
Use that reference when making a recommendation or constructing a launch command.
The [handoff template](config/codex/codex-handoff-prompt.md) records the resulting
profile, actual model ID, both efforts, selection reason, delegation authority,
and launch configuration checks separately. Confirm speed and permissions
when handing off. Persistent mode requires explicit approval for the task
even when the client offers it through `/goal`.

Normal Codex launches use automatic approval review with the `on-request`
approval policy and workspace permissions. These persistent settings provide
the same core preset as Codex 0.147.0's `--approve-for-me` flag across
interactive sessions, `codex exec`, and the `quick` and `deep` profiles, while
the shared `auto_review.policy` supplies the stricter authorization rules. The
flag is therefore redundant for ordinary launches using this configuration.
The TUI status line shows both the active permission and approval modes.

### Shared settings and private fragments

The following settings use a shared public source and an optional private fragment:

| Public source | Private fragment | Target |
| --- | --- | --- |
| `config/starship.toml` | `config/starship.private.toml` | `~/.config/starship.toml` |
| `config/Code/User/settings.json` | `config/Code/User/settings.private.json` | `~/.config/Code/User/settings.json` |

The fragments are read directly from the selected `--private` checkout; they need no manifest row.
Objects/tables merge recursively; private scalar values and arrays replace the corresponding public setting.
VS Code sources accept comments and trailing commas, while the composed output is JSON.
Starship output remains valid TOML, including array values and tables.
When composing settings, both source files are validated before any manifest write, and previews report paths without printing composed values.
The normal backup and file-mode rules still apply.
`--only` also accepts a private fragment's path.
A complete private or host manifest file for the same target retains its normal layer precedence.

`config/codex/AGENTS.common.md` is public and is generated even without `--private`.
The optional private `config/codex/AGENTS.local.extra.md` is appended only in local context.
An older private checkout's complete `AGENTS.common.md` remains a supported override during migration.

Shared Codex defaults keep tool output history bounded at 4000 tokens, disable
automatic plugin suggestions, and keep reasoning summaries concise. Automatic
compaction uses the active model's default threshold and counts total context
tokens. Experimental context management remains disabled.
Memory generation remains enabled but is disabled for turns with external
context and when rate-limit headroom is below 35 percent.

### Context Detection

Context detection is based on:

- `--context local|remote` when explicitly supplied
- otherwise `SSH_CONNECTION` or `SSH_TTY`
- otherwise `local`

That makes it possible to keep separate local and remote bash entry points:

- local: `home/.bashrc -> ~/.bashrc`
- remote: `home/.bashrc_remote -> ~/.bashrc`

The login profile loads `~/.shell_env` before sourcing the selected Bash entry point.
Local interactive Bash also loads it when started independently, so either route initializes NVM and `~/.local_env` once before handing off to fish.
The remote entry point keeps its separate Node/Codex lookup for non-interactive SSH commands.

### Host Detection

Host overlay loading is opt-in and only happens when `--hosts` is provided.

Host manifest selection is based on:

- `--host-name <name>` when explicitly supplied
- otherwise `socket.gethostname()`

That means:

- `--hosts /path/to/dotfiles-hosts --host-name h200` loads `manifest/h200.tsv`
- `--hosts /path/to/dotfiles-hosts` loads `manifest/<current-hostname>.tsv`

If `--hosts` is given and the resolved host manifest does not exist, `./install` exits with an error instead of silently ignoring the host layer.

### Backup Behavior

Existing files are copied to:

```text
~/.dotfiles-backup/<timestamp>/
```

before they are overwritten. New, unchanged and skipped targets need no backup.
A backup collision stops the write. A failure or quit can leave earlier writes in place.
Inspect the summary or failure report and backups before retrying.

### Preview and Summary Behavior

Ordinary text files show a unified diff. Binary files show a path notice. Composed settings and generated Codex files omit values.

Run summaries track:

- `applied`
- `skipped`
- `nochange`
- `overridden`

Dry runs do not write anything. They report what would be applied and show overridden lower-layer entries when relevant.

## Command Reference

### Dry-run the local base layer

```bash
./install --dry-run --context local
```

### Dry-run local with private overlay

```bash
./install --dry-run --context local --private ~/github/dotfiles-private
```

### Dry-run remote with private overlay

```bash
./install --dry-run --context remote --private ~/github/dotfiles-private
```

### Dry-run remote with private and host overlays

```bash
./install --dry-run --context remote \
  --private ~/github/dotfiles-private \
  --hosts ~/github/dotfiles-hosts \
  --host-name h200
```

### Apply interactively on a remote machine

```bash
./install --context remote --private ~/github/dotfiles-private
```

### Apply interactively with private and host overlays

```bash
./install --context remote \
  --private ~/github/dotfiles-private \
  --hosts ~/github/dotfiles-hosts
```

### Apply without prompting

```bash
./install --yes --context remote --private ~/github/dotfiles-private
```

### Apply without prompting with private and host overlays

```bash
./install --yes --context remote \
  --private ~/github/dotfiles-private \
  --hosts ~/github/dotfiles-hosts
```

### Limit the run to one file family

```bash
./install --dry-run --context local --only vimrc
./install --dry-run --context remote --only fish/conf.d
```

`--only` matches by substring against the manifest source path, target path, or a supported private fragment path.

Additional option notes:

- `--private`: path to the `dotfiles-private` repository root
- `--hosts`: path to the `dotfiles-hosts` repository root
- `--host-name`: optional host manifest name override; defaults to the current hostname
- `--host-name` requires `--hosts`
- `--hosts` fails if `manifest/<resolved-host>.tsv` does not exist

## Daily Workflow

### Update managed config and apply it locally

1. edit the source in the appropriate public, private, or host repository
2. update its manifest if you added a file
3. run a dry-run and inspect the proposed changes
4. run the relevant validation
5. apply the authorized changes and compare the deployed result with the source
6. commit when requested

### Update Working Agreements and their references

Common policy lives in `config/codex/AGENTS.common.md`. On-demand details live
in `config/codex/references/` and are copied to `~/.codex/references/` in both
local and remote contexts. See the [Codex document map](config/codex/README.md#working-agreements-and-references)
for responsibilities, source/target paths, composition, and failure contracts.
Use the existing `dotfiles-deploy` skill when available and this workflow for
generation/deployment; remote context does not require a local-only plugin.

For initial installation or a reference change, use two stages: references
first, then AGENTS. Keep the selected source checkout, context, private/host
overlays, target account, and HOME identical across both stages. Apply only
after explicit authorization for those targets. The following fish examples
run on the intended target; substitute the selected checkout and context.
For a sandbox verification, use an isolated HOME.

1. Select the inputs and dry-run the references. Add any applicable overlay
   arguments to `task_layers` (for example, `--private /path/to/private` and
   `--hosts /path/to/hosts --host-name target-host`). Leave it empty for base only.

   ```fish
   set -l task_source /path/to/selected/dotfiles-public
   set -l task_context local
   set -l task_layers
   "$task_source/install" --context "$task_context" $task_layers --dry-run --only config/codex/references/
   ```

2. Check that the plan selects all three intended references and their winning
   sources. Apply the authorized references, then inspect the exit status and
   summary. `applied` plus `nochange` must cover all three, with no skip or quit.

   ```fish
   "$task_source/install" --context "$task_context" $task_layers --only config/codex/references/
   ```

3. Verify all three targets are readable and match the selected sources and
   modes, then dry-run the same references again and require three `nochange`
   results. Resolve a missing/unreadable path, content mismatch, failure, skip,
   or quit before proceeding; exit status zero alone is insufficient.

   ```fish
   for task_reference in model-selection.md worktree-and-git.md execution-diagnostics.md
       if not test -r "$HOME/.codex/references/$task_reference"
           printf 'Missing or unreadable: %s\n' "$HOME/.codex/references/$task_reference"
       end
   end
   "$task_source/install" --context "$task_context" $task_layers --dry-run --only config/codex/references/
   ```

4. Only after the reference stage succeeds, dry-run AGENTS and inspect the
   selected common/local fragments. Apply it after that preview is accepted,
   and verify its content and relative reference links.

   ```fish
   "$task_source/install" --context "$task_context" $task_layers --dry-run --only AGENTS.md
   ```

   ```fish
   "$task_source/install" --context "$task_context" $task_layers --only AGENTS.md
   ```

`--only` remains substring selection on source/target/supported fragment paths.
Use `--only config/codex/references/` here: the broader `--only references/`
can also select local plugin resources. `--only AGENTS.md` selects AGENTS alone
and never auto-selects or verifies its references. The two-stage dependency is
a workflow requirement, not an automatic CLI block or rollback mechanism.
Ordinary payloads precede generated AGENTS in a full apply, but application is
not a multi-file transaction. Failure or quit can leave earlier writes in place;
skip is not successful application. Inspect the actual targets and backups
before recovery. Installing references does not migrate a legacy private common
override to the public agreements.

### Codex configuration preservation

The installer validates each selected Codex TOML before changing files and
retains only known runtime state from that same target: plugin, MCP server, and
marketplace entries; project trust; model migration state; and listed UI state.
Hook activation (`features.hooks`) and state (`hooks.state.<id>.enabled` and
`trusted_hash`) are retained per target;
hook event definitions must be present in the managed source to be accepted.
The field types follow the official
[Codex configuration schema](https://developers.openai.com/codex/config-schema.json).
Managed values win conflicts. Omitting a retained entry does not unregister it;
remove it through a separate explicit operation. Unknown existing keys,
malformed TOML, duplicate keys, and type conflicts stop the run before any
manifest write. Preview output reports file paths and status without printing
configuration values. Local and remote targets retain only their own state.
The base config, profiles, and AGENTS all recheck the planned content and mode, back up changed files, and replace them atomically while retaining existing permissions.
A skipped or unchanged file creates no backup; a file changed since planning stops application.
This is a per-file guarantee: a later failure reports already applied and pending targets plus the backup location; earlier files are not rolled back automatically.
Private and host manifest layers still select the managed source in the order
base, private, host. Config fragments are concatenated, so duplicate TOML keys
remain errors rather than overrides. The local private `deep.config.toml`
overlay keeps trust scoped to that profile. Keep its model, effort, and speed
aligned with the public profile because the overlay replaces the whole file.

Automatic review policy is a replacement policy rather than an addition to a
standard policy; its managed body is unchanged by this refresh. `fast_mode`
remains enabled and `service_tier = "fast"` selects Fast for the base and all
four managed OpenAI profiles. The default is GPT-6.3 Astra with medium effort
in normal and planning modes. Machine-wide workflow agreements live in the public
`config/codex/AGENTS.common.md`; private workflow routing remains in
`config/codex/AGENTS.local.extra.md`. Keep vendor skill caches unchanged so upstream
updates remain available.

### Reusable workflows and scripts

The public manifest deploys the generic `ryo-workflows` skills and their resources
to `~/plugins/ryo-workflows` in local context: dotfiles deployment, arXiv diff PDFs,
editable Typst figure bundles, Typst research report writing, revision, and review,
and travel reservation Markdown to ICS conversion.
The private layer adds repository-specific skills and retains its existing marketplace
registration, plugin ID, and enablement. Update both source checkouts together.
Public-only users can register and enable the deployed plugin through their local plugin setup.
Local installs selecting `~/plugins/ryo-workflows/` automatically refresh and verify the
Codex cache for an enabled plugin with a single local registration pointing to that directory.
The [read-only comparison](config/codex/plugins/ryo-workflows/README.md#source-and-deployment)
and refresh use the same registration and regular-file checks.
An ambiguous registration skips refresh. A linked or unreadable payload cannot pass verification.
Dry-run previews the refresh; remote or unrelated installs do not run it.
For a scoped local update of the combined plugin:

```fish
./install --context local --private ../dotfiles-private --only plugins/ryo-workflows/ --yes
```

Use `--dry-run` first to inspect the selected files and refresh command.
If refreshing fails, the installer returns an error and leaves the deployed files in place;
resolve the CLI/registration problem and rerun the same command.
Start a new Codex session to verify discovery.
Do not also install these skills under `~/.codex/skills/`; preserve that directory for
standalone skills and Codex-managed `.system/` entries.

VS Code keybindings, extension IDs, and the two managed UI visibility keys are public.
The public manifest also installs `ui-state.json` and `restore-ui-state.py` together under
`~/.config/Code/`. Close VS Code before running the deployed helper with `--apply`;
without that flag it only previews changes. The full state database is not distributed.
The shared Julia formatter command expects `jlfmt` on `PATH`; a private settings fragment
can select a specific executable and environment.

`workbook-dashboard-launch --workbook PATH [--log PATH] [--pause]` runs from a dashboard
repository that provides `npm run simple:import` and `npm run dev`.
It imports the selected workbook with `--replace`, starts the server only after successful
import, and returns the failing import or server exit status.
Workbook names, project navigation, and terminal-specific pause/log choices belong to the caller.
The private StreamController launcher supplies those choices.

### Add a new public file

1. decide whether the file belongs in `home/` or `config/`
2. add the file to this repository
3. add one row to `manifest/base.tsv`
4. choose the correct `when` value
5. run:

```bash
./install --dry-run --context local --only <pattern>
python3 -m unittest discover -s tests -v
```

### Move a file to the private layer

If a file should no longer be public:

1. remove it from `dotfiles-public`
2. add it to `dotfiles-private`
3. add or update the row in `dotfiles-private/manifest/private.tsv`
4. verify with:

```bash
./install --dry-run --context local --private ~/github/dotfiles-private
```

## Public vs Private vs Host-Specific

Use this rule of thumb:

- `dotfiles-public`
  Settings that are safe to publish and broadly reusable
- `dotfiles-private`
  Non-public values and settings that identify personal paths, projects, or connections
- `dotfiles-hosts`
  Overrides that should apply only to one named host

Examples of things that belong in `dotfiles-private`:

- Codex trust decisions for personal project paths and local plugin registration
- Starship substitutions for personal directory names
- editor commands that name personal executables and personal word dictionaries
- StreamController launch inputs, project paths, connection targets, and device IDs

Personal preferences such as colors, keybindings, generic shell initialization, aliases,
and reusable scripts can be public when their contents are safe to publish.
The `local`/`remote` manifest condition selects an execution context independently of visibility.
Host OS security profiles and machine-specific setup remain separate from the shared home settings.

Examples of things that may eventually belong in `dotfiles-hosts`:

- hostname-specific environment variables
- GPU or CUDA toolchain setup that differs by machine
- shell config that should exist on `h200` but not elsewhere

## Remote Hosts

The current operational target set is:

- `h200`
- `Reshiram`
- `Zekrom`

Today, these hosts share the same base and private layers by default.
Host-specific manifests in `dotfiles-hosts` are opt-in and are only loaded when `--hosts` is provided.

For now, the recommended remote workflow is:

1. log into the remote machine
2. clone or update `dotfiles-public` under `~/github/dotfiles-public`
3. clone or update `dotfiles-private` under `~/github/dotfiles-private`
4. clone or update `dotfiles-hosts` under `~/github/dotfiles-hosts`
5. run:

```bash
./install --dry-run --context remote \
  --private ~/github/dotfiles-private \
  --hosts ~/github/dotfiles-hosts \
  --host-name "$(hostname)"
./install --context remote \
  --private ~/github/dotfiles-private \
  --hosts ~/github/dotfiles-hosts \
  --host-name "$(hostname)"
```

## Verification

The current test suite is plain `unittest`:

```bash
python3 -m unittest discover -s tests -v
```

Useful spot checks:

```bash
./install --dry-run --context local
./install --dry-run --context remote --private ~/github/dotfiles-private
./install --dry-run --context remote --private ~/github/dotfiles-private --hosts ~/github/dotfiles-hosts --host-name h200
```

## Safety Notes

- Check all selected paths, especially absolute paths in companion manifests. For isolated apply tests use the public base or fixtures with destinations inside the test directory.
- `--yes` skips prompts. Use it only after a dry-run you trust.
- `docs/` is intentionally not part of the normal committed content in this repository during design/plan work.
- `--hosts` is strict: if the resolved host manifest is missing, the command exits with an error.

## Current Limitations

- The installer keeps selected file contents in memory for the run. It is intended for small configuration files.
- Ordinary files are updated in place. Generated Codex files use atomic replacement. There is no multi-file transaction.

## Related Repositories

- `dotfiles-public`: public base layer
- `dotfiles-private`: private overlay
- `dotfiles-hosts`: host-specific overlay stubs
