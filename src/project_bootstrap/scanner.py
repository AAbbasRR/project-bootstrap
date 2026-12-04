from __future__ import annotations

from dataclasses import asdict, dataclass
import json
from pathlib import Path
from typing import Iterable

from .config import Config


IGNORED_DIRS = {".git", ".hg", ".svn", ".project-bootstrap", "node_modules", ".venv", "venv", "dist", "build", "__pycache__", ".next", ".cache", "coverage"}
MANIFESTS = {"package.json", "pyproject.toml", "requirements.txt", "Pipfile", "poetry.lock", "uv.lock", "manage.py", "vite.config.ts", "vite.config.js", "next.config.js", "next.config.mjs", "next.config.ts", "tsconfig.json", "docker-compose.yml", "compose.yml"}


@dataclass(frozen=True)
class ScanResult:
    root: str
    files_seen: int
    truncated: bool
    manifests: tuple[str, ...]
    stacks: tuple[str, ...]
    tools: tuple[str, ...]
    architecture: str

    def as_dict(self) -> dict[str, object]:
        return asdict(self)


def _walk(root: Path, limit: int) -> tuple[list[Path], bool]:
    files: list[Path] = []
    truncated = False
    for path in root.rglob("*"):
        try:
            relative = path.relative_to(root)
        except ValueError:
            continue
        if any(part in IGNORED_DIRS for part in relative.parts):
            continue
        if path.is_symlink() or not path.is_file():
            continue
        files.append(path)
        if len(files) >= limit:
            truncated = True
            break
    return files, truncated


def _package_signals(path: Path, maximum: int) -> tuple[set[str], set[str]]:
    stacks: set[str] = set()
    tools: set[str] = set()
    if not path.exists() or path.stat().st_size > maximum:
        return stacks, tools
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return stacks, tools
    dependencies: dict[str, object] = {}
    for field in ("dependencies", "devDependencies"):
        value = data.get(field, {})
        if isinstance(value, dict):
            dependencies.update(value)
    names = set(dependencies)
    if "react" in names:
        stacks.update({"react", "frontend"})
    if "typescript" in names:
        stacks.add("typescript")
    if "next" in names:
        stacks.add("nextjs")
    if "vite" in names:
        stacks.add("vite")
    mapping = {"@tanstack/react-query": "tanstack-query", "zustand": "zustand", "@mui/material": "mui", "react-hook-form": "react-hook-form", "zod": "zod", "sass": "sass", "vitest": "vitest", "jest": "jest", "playwright": "playwright", "cypress": "cypress"}
    tools.update(value for key, value in mapping.items() if key in names)
    return stacks, tools


def scan(root: Path, config: Config) -> ScanResult:
    root = root.resolve()
    if not root.is_dir():
        raise ValueError(f"not a directory: {root}")
    files, truncated = _walk(root, config.max_scan_files)
    relatives = {path.relative_to(root).as_posix() for path in files}
    manifests = tuple(sorted(item for item in relatives if Path(item).name in MANIFESTS))
    stacks, tools = _package_signals(root / "package.json", config.max_manifest_bytes)
    names = {Path(item).name for item in relatives}
    if {"pyproject.toml", "requirements.txt", "Pipfile", "poetry.lock", "uv.lock"} & names:
        stacks.update({"python", "backend"})
    text_candidates = [root / "pyproject.toml", root / "requirements.txt"]
    for candidate in text_candidates:
        if candidate.exists() and candidate.stat().st_size <= config.max_manifest_bytes:
            content = candidate.read_text(encoding="utf-8", errors="ignore").lower()
            if "django" in content:
                stacks.update({"django", "backend"})
            if "djangorestframework" in content or "django-rest-framework" in content:
                stacks.add("drf")
            for name in ("celery", "redis", "postgresql"):
                if name in content:
                    stacks.add(name)
    if "manage.py" in names:
        stacks.update({"python", "django", "backend"})
    if "frontend" in stacks and "backend" in stacks:
        stacks.add("fullstack")
    feature_dirs = sum(1 for item in relatives if "/features/" in f"/{item}/")
    domain_dirs = sum(1 for item in relatives if "/domains/" in f"/{item}/")
    architecture = "feature-based" if feature_dirs else "domain-based" if domain_dirs else "undetermined"
    return ScanResult(str(root), len(files), truncated, manifests, tuple(sorted(stacks)), tuple(sorted(tools)), architecture)
