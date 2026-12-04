from __future__ import annotations

from dataclasses import dataclass, field, replace
from pathlib import Path
import tomllib
from typing import Any


class ConfigError(ValueError):
    pass


@dataclass(frozen=True)
class ScopeConfig:
    require_plan: bool | None = None
    require_approval: bool | None = None
    require_tests: bool | None = None
    visual_verification: bool | None = None


@dataclass(frozen=True)
class Config:
    profile: str = "balanced"
    headroom_percent: int = 30
    max_scan_files: int = 20_000
    max_manifest_bytes: int = 1_048_576
    knowledge_enabled: bool = True
    selected_skills: tuple[str, ...] = ()
    require_plan: bool = True
    require_approval: bool = True
    require_tests: bool = True
    visual_verification: bool = False
    backend: ScopeConfig = field(default_factory=ScopeConfig)
    frontend: ScopeConfig = field(default_factory=ScopeConfig)


PROFILES: dict[str, dict[str, Any]] = {
    "strict": {"headroom_percent": 40, "require_plan": True, "require_approval": True, "require_tests": True, "visual_verification": True},
    "balanced": {"headroom_percent": 30, "require_plan": True, "require_approval": True, "require_tests": True, "visual_verification": False},
    "fast": {"headroom_percent": 20, "require_plan": True, "require_approval": True, "require_tests": False, "visual_verification": False},
    "custom": {},
}

ROOT_KEYS = {field.name for field in Config.__dataclass_fields__.values()}
SCOPE_KEYS = {field.name for field in ScopeConfig.__dataclass_fields__.values()}


def _scope(value: object, name: str) -> ScopeConfig:
    if not isinstance(value, dict):
        raise ConfigError(f"{name} must be a table")
    unknown = set(value) - SCOPE_KEYS
    if unknown:
        raise ConfigError(f"unknown {name} keys: {', '.join(sorted(unknown))}")
    for key, item in value.items():
        if not isinstance(item, bool):
            raise ConfigError(f"{name}.{key} must be boolean")
    return ScopeConfig(**value)


def from_mapping(data: dict[str, object]) -> Config:
    unknown = set(data) - ROOT_KEYS
    if unknown:
        raise ConfigError(f"unknown configuration keys: {', '.join(sorted(unknown))}")
    profile = data.get("profile", "balanced")
    if not isinstance(profile, str) or profile not in PROFILES:
        raise ConfigError("profile must be strict, balanced, fast, or custom")
    values: dict[str, Any] = {"profile": profile, **PROFILES[profile]}
    for key, value in data.items():
        if key in {"backend", "frontend", "profile"}:
            continue
        values[key] = value
    if "selected_skills" in values:
        skills = values["selected_skills"]
        if not isinstance(skills, list) or not all(isinstance(item, str) for item in skills):
            raise ConfigError("selected_skills must be an array of strings")
        if len(set(skills)) != len(skills):
            raise ConfigError("selected_skills must be unique")
        values["selected_skills"] = tuple(skills)
    for key in ("knowledge_enabled", "require_plan", "require_approval", "require_tests", "visual_verification"):
        if key in values and not isinstance(values[key], bool):
            raise ConfigError(f"{key} must be boolean")
    limits = {"headroom_percent": (10, 80), "max_scan_files": (1, 1_000_000), "max_manifest_bytes": (1024, 10_485_760)}
    for key, (minimum, maximum) in limits.items():
        if key in values and (not isinstance(values[key], int) or isinstance(values[key], bool) or not minimum <= values[key] <= maximum):
            raise ConfigError(f"{key} must be between {minimum} and {maximum}")
    values["backend"] = _scope(data.get("backend", {}), "backend")
    values["frontend"] = _scope(data.get("frontend", {}), "frontend")
    return Config(**values)


def load(root: Path, filename: str = ".project-bootstrap.toml") -> Config:
    path = root / filename
    if not path.exists():
        return Config()
    if path.stat().st_size > 1_048_576:
        raise ConfigError("configuration file is too large")
    with path.open("rb") as handle:
        data = tomllib.load(handle)
    return from_mapping(data)


def for_scope(config: Config, scope: str) -> Config:
    override = getattr(config, scope)
    changes = {key: value for key, value in vars(override).items() if value is not None}
    return replace(config, **changes)
