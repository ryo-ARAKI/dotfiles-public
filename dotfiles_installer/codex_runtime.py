from __future__ import annotations

import os
import re
import tempfile
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from dotfiles_installer.apply import backup_target, snapshot
from dotfiles_installer.toml_values import quote, toml_value, tomllib


# Whole named tables are retained. Other runtime-owned state is limited to
# the typed leaves below and their parent tables. '*' masks a dynamic ID.
_PRESERVE_TABLES = {"plugins", "mcp_servers", "marketplaces"}
_STATE_TYPES = {
    ("features", "hooks"): (bool,),
    ("hooks", "state", "*", "enabled"): (bool,),
    ("hooks", "state", "*", "trusted_hash"): (str,),
    ("projects", "*", "trust_level"): (str,),
    ("notice", "hide_rate_limit_model_nudge"): (bool,),
    ("notice", "model_migrations", "*"): (str,),
    ("tui", "screen_reader_detection_done"): (bool,),
    ("tui", "recap_2026_seen"): (bool,),
    ("tui", "model_availability_nux", "*"): (bool, int),
    ("desktop", "followUpQueueMode"): (str,),
    ("desktop", "migratedFollowUpQueueToSteer"): (bool,),
    ("desktop", "conversationDetailMode"): (str,),
}
_STATE_TABLES = {path[:i] for path in _STATE_TYPES for i in range(1, len(path))}
_NAMED_ENTRIES = {(name,) for name in _PRESERVE_TABLES} | {
    path[:path.index("*")] for path in _STATE_TYPES if "*" in path
}
# Remove retired defaults unless a managed source explicitly sets them.
_RETIRED_MANAGED_SETTINGS = {("model_auto_compact_token_limit",)}


@dataclass(frozen=True)
class CodexFilePlan:
    content: str
    source_label: str
    target_path: Path
    target_label: str
    snapshot: bytes | None
    snapshot_mode: int | None
    preserved_keys: tuple[str, ...] = ()
    changed_keys: tuple[str, ...] = ()


def _loads(text: str, *, what: str) -> dict[str, Any]:
    if tomllib is None:
        raise ValueError("Codex config retention requires Python 3.11 or newer (tomllib)")
    try:
        return tomllib.loads(text)
    except ValueError:
        # Parser exceptions can include source text; never echo config values.
        raise ValueError(f"Cannot safely parse {what}: invalid or duplicate TOML key") from None


def _validate_state(path: tuple[str, ...], value: Any) -> None:
    if path[0] in _PRESERVE_TABLES:
        if len(path) > 2:
            return
        expected = (dict,)
    elif path in _STATE_TABLES:
        expected = (dict,)
    elif path in _STATE_TYPES:
        expected = _STATE_TYPES[path]
    else:
        raise ValueError(f"Unclassified existing Codex setting: {'.'.join(path)}")
    if type(value) not in expected:
        raise ValueError(f"Codex config type conflict at {'.'.join(path)}")


def _merge(managed: dict, existing: dict, path: tuple[str, ...],
           preserved: set[str], changed: set[str]) -> dict:
    result = {}
    for key, value in managed.items():
        child = (*path, "*" if path in _NAMED_ENTRIES else key)
        old = existing.get(key)
        if key in existing and type(old) is not type(value):
            raise ValueError(f"Codex config type conflict at {'.'.join(child)}")
        if isinstance(value, dict):
            result[key] = _merge(value, old or {}, child, preserved, changed)
        else:
            result[key] = value
            if old != value:
                changed.add(".".join(child))

    for key, value in existing.items():
        if key in managed:
            continue
        child = (*path, "*" if path in _NAMED_ENTRIES else key)
        if child in _RETIRED_MANAGED_SETTINGS:
            changed.add(".".join(child))
            continue
        _validate_state(child, value)
        if isinstance(value, dict):
            result[key] = _merge({}, value, child, preserved, changed)
        else:
            result[key] = value
            preserved.add(".".join(child))
    return result


def _toml_key(key: str) -> str:
    return key if re.fullmatch(r"[A-Za-z_-][A-Za-z0-9_-]*", key) else quote(key)


def _dumps(data: dict[str, Any]) -> str:
    lines: list[str] = []

    def emit(table: dict[str, Any], path: tuple[str, ...]) -> None:
        if path:
            if lines:
                lines.append("")
            lines.append("[" + ".".join(_toml_key(part) for part in path) + "]")
        for key, value in table.items():
            if not isinstance(value, dict):
                lines.append(f"{_toml_key(key)} = {toml_value(value)}")
        for key, value in table.items():
            if isinstance(value, dict):
                emit(value, (*path, key))

    emit(data, ())
    return "\n".join(lines) + "\n"


def plan_codex_file(
    content: str,
    *,
    target_path: Path,
    source_label: str,
    target_label: str,
) -> CodexFilePlan:
    """Snapshot a generated file without interpreting its contents."""
    try:
        current, mode = snapshot(target_path)
    except OSError:
        raise ValueError(f"Cannot safely read Codex target: {target_label}") from None
    return CodexFilePlan(content, source_label, target_path, target_label, current, mode)


def plan_codex_runtime(
    content: str,
    *,
    target_path: Path,
    source_label: str,
    target_label: str,
) -> CodexFilePlan:
    managed = _loads(content, what="managed config")
    plan = plan_codex_file(
        content, target_path=target_path, source_label=source_label, target_label=target_label,
    )
    existing = _loads(plan.snapshot.decode("utf-8"), what="existing config") if plan.snapshot is not None else {}
    preserved: set[str] = set()
    changed: set[str] = set()
    merged = _merge(managed, existing, (), preserved, changed)
    if merged != managed:
        content = _dumps(merged)
        _loads(content, what="merged config")
    return replace(
        plan,
        content=content,
        preserved_keys=tuple(sorted(preserved)),
        changed_keys=tuple(sorted(changed)),
    )


def apply_codex_file(plan: CodexFilePlan, *, backup_root: Path, dry_run: bool) -> str:
    try:
        current, current_mode = snapshot(plan.target_path)
    except OSError:
        raise ValueError(f"Cannot safely recheck Codex target: {plan.target_label}") from None
    if current != plan.snapshot or current_mode != plan.snapshot_mode:
        raise ValueError(f"Codex target changed after planning; replan before applying: {plan.target_label}")
    content = plan.content.encode("utf-8")
    if current == content:
        return "nochange"
    if dry_run:
        return "would_apply"

    plan.target_path.parent.mkdir(parents=True, exist_ok=True)
    backup_target(plan.target_path, backup_root, exists=current is not None)

    mode = current_mode & 0o777 if current_mode is not None else 0o644
    fd, temporary_name = tempfile.mkstemp(prefix=f".{plan.target_path.name}.", dir=plan.target_path.parent)
    temporary = Path(temporary_name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(content)
            stream.flush()
            os.fsync(stream.fileno())
        temporary.chmod(mode)
        os.replace(temporary, plan.target_path)
    except Exception:
        try:
            temporary.unlink(missing_ok=True)
        except OSError:
            pass
        raise
    return "applied"
