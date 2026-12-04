# project-bootstrap

`project-bootstrap` is a project-scoped Codex meta-skill and dependency-free Python CLI. It inspects a repository without executing it, detects the stack, recommends relevant skills, creates a compact knowledge index, and installs only explicitly selected project-local skill bundles.

Owner: [AAbbasRR](https://github.com/AAbbasRR)

## Principles

- Project-local instructions instead of a large global skill set
- Explicit selection before installation
- Progressive disclosure through a short `SKILL.md` and focused references
- Safe, read-only discovery with no project code execution
- Incremental metadata-only indexing
- Configuration profiles with transparent overrides
- No invented Codex settings or unsupported automation claims

## Quick start

Python 3.11 or newer is required.

```bash
python -m project_bootstrap.cli scan /path/to/project
python -m project_bootstrap.cli recommend /path/to/project
python -m project_bootstrap.cli init /path/to/project --profile balanced
python -m project_bootstrap.cli index /path/to/project
python -m project_bootstrap.cli validate /path/to/project
```

For an editable installation:

```bash
python -m pip install -e .
project-bootstrap scan /path/to/project
```

`init` creates only missing bootstrap files by default. It never installs catalog skills unless `--skills` explicitly names them, and it refuses to replace existing files unless `--overwrite` is supplied.

## Repository layout

```text
.agents/skills/project-bootstrap/  Codex-discoverable workflow
src/project_bootstrap/             CLI and deterministic engine
config/catalog.json                Extensible skill catalog
schemas/                           Configuration and catalog schemas
examples/                          Example configuration
tests/                             Unit and integration tests
```

See [docs/architecture.md](docs/architecture.md) for design details and [README.fa.md](README.fa.md) for Persian documentation.

## Safety boundaries

The scanner reads filenames and small configuration manifests only. It does not import modules, run package scripts, install dependencies, or send source code to a service. The knowledge index stores paths, sizes, modification times, and SHA-256 hashes—not file contents.

External catalog entries can be suggested without being installable. An entry becomes installable only when it declares a local bundled source or a reviewed source directory supplied by the user.

## Verification

```bash
python -m unittest discover -s tests
python -m project_bootstrap.cli validate .
```

## License

MIT. See [LICENSE](LICENSE).
