"""File snapshots and ordinary manifest writes."""
import os
import shutil
import stat
from dataclasses import dataclass
from pathlib import Path

from dotfiles_installer.manifest import ManifestEntry


def snapshot(path: Path) -> tuple[bytes | None, int | None]:
    try:
        with path.open("rb") as stream:
            return stream.read(), stat.S_IMODE(os.fstat(stream.fileno()).st_mode)
    except FileNotFoundError:
        return None, None


def backup_target(path: Path, backup_root: Path, *, exists: bool) -> Path:
    backup = backup_root / path.relative_to(path.anchor)
    if exists:
        backup.parent.mkdir(parents=True, exist_ok=True)
        backup.touch(mode=0o600, exist_ok=False)
        try:
            shutil.copy2(path, backup)
        except OSError:
            backup.unlink(missing_ok=True)
            raise
    return backup


@dataclass(frozen=True)
class EntryPlan:
    entry: ManifestEntry
    target_path: Path
    source_path: Path | None
    content: bytes
    snapshot: bytes | None
    snapshot_mode: int | None
    fragment: str | None

    @property
    def target_label(self) -> str:
        return self.entry.target

    @property
    def needs_change(self) -> bool:
        return self.content != self.snapshot or int(self.entry.mode, 8) != self.snapshot_mode

    def apply(self, backup_root: Path) -> Path:
        if snapshot(self.target_path) != (self.snapshot, self.snapshot_mode):
            raise ValueError(f"Target changed after planning: {self.target_label}")
        self.target_path.parent.mkdir(parents=True, exist_ok=True)
        backup = backup_target(self.target_path, backup_root, exists=self.snapshot is not None)
        if self.content != self.snapshot:
            self.target_path.write_bytes(self.content)
            if self.source_path is not None:
                shutil.copystat(self.source_path, self.target_path)
        self.target_path.chmod(int(self.entry.mode, 8))
        return backup


def plan_entry(entry: ManifestEntry, repo_root: Path, *, content: bytes | None = None,
               fragment: str | None = None) -> EntryPlan:
    source = None
    if content is None:
        source = repo_root / entry.source
        content = source.read_bytes()
    target = Path(entry.target).expanduser()
    return EntryPlan(entry, target, source, content, *snapshot(target), fragment)


def apply_entry(entry: ManifestEntry, repo_root: Path, backup_root: Path, *, content: bytes | None = None) -> Path:
    return plan_entry(entry, repo_root, content=content).apply(backup_root)
