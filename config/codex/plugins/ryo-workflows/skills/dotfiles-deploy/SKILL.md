---
name: dotfiles-deploy
description: Generate managed dotfiles, select host overlays, or prepare and apply a scoped local or remote deployment. Not for ordinary source edits or configuration reviews.
---

# Dotfiles Deploy Workflow

## Scope

Use this when generating configuration, selecting overlays, or applying the user's dotfiles stack. A configuration review or ordinary source edit alone does not require deployment steps.

## Source And Generation

- Use the selected source checkouts or worktrees, not an assumed primary checkout. Include applicable overlays in order: base, private, host; check local-only fragments when they affect generation.
- Read the relevant README section when generation or deployment behavior is unclear. Inspect generated output for the requested targets; generation alone does not authorize writing deployed files.
- Edit managed sources rather than generated live files. Compare the candidate with the deployed target before apply; preserve unrelated app-managed settings instead of replacing them with a partial generated configuration.
- For the local workflow plugin, use the read-only comparison in the selected public checkout's `config/codex/plugins/ryo-workflows/README.md` (Source and deployment). Check source coverage, selected layers, deployed files and cache separately.

## Apply

- For a remote target, establish the intended account, home, and checkout type before constructing commands. Select host manifests with explicit `--host-name`; avoid accidental local expansion inside SSH commands.
- Dry-run the requested targets with the installer from the selected public checkout. Check the listed paths against the request. If the filter includes unintended targets, narrow it and repeat the dry-run. Apply only to the authorized targets, then dry-run the same targets again to verify convergence. Service reloads and remote deployment need their own applicable authorization.

## Scoped Dry-run Examples

Substitute the absolute path to the selected public checkout and the applicable layer paths. `--only` matches substrings of manifest source and target paths and supported private fragment paths. Use the example for the intended context, and run the remote-context example on the intended host.

```text
"<public-checkout>/install" --dry-run --context local --private <private-checkout> --only <target-filter>
"<public-checkout>/install" --dry-run --context remote --private <private-checkout> --hosts <hosts-checkout> --host-name <host> --only <target-filter>
```
