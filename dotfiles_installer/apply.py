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
    source_times: tuple[int, int] | None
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
        mode = int(self.entry.mode, 8)
        if self.content != self.snapshot:
            # Restrict access before writing private bytes, even if a later step fails.
            flags = os.O_WRONLY
            if self.snapshot is None:
                flags |= os.O_CREAT | os.O_EXCL
            with os.fdopen(os.open(self.target_path, flags, 0o600), "wb") as stream:
                if self.snapshot_mode is not None and self.snapshot_mode & ~mode:
                    os.fchmod(stream.fileno(), self.snapshot_mode & mode)
                stream.truncate()
                stream.write(self.content)
            if self.source_times is not None:
                os.utime(self.target_path, ns=self.source_times)
        self.target_path.chmod(mode)
        return backup


def plan_entry(entry: ManifestEntry, repo_root: Path, *, content: bytes | None = None,
               fragment: str | None = None) -> EntryPlan:
    times = None
    if content is None:
        with (repo_root / entry.source).open("rb") as stream:
            content = stream.read()
            info = os.fstat(stream.fileno())
            times = info.st_atime_ns, info.st_mtime_ns
    target = Path(entry.target).expanduser()
    return EntryPlan(entry, target, times, content, *snapshot(target), fragment)


def apply_entry(entry: ManifestEntry, repo_root: Path, backup_root: Path, *, content: bytes | None = None) -> Path:
    return plan_entry(entry, repo_root, content=content).apply(backup_root)
