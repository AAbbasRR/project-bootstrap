from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import shutil

from .catalog import Skill


class InstallError(ValueError):
    pass


GENERATED: dict[str, tuple[str, str]] = {
    "senior-backend-engineering": (
        "Create and review backend changes using the repository's actual architecture, security model, and risk-based verification. Use for Python, Django, DRF, data, API, cache, queue, and backend infrastructure work.",
        "Inspect the repository and its tests before proposing a change. Present a short plan and wait for explicit approval before application-code or dependency changes. Reuse sound shared abstractions; do not preserve unsafe patterns as permanent rules. Verify relevant authorization, integrity, concurrency, error, observability, migration, performance, and deployment effects. Report skipped checks and never commit or push without authorization.",
    ),
    "senior-react-typescript": (
        "Create and review React and TypeScript changes using the detected Next.js or Vite architecture. Use for frontend components, state, forms, routing, styling, accessibility, performance, and tests.",
        "Detect the actual stack and conventions before planning. Wait for explicit approval before application-code, dependency, architecture, route, or API integration changes. Preserve Next.js server/client boundaries or Vite routing conventions. Keep state ownership explicit, TypeScript strict, UI accessible and translatable, and verification risk-based. Report skipped checks and never commit or push without authorization.",
    ),
}


@dataclass(frozen=True)
class InstallResult:
    installed: tuple[str, ...]
    skipped: tuple[str, ...]


def _validate_target(root: Path, target: Path) -> None:
    resolved_root = root.resolve()
    resolved_target = target.resolve()
    if not resolved_target.is_relative_to(resolved_root):
        raise InstallError("installation target escapes project root")


def _reject_symlinks(source: Path) -> None:
    if source.is_symlink() or any(path.is_symlink() for path in source.rglob("*")):
        raise InstallError("skill bundles containing symlinks are not installable")


def install(root: Path, repository_root: Path, skills: list[Skill], overwrite: bool = False) -> InstallResult:
    target_parent = root / ".agents" / "skills"
    _validate_target(root, target_parent)
    installed: list[str] = []
    skipped: list[str] = []
    for skill in skills:
        target = target_parent / skill.name
        _validate_target(root, target)
        if target.is_symlink():
            raise InstallError(f"refusing symlink target for {skill.name}")
        if target.exists() and not overwrite:
            skipped.append(skill.name)
            continue
        if target.exists():
            shutil.rmtree(target)
        if skill.install == "bundled":
            if not skill.source:
                raise InstallError(f"missing source for {skill.name}")
            source = (repository_root / skill.source).resolve()
            if not source.is_relative_to(repository_root.resolve()) or not (source / "SKILL.md").is_file():
                raise InstallError(f"invalid bundled source for {skill.name}")
            _reject_symlinks(source)
            shutil.copytree(source, target, symlinks=False)
        elif skill.install == "generated":
            if skill.name not in GENERATED:
                raise InstallError(f"no generator for {skill.name}")
            description, body = GENERATED[skill.name]
            target.mkdir(parents=True, exist_ok=False)
            (target / "SKILL.md").write_text(f"---\nname: {skill.name}\ndescription: {description}\n---\n\n# {skill.name}\n\n{body}\n", encoding="utf-8")
        else:
            raise InstallError(f"{skill.name} requires manual installation")
        installed.append(skill.name)
    return InstallResult(tuple(installed), tuple(skipped))
