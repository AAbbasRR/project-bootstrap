from __future__ import annotations

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sys

from . import __version__
from .catalog import default_path, load as load_catalog
from .config import ConfigError, from_mapping, load as load_config
from .headroom import calculate
from .installer import install
from .knowledge import update as update_knowledge
from .learning import add_preference, remove_preference
from .routing import recommend as route_recommend, resolve
from .scanner import scan
from .validation import validate


DEFAULT_CONFIG = """profile = \"{profile}\"\nheadroom_percent = {headroom}\nmax_scan_files = 20000\nmax_manifest_bytes = 1048576\nknowledge_enabled = true\nselected_skills = []\n\n[backend]\nrequire_plan = true\nrequire_tests = true\n\n[frontend]\nrequire_plan = true\nrequire_tests = true\nvisual_verification = true\n"""

TARGET_AGENTS = """# Project guidance\n\n- Inspect the repository, tests, configuration, and Git state before changing files.\n- Present a concise plan and wait for explicit approval before application-code, dependency, architecture, route, or API-contract changes.\n- Preserve unrelated work and public contracts. Never hide uncertainty or skipped verification.\n- Use project-local skills in `.agents/skills/` for conditional workflows.\n- Review status, final diff, and staged diff. Commit or push only when explicitly requested.\n"""


def _json(value: object) -> None:
    print(json.dumps(value, indent=2, sort_keys=True))


def _root(value: str) -> Path:
    path = Path(value).expanduser().resolve()
    if not path.is_dir():
        raise argparse.ArgumentTypeError(f"not a directory: {value}")
    return path


def _catalog(repository: Path | None = None):
    path = repository / "config" / "catalog.json" if repository else default_path()
    return load_catalog(path)


def _repository(value: Path | None) -> Path:
    if value is not None:
        return value
    source = Path(__file__).resolve().parents[2]
    return source if (source / "config" / "catalog.json").is_file() else Path.cwd()


def cmd_scan(args: argparse.Namespace) -> int:
    config = load_config(args.root)
    _json(scan(args.root, config).as_dict())
    return 0


def cmd_recommend(args: argparse.Namespace) -> int:
    config = load_config(args.root)
    result = scan(args.root, config)
    recommendations = route_recommend(_catalog(args.repository), set(result.stacks) | set(result.tools))
    _json({"detected": result.as_dict(), "recommendations": [asdict(item) for item in recommendations]})
    return 0


def _write_if_allowed(path: Path, content: str, overwrite: bool) -> str:
    if path.exists() and not overwrite:
        return "skipped"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")
    return "written"


def cmd_init(args: argparse.Namespace) -> int:
    config = from_mapping({"profile": args.profile})
    outcomes = {
        ".project-bootstrap.toml": _write_if_allowed(args.root / ".project-bootstrap.toml", DEFAULT_CONFIG.format(profile=args.profile, headroom=config.headroom_percent), args.overwrite),
        "AGENTS.md": _write_if_allowed(args.root / "AGENTS.md", TARGET_AGENTS, args.overwrite),
    }
    installed: tuple[str, ...] = ()
    skipped: tuple[str, ...] = ()
    if args.skills:
        catalog = _catalog(args.repository)
        resolved = resolve(catalog, args.skills)
        repository = _repository(args.repository)
        if any(skill.install == "bundled" for skill in resolved) and not (repository / ".agents" / "skills" / "project-bootstrap" / "SKILL.md").is_file():
            raise ValueError("bundled skills require --repository pointing to a project-bootstrap checkout")
        result = install(args.root, repository, resolved, overwrite=args.overwrite)
        installed, skipped = result.installed, result.skipped
    _json({"files": outcomes, "installed_skills": installed, "skipped_skills": skipped})
    return 0


def cmd_index(args: argparse.Namespace) -> int:
    config = load_config(args.root)
    if not config.knowledge_enabled:
        print("knowledge indexing is disabled", file=sys.stderr)
        return 2
    _json(asdict(update_knowledge(args.root, max_files=config.max_scan_files)))
    return 0


def cmd_validate(args: argparse.Namespace) -> int:
    result = validate(args.root)
    _json(asdict(result))
    return 1 if result.errors else 0


def cmd_headroom(args: argparse.Namespace) -> int:
    _json(asdict(calculate(args.total, args.percent, args.always_loaded, args.task)))
    return 0


def cmd_learn(args: argparse.Namespace) -> int:
    if args.remove:
        _json({"removed": remove_preference(args.root, args.key)})
    else:
        path = add_preference(args.root, args.key, args.value, args.approved, args.provenance)
        _json({"recorded": str(path)})
    return 0


def parser() -> argparse.ArgumentParser:
    result = argparse.ArgumentParser(prog="project-bootstrap", description="Bootstrap project-scoped Codex guidance safely")
    result.add_argument("--version", action="version", version=__version__)
    sub = result.add_subparsers(dest="command", required=True)

    scan_parser = sub.add_parser("scan", help="inspect a repository without executing it")
    scan_parser.add_argument("root", type=_root)
    scan_parser.set_defaults(func=cmd_scan)

    recommend_parser = sub.add_parser("recommend", help="recommend catalog skills for the detected stack")
    recommend_parser.add_argument("root", type=_root)
    recommend_parser.add_argument("--repository", type=_root)
    recommend_parser.set_defaults(func=cmd_recommend)

    init_parser = sub.add_parser("init", help="create missing bootstrap files and selected skills")
    init_parser.add_argument("root", type=_root)
    init_parser.add_argument("--profile", choices=("strict", "balanced", "fast", "custom"), default="balanced")
    init_parser.add_argument("--skills", nargs="*", default=[])
    init_parser.add_argument("--overwrite", action="store_true")
    init_parser.add_argument("--repository", type=_root)
    init_parser.set_defaults(func=cmd_init)

    index_parser = sub.add_parser("index", help="update the metadata-only knowledge index")
    index_parser.add_argument("root", type=_root)
    index_parser.set_defaults(func=cmd_index)

    validate_parser = sub.add_parser("validate", help="validate configuration, catalog, and skills")
    validate_parser.add_argument("root", type=_root)
    validate_parser.set_defaults(func=cmd_validate)

    headroom_parser = sub.add_parser("headroom", help="calculate a transparent context budget")
    headroom_parser.add_argument("--total", type=int, required=True)
    headroom_parser.add_argument("--percent", type=int, default=30)
    headroom_parser.add_argument("--always-loaded", type=int, default=0)
    headroom_parser.add_argument("--task", type=int, default=0)
    headroom_parser.set_defaults(func=cmd_headroom)

    learn_parser = sub.add_parser("learn", help="record or remove an explicitly approved preference")
    learn_parser.add_argument("root", type=_root)
    learn_parser.add_argument("key")
    learn_parser.add_argument("value", nargs="?", default="")
    learn_parser.add_argument("--approved", action="store_true")
    learn_parser.add_argument("--provenance", default="user request")
    learn_parser.add_argument("--remove", action="store_true")
    learn_parser.set_defaults(func=cmd_learn)
    return result


def main(argv: list[str] | None = None) -> int:
    args = parser().parse_args(argv)
    try:
        return args.func(args)
    except (ConfigError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
