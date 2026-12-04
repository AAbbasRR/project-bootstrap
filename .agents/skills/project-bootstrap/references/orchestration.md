# Orchestration

## Catalog and routing

Catalog entries declare stack tags, dependencies, conflicts, installation mode, and optional source. Score recommendations by detected tags. Recommendations do not authorize installation. Resolve the transitive dependency closure and reject unknown, cyclic, conflicting, or unavailable selections before writing anything.

Entries such as Emil, Impeccable, Taste Skill, and UI/UX Pro Max remain manual until a reviewed source and license are known. Do not invent URLs or capabilities.

## Profiles

- `strict`: plan and tests required, approval gates retained, highest headroom.
- `balanced`: plan and tests required for material changes with moderate headroom.
- `fast`: concise plan and risk-based tests; safety boundaries remain unchanged.
- `custom`: every behavior comes from validated explicit configuration.

Profiles control this tool's recommendations, not native Codex settings.

## Headroom

Headroom is a transparent context budget. Reserve the configured percentage, subtract always-loaded guidance and current task estimates, and load conditional references only when the remainder permits. Never drop safety constraints to fit the budget.

## Knowledge and learning

The index stores relative paths, size, modification time, and SHA-256 only. Ignore VCS, caches, dependencies, secrets, binary artifacts, and symlink targets. Rehash only changed metadata; remove deleted entries.

Learning records only user-approved, project-scoped preferences. Keep provenance and timestamp, permit removal, and never infer a permanent rule from a single correction. Do not store source contents, credentials, personal data, or cross-project preferences by default.
