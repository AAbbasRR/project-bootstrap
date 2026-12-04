from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path


class LearningError(ValueError):
    pass


def add_preference(root: Path, key: str, value: str, approved: bool, provenance: str) -> Path:
    if not approved:
        raise LearningError("preference must be explicitly approved")
    if not key.strip() or not value.strip() or not provenance.strip():
        raise LearningError("key, value, and provenance are required")
    path = root / ".project-bootstrap" / "preferences.json"
    data: dict[str, object] = {"version": 1, "preferences": {}}
    if path.exists():
        try:
            loaded = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict) and isinstance(loaded.get("preferences"), dict):
                data = loaded
        except (OSError, UnicodeDecodeError, json.JSONDecodeError):
            pass
    preferences = data["preferences"]
    assert isinstance(preferences, dict)
    preferences[key] = {"value": value, "approved": True, "provenance": provenance, "recorded_at": datetime.now(timezone.utc).isoformat()}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return path


def remove_preference(root: Path, key: str) -> bool:
    path = root / ".project-bootstrap" / "preferences.json"
    if not path.exists():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    preferences = data.get("preferences", {})
    if not isinstance(preferences, dict) or key not in preferences:
        return False
    del preferences[key]
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    return True
