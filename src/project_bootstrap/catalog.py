from __future__ import annotations

from dataclasses import dataclass
import json
from importlib import resources
from pathlib import Path
import re


NAME = re.compile(r"^[a-z0-9-]{1,64}$")


class CatalogError(ValueError):
    pass


@dataclass(frozen=True)
class Skill:
    name: str
    description: str
    tags: tuple[str, ...]
    dependencies: tuple[str, ...]
    conflicts: tuple[str, ...]
    install: str
    source: str | None


def load(path: Path) -> dict[str, Skill]:
    if path.stat().st_size > 2_000_000:
        raise CatalogError("catalog is too large")
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise CatalogError(f"invalid catalog: {exc}") from exc
    if not isinstance(data, dict) or data.get("version") != 1 or not isinstance(data.get("skills"), list):
        raise CatalogError("catalog must contain version 1 and a skills array")
    result: dict[str, Skill] = {}
    required = {"name", "description", "tags", "dependencies", "conflicts", "install", "source"}
    for raw in data["skills"]:
        if not isinstance(raw, dict) or set(raw) != required:
            raise CatalogError("every skill must contain exactly the supported fields")
        if not isinstance(raw["name"], str) or not NAME.fullmatch(raw["name"]):
            raise CatalogError("invalid skill name")
        if raw["name"] in result:
            raise CatalogError(f"duplicate skill: {raw['name']}")
        for field in ("tags", "dependencies", "conflicts"):
            if not isinstance(raw[field], list) or not all(isinstance(item, str) for item in raw[field]) or len(set(raw[field])) != len(raw[field]):
                raise CatalogError(f"{raw['name']}.{field} must be a unique string array")
        if raw["install"] not in {"bundled", "generated", "manual"}:
            raise CatalogError(f"invalid install mode for {raw['name']}")
        if raw["source"] is not None and not isinstance(raw["source"], str):
            raise CatalogError(f"invalid source for {raw['name']}")
        result[raw["name"]] = Skill(raw["name"], raw["description"], tuple(raw["tags"]), tuple(raw["dependencies"]), tuple(raw["conflicts"]), raw["install"], raw["source"])
    known = set(result)
    for skill in result.values():
        unknown = (set(skill.dependencies) | set(skill.conflicts)) - known
        if unknown:
            raise CatalogError(f"{skill.name} references unknown skills: {', '.join(sorted(unknown))}")
    return result


def default_path() -> Path:
    source_path = Path(__file__).resolve().parents[2] / "config" / "catalog.json"
    if source_path.is_file():
        return source_path
    return Path(str(resources.files("project_bootstrap").joinpath("data/catalog.json")))
