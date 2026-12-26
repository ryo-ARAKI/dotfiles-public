from __future__ import annotations

from difflib import unified_diff

from dotfiles_installer.apply import EntryPlan
from dotfiles_installer.manifest import ManifestEntry


def render_entry_preview(plan: EntryPlan, *, dry_run: bool) -> str:
    entry = plan.entry
    source = f"{entry.source} + {plan.fragment}" if plan.fragment else entry.source
    label = f"{entry.layer}: {source} -> {entry.target}"
    if dry_run or plan.fragment:
        status = "would apply" if plan.needs_change else "nochange"
        return f"{status}: {label}"
    if not plan.needs_change:
        return f"{label}\nNo changes needed"

    try:
        desired = plan.content.decode("utf-8")
        current = plan.snapshot.decode("utf-8") if plan.snapshot is not None else None
    except UnicodeDecodeError:
        diff = f"Binary file: {entry.target} <- {entry.source}"
    else:
        diff = render_text_diff(entry.target, entry.source, current, desired)
    if plan.content == plan.snapshot:
        diff += f"\nMode change: {plan.snapshot_mode:04o} -> {int(entry.mode, 8):04o}"
    return f"{label}\n{diff}"


def summarize_overridden_line(entry: ManifestEntry) -> str:
    return f"overridden: {entry.layer}: {entry.source} -> {entry.target}"


def summarize_generated_line(label: str, source: str, target: str, *, status: str) -> str:
    return f"{status}: {label}: {source} -> {target}"


def render_text_diff(target_label: str, source_label: str, current_text: str | None, source_text: str) -> str:
    if current_text is None:
        current_lines: list[str] = []
        header = [f"New file: {target_label}"]
        from_label = "/dev/null"
    else:
        current_lines = current_text.splitlines(keepends=True)
        header = []
        from_label = target_label
    source_lines = source_text.splitlines(keepends=True)
    diff = list(
        unified_diff(
            current_lines,
            source_lines,
            fromfile=from_label,
            tofile=source_label,
            lineterm="",
        )
    )
    return "\n".join(header + (diff or ["No content changes"]))


def summarize_run(applied: int, skipped: int, nochange: int, overridden: int, dry_run: bool) -> str:
    label = "Dry run summary" if dry_run else "Summary"
    return f"{label}: applied={applied} skipped={skipped} nochange={nochange} overridden={overridden}"
