from __future__ import annotations

from dataclasses import dataclass

from .catalog import Skill


class ResolutionError(ValueError):
    pass


@dataclass(frozen=True)
class Recommendation:
    name: str
    score: int
    reasons: tuple[str, ...]
    install: str


def recommend(catalog: dict[str, Skill], tags: set[str]) -> list[Recommendation]:
    results: list[Recommendation] = []
    for skill in catalog.values():
        matched = sorted(tags & set(skill.tags))
        if matched:
            results.append(Recommendation(skill.name, len(matched), tuple(matched), skill.install))
    return sorted(results, key=lambda item: (-item.score, item.name))


def resolve(catalog: dict[str, Skill], selected: list[str]) -> list[Skill]:
    unknown = set(selected) - set(catalog)
    if unknown:
        raise ResolutionError(f"unknown skills: {', '.join(sorted(unknown))}")
    ordered: list[Skill] = []
    visiting: set[str] = set()
    visited: set[str] = set()

    def visit(name: str) -> None:
        if name in visiting:
            raise ResolutionError(f"dependency cycle at {name}")
        if name in visited:
            return
        visiting.add(name)
        for dependency in catalog[name].dependencies:
            visit(dependency)
        visiting.remove(name)
        visited.add(name)
        ordered.append(catalog[name])

    for name in selected:
        visit(name)
    names = {skill.name for skill in ordered}
    conflicts = sorted({tuple(sorted((skill.name, other))) for skill in ordered for other in skill.conflicts if other in names})
    if conflicts:
        pairs = ", ".join(f"{left}/{right}" for left, right in conflicts)
        raise ResolutionError(f"conflicting skills: {pairs}")
    unavailable = [skill.name for skill in ordered if skill.install == "manual"]
    if unavailable:
        raise ResolutionError(f"manual skills require a reviewed local source: {', '.join(unavailable)}")
    return ordered
