from dataclasses import dataclass

from dotfiles_installer.manifest import ManifestEntry

LAYER_ORDER = {"base": 0, "private": 1, "host": 2}


@dataclass(frozen=True)
class PlanReport:
    selected: dict[str, ManifestEntry]
    overridden: dict[str, tuple[ManifestEntry, ...]]


def build_plan_report(entries: list[ManifestEntry], context: str) -> PlanReport:
    def priority(entry: ManifestEntry) -> tuple[int, bool]:
        return LAYER_ORDER[entry.layer], entry.when == context

    selected: dict[str, ManifestEntry] = {}
    overridden: dict[str, list[ManifestEntry]] = {}
    for entry in entries:
        if entry.when not in ("always", context):
            continue
        current = selected.get(entry.target)
        if current is None:
            selected[entry.target] = entry
            continue
        losers = overridden.setdefault(entry.target, [])
        if priority(entry) > priority(current):
            losers.append(current)
            selected[entry.target] = entry
        else:
            losers.append(entry)
    return PlanReport(
        selected=selected,
        overridden={target: tuple(entries) for target, entries in overridden.items()},
    )


def build_plan(entries: list[ManifestEntry], context: str) -> dict[str, ManifestEntry]:
    return build_plan_report(entries, context).selected
