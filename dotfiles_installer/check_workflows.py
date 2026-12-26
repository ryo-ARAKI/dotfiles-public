"""Read-only comparison of the local workflow manifests, deployment and cache."""
import argparse
import hashlib
import json
import tomllib
from pathlib import Path

from .manifest import load_manifest
from .planner import build_plan_report
from .plugin_cache import PLUGIN_NAME, PLUGIN_TARGET

SOURCE = Path("config/codex/plugins") / PLUGIN_NAME


def _check_path(path):
    for part in reversed((path, *path.parents)):
        if part.is_symlink():
            raise ValueError("unsafe path")


def _inventory(root, label, skipped):
    """Read regular files only. Record inaccessible or unexpected nodes separately."""
    files = {}

    def visit(path):
        try:
            if not path.is_symlink():
                if path.is_dir():
                    for child in path.iterdir():
                        if child.name == "__pycache__" and not child.is_symlink() and child.is_dir():
                            continue
                        visit(child)
                    return
                if path != root and path.is_file():
                    files[str(path.relative_to(root))] = hashlib.sha256(path.read_bytes()).digest()
                    return
        except OSError:
            pass
        skipped.setdefault(label, []).append(str(path.relative_to(root)))

    try:
        _check_path(root.parent)
    except (OSError, ValueError):
        skipped[label] = ["."]
    else:
        visit(root)
    return files


def _compare(expected, actual):
    common = expected.keys() & actual.keys()
    different = sorted(key for key in common if expected[key] != actual[key])
    return dict(same=len(common) - len(different), different=different,
                missing=sorted(expected.keys() - actual.keys()), extra=sorted(actual.keys() - expected.keys()))


def _registered_cache(home, deployed, report):
    market = home / ".agents/plugins/marketplace.json"
    config = home / ".codex/config.toml"
    for path in (market, config):
        _check_path(path)
        if not path.is_file():
            report["unverified"] = "missing registration or config"
            return None
    data = json.loads(market.read_text(encoding="utf-8"))
    name = data["name"]
    if not name or name in {".", ".."} or Path(name).name != name:
        raise ValueError("invalid marketplace")
    sources = [p["source"] for p in data["plugins"] if p["name"] == PLUGIN_NAME]
    if (len(sources) != 1 or sources[0].get("source") != "local"
            or home / sources[0]["path"] != deployed):
        report["unverified"] = "registration does not uniquely identify this deployment"
        return None
    settings = tomllib.loads(config.read_text(encoding="utf-8"))
    if settings.get("plugins", {}).get(f"{PLUGIN_NAME}@{name}", {}).get("enabled") is not True:
        report["unverified"] = "plugin disabled or absent"
        return None
    parent = home / ".codex/plugins/cache" / name / PLUGIN_NAME
    _check_path(parent)
    candidates = sorted(parent.iterdir()) if parent.is_dir() else []
    report["candidates"] = [p.name for p in candidates]
    if len(candidates) != 1 or candidates[0].is_symlink() or not candidates[0].is_dir():
        report["unverified"] = "no unique cache directory"
        return None
    return candidates[0]


def inspect_workflows(base, home, private=None):
    roots = {"base": base}
    if private is not None:
        roots["private"] = private
    entries, sources, skipped, manifests = [], {}, {}, {}
    for layer, root in roots.items():
        path = root / f"manifest/{layer}.tsv"
        _check_path(path)
        if not path.is_file():
            raise ValueError("missing manifest")
        rows = load_manifest(path, layer)
        entries.extend(rows)
        inventory = _inventory(root / SOURCE, layer, skipped)
        sources[layer] = inventory
        declared = {}
        for target, row in build_plan_report(rows, "local").selected.items():
            if target.startswith(PLUGIN_TARGET) or Path(row.source).is_relative_to(SOURCE):
                key = target.removeprefix(PLUGIN_TARGET)
                if (not target.startswith(PLUGIN_TARGET) or not key or Path(key).is_absolute()
                        or ".." in Path(key).parts or row.source != str(SOURCE / key)):
                    raise ValueError("unexpected workflow mapping")
                declared[key] = inventory.get(key)
        manifests[layer] = _compare(declared, inventory)

    expected, owners = {}, {}
    for target, row in build_plan_report(entries, "local").selected.items():
        if target.startswith(PLUGIN_TARGET):
            key = target.removeprefix(PLUGIN_TARGET)
            expected[key] = sources[row.layer].get(key)
            if key in {"README.md", ".codex-plugin/plugin.json"}:
                owners[key] = row.layer

    deployed = home / PLUGIN_TARGET.removeprefix("~/")
    actual = _inventory(deployed, "deployment", skipped)
    report = dict(manifest=manifests, owners=owners, skipped=skipped,
                  deployment=_compare(expected, actual), cache=None)
    try:
        cache = _registered_cache(home, deployed, report)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        report["unverified"] = "unreadable or unsafe registration, config or cache"
    else:
        if cache is not None:
            report["cache"] = _compare(actual, _inventory(cache, "cache", skipped))
    comparisons = [*manifests.values(), report["deployment"], report["cache"]]
    report["ok"] = bool(expected) and not skipped and all(
        diff and not (diff["different"] or diff["missing"] or diff["extra"]) for diff in comparisons
    )
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--private", type=Path, help="optional private checkout")
    parser.add_argument("--home", type=Path, default=Path.home(), help="target home directory")
    args = parser.parse_args()
    try:
        report = inspect_workflows(Path(__file__).absolute().parents[1], args.home.absolute(), args.private)
    except (OSError, ValueError):
        report = {"ok": False, "unverified": "check workflow manifests and source paths"}
    print(json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
