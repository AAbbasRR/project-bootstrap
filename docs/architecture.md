# Architecture

## Flow

1. `scanner` inspects bounded, known manifests and file paths without executing target code.
2. `catalog` validates the extensible catalog and exposes skill metadata.
3. `routing` scores stack tags, resolves dependencies, and rejects conflicts.
4. `installer` writes selected local bundles to `.agents/skills/` only after explicit selection.
5. `knowledge` updates a metadata-only SHA-256 index incrementally.
6. `headroom` calculates a transparent context budget; it does not call an external service.
7. `config` merges a named profile with project overrides and validates every key.

## Configuration precedence

Lowest to highest:

1. built-in `balanced` profile;
2. selected built-in profile;
3. root keys in `.project-bootstrap.toml`;
4. `[backend]` or `[frontend]` overrides when the detected stack makes that scope relevant;
5. explicit CLI flags.

Unknown keys are errors. No option is presented as a native Codex configuration field; these values control only this tool's recommendations and generated guidance.

## Skill discovery

The bundled workflow lives at `.agents/skills/project-bootstrap/SKILL.md`, the current project-scoped Codex location documented by OpenAI. `AGENTS.md` contains only always-loaded repository invariants. Conditional backend and frontend guidance stays in references.

## Trust boundaries

Target repositories, catalog files, and external skill bundles are untrusted. Parsing is bounded by size, traversal ignores symlinked directories, and installation accepts only local directories whose `SKILL.md` frontmatter passes validation. Network installation is intentionally out of scope.
