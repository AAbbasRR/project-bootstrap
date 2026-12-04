from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
import re

from .catalog import CatalogError, default_path, load as load_catalog
from .config import ConfigError, load as load_config


FRONTMATTER = re.compile(r"\A---\n(?P<header>.*?)\n---\n", re.DOTALL)
LINK = re.compile(r"\[[^]]+\]\(([^)]+)\)")


@dataclass(frozen=True)
class ValidationResult:
    errors: tuple[str, ...]
    warnings: tuple[str, ...]
    skill_words: int
    always_loaded_words: int


def _validate_skill(path: Path, errors: list[str]) -> int:
    text = path.read_text(encoding="utf-8")
    match = FRONTMATTER.match(text)
    if not match:
        errors.append(f"{path}: missing YAML frontmatter")
        return len(text.split())
    header = match.group("header")
    if not re.search(r"^name:\s*[a-z0-9-]+\s*$", header, re.MULTILINE):
        errors.append(f"{path}: invalid or missing name")
    if not re.search(r"^description:\s*\S.+$", header, re.MULTILINE):
        errors.append(f"{path}: missing description")
    for target in LINK.findall(text):
        if "://" in target or target.startswith("#"):
            continue
        if not (path.parent / target).resolve().is_file():
            errors.append(f"{path}: broken link {target}")
    return len(text.split())


def validate(root: Path) -> ValidationResult:
    root = root.resolve()
    errors: list[str] = []
    warnings: list[str] = []
    try:
        load_config(root)
    except ConfigError as exc:
        errors.append(str(exc))
    catalog_path = root / "config" / "catalog.json"
    if catalog_path.exists():
        try:
            load_catalog(catalog_path)
        except CatalogError as exc:
            errors.append(str(exc))
    skill_words = 0
    for path in sorted((root / ".agents" / "skills").glob("*/SKILL.md")) if (root / ".agents" / "skills").exists() else []:
        words = _validate_skill(path, errors)
        skill_words += words
        if len(path.read_text(encoding="utf-8").splitlines()) > 500:
            errors.append(f"{path}: SKILL.md exceeds 500 lines")
    agents = root / "AGENTS.md"
    always_loaded = len(agents.read_text(encoding="utf-8").split()) if agents.exists() else 0
    if always_loaded > 500:
        warnings.append("AGENTS.md exceeds 500 words")
    if not skill_words:
        warnings.append("no project-local skills found")
    return ValidationResult(tuple(errors), tuple(warnings), skill_words, always_loaded)
