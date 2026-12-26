from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ManifestEntry:
    layer: str
    source: str
    target: str
    mode: str
    when: str


def load_manifest(path: Path, layer: str) -> list[ManifestEntry]:
    entries: list[ManifestEntry] = []
    seen: set[tuple[str, str]] = set()
    for line_number, raw_line in enumerate(path.read_text(encoding="utf-8").splitlines(), start=1):
        if not raw_line.strip() or raw_line.lstrip().startswith("#"):
            continue
        parts = raw_line.split("\t")
        location = f"Malformed manifest row in {path} at line {line_number}"
        if len(parts) != 4:
            raise ValueError(f"{location}: expected 4 tab-separated columns, got {len(parts)}")
        source, target, mode, when = parts
        if not source or not target:
            raise ValueError(f"{location}: source and target are required")
        if when not in {"always", "local", "remote"}:
            raise ValueError(f"{location}: expected always, local or remote")
        try:
            permissions = int(mode, 8)
        except ValueError:
            raise ValueError(f"{location}: expected an octal mode") from None
        if not 0 <= permissions <= 0o7777:
            raise ValueError(f"{location}: invalid file mode")
        if (target, when) in seen:
            raise ValueError(f"ambiguous duplicate target in {path}: {target} for when {when}")
        seen.add((target, when))
        entries.append(ManifestEntry(layer, source, target, mode, when))
    return entries
