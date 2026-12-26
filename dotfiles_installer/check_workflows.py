"""Read-only comparison of the local workflow manifests, deployment and cache."""
import argparse
import json
from pathlib import Path

from .manifest import load_manifest
from .planner import build_plan
from .plugin_cache import PLUGIN_NAME, PLUGIN_TARGET, check_path, inventory, registered_marketplace

SOURCE = Path("config/codex/plugins") / PLUGIN_NAME


def _compare(expected, actual):
    common = expected.keys() & actual.keys()
    different = sorted(key for key in common if expected[key] != actual[key])
    return dict(same=len(common) - len(different), different=different,
                missing=sorted(expected.keys() - actual.keys()), extra=sorted(actual.keys() - expected.keys()))


def _registered_cache(home, deployed, report):
    name, reason = registered_marketplace(home, deployed)
    if name is None:
        report["unverified"] = reason
        return None
    parent = home / ".codex/plugins/cache" / name / PLUGIN_NAME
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
        check_path(path)
        if not path.is_file():
            raise ValueError("missing manifest")
        rows = load_manifest(path, layer)
        entries.extend(rows)
        sources[layer] = inventory(root / SOURCE, layer, skipped)
        declared = {}
        for target, row in build_plan(rows, "local").items():
            if target.startswith(PLUGIN_TARGET) or Path(row.source).is_relative_to(SOURCE):
                key = target.removeprefix(PLUGIN_TARGET)
                if (not target.startswith(PLUGIN_TARGET) or not key or Path(key).is_absolute()
                        or ".." in Path(key).parts or row.source != str(SOURCE / key)):
                    raise ValueError("unexpected workflow mapping")
                declared[key] = sources[layer].get(key)
        manifests[layer] = _compare(declared, sources[layer])

    expected, owners = {}, {}
    for target, row in build_plan(entries, "local").items():
        if target.startswith(PLUGIN_TARGET):
            key = target.removeprefix(PLUGIN_TARGET)
            expected[key] = sources[row.layer].get(key)
            if key in {"README.md", ".codex-plugin/plugin.json"}:
                owners[key] = row.layer

    deployed = home / PLUGIN_TARGET.removeprefix("~/")
    actual = inventory(deployed, "deployment", skipped)
    report = dict(manifest=manifests, owners=owners, skipped=skipped,
                  deployment=_compare(expected, actual), cache=None)
    try:
        cache = _registered_cache(home, deployed, report)
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        report["unverified"] = "unreadable or unsafe registration, config or cache"
    else:
        if cache is not None:
            report["cache"] = _compare(actual, inventory(cache, "cache", skipped))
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
