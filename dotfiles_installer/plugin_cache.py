"""Identify, compare and refresh the enabled local workflow plugin."""
import hashlib
import json
import os
import stat
import subprocess
from pathlib import Path

from dotfiles_installer.toml_values import tomllib

PLUGIN_NAME = "ryo-workflows"
PLUGIN_TARGET = f"~/plugins/{PLUGIN_NAME}/"


def check_path(path: Path) -> None:
    for part in reversed((path, *path.parents)):
        if part.is_symlink():
            raise ValueError("unsafe path")


def inventory(root: Path, label: str, skipped: dict[str, list[str]]) -> dict[str, bytes]:
    """Read regular files only. Record inaccessible or unexpected nodes separately."""
    files = {}

    def visit(path):
        try:
            mode = path.lstat().st_mode
            if stat.S_ISDIR(mode):
                if path == root or path.name != "__pycache__":
                    for child in path.iterdir():
                        visit(child)
                return
            if path != root and stat.S_ISREG(mode):
                files[str(path.relative_to(root))] = hashlib.sha256(path.read_bytes()).digest()
                return
        except OSError:
            pass
        skipped.setdefault(label, []).append(str(path.relative_to(root)))

    try:
        check_path(root.parent)
    except (OSError, ValueError):
        skipped[label] = ["."]
    else:
        visit(root)
    return files


def registered_marketplace(home: Path, deployed: Path) -> tuple[str | None, str]:
    """Identify a unique enabled local registration, or explain why it is absent."""
    market = home / ".agents/plugins/marketplace.json"
    config = home / ".codex/config.toml"
    for path in (market, config):
        check_path(path)
        if not path.is_file():
            return None, "missing registration or config"
    data = json.loads(market.read_text(encoding="utf-8"))
    name = data["name"]
    if not name or name in {".", ".."} or Path(name).name != name:
        raise ValueError("invalid marketplace")
    sources = [p["source"] for p in data.get("plugins", []) if p.get("name") == PLUGIN_NAME]
    if (len(sources) != 1 or sources[0].get("source") != "local"
            or home / sources[0]["path"] != deployed):
        return None, "registration does not uniquely identify this deployment"
    if tomllib is None:
        raise ValueError("Workflow plugin cache verification requires Python 3.11 or newer (tomllib)")
    settings = tomllib.loads(config.read_text(encoding="utf-8"))
    if settings.get("plugins", {}).get(f"{PLUGIN_NAME}@{name}", {}).get("enabled") is not True:
        return None, "plugin disabled or absent"
    check_path(deployed)
    check_path(home / ".codex/plugins/cache" / name / PLUGIN_NAME)
    return name, ""


def refresh_workflows_cache(home: Path, *, dry_run: bool) -> str:
    """Only refresh an already-enabled plugin registered from our local payload."""
    deployed = home / PLUGIN_TARGET.removeprefix("~/")
    name, reason = registered_marketplace(home, deployed)
    if name is None:
        return f"plugin cache skipped: {reason}"
    plugin_id = f"{PLUGIN_NAME}@{name}"
    command = ["codex", "plugin", "add", plugin_id, "--json"]
    if dry_run:
        return "would refresh plugin cache: " + " ".join(command)
    result = subprocess.run(
        command, check=True, capture_output=True, text=True, timeout=60,
        env=dict(os.environ, CODEX_HOME=str(home / ".codex")),
    )
    installed = json.loads(result.stdout)
    cache = Path(installed["installedPath"])
    expected_parent = home / ".codex/plugins/cache" / name / PLUGIN_NAME
    if installed.get("pluginId") != plugin_id or cache.parent != expected_parent or cache.name == "..":
        raise ValueError("Codex returned an unexpected plugin cache target")
    skipped = {}
    source_files = inventory(deployed, "deployment", skipped)
    cache_files = inventory(cache, "cache", skipped)
    if skipped or not source_files or source_files != cache_files:
        raise ValueError(f"plugin cache differs from deployed files: {cache}")
    return f"plugin cache verified: {plugin_id} ({len(source_files)} files); start a new Codex session"
