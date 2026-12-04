from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from .scanner import IGNORED_DIRS


IGNORED_NAMES = {".env", ".env.local", ".env.production", "id_rsa", "id_ed25519"}
IGNORED_SUFFIXES = {".pem", ".key", ".p12", ".pfx", ".sqlite", ".db", ".png", ".jpg", ".jpeg", ".gif", ".webp", ".zip", ".gz", ".pdf"}


@dataclass(frozen=True)
class Entry:
    path: str
    size: int
    modified_ns: int
    sha256: str


@dataclass(frozen=True)
class IndexResult:
    indexed: int
    reused: int
    removed: int
    output: str


def _eligible(root: Path):
    for path in root.rglob("*"):
        relative = path.relative_to(root)
        if any(part in IGNORED_DIRS for part in relative.parts):
            continue
        if path.is_symlink() or not path.is_file() or path.name in IGNORED_NAMES or path.suffix.lower() in IGNORED_SUFFIXES:
            continue
        yield path, relative.as_posix()


def _load(path: Path) -> dict[str, dict[str, object]]:
    if not path.exists():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError):
        return {}
    files = data.get("files", {}) if isinstance(data, dict) else {}
    return files if isinstance(files, dict) else {}


def update(root: Path, output: Path | None = None, max_files: int = 20_000) -> IndexResult:
    root = root.resolve()
    output = output or root / ".project-bootstrap" / "knowledge.json"
    previous = _load(output)
    current: dict[str, dict[str, object]] = {}
    indexed = reused = 0
    for position, (path, relative) in enumerate(_eligible(root)):
        if position >= max_files:
            break
        stat = path.stat()
        old = previous.get(relative)
        if isinstance(old, dict) and old.get("size") == stat.st_size and old.get("modified_ns") == stat.st_mtime_ns and isinstance(old.get("sha256"), str):
            entry = Entry(relative, stat.st_size, stat.st_mtime_ns, old["sha256"])
            reused += 1
        else:
            digest = hashlib.sha256()
            with path.open("rb") as handle:
                for chunk in iter(lambda: handle.read(131_072), b""):
                    digest.update(chunk)
            entry = Entry(relative, stat.st_size, stat.st_mtime_ns, digest.hexdigest())
            indexed += 1
        current[relative] = asdict(entry)
    removed = len(set(previous) - set(current))
    output.parent.mkdir(parents=True, exist_ok=True)
    payload = {"version": 1, "generated_at": datetime.now(timezone.utc).isoformat(), "root": ".", "files": current}
    output.write_text(json.dumps(payload, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return IndexResult(indexed, reused, removed, str(output))
