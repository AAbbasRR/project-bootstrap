---
name: project-bootstrap
description: Analyze a software repository and set up project-scoped Codex guidance, skill recommendations, configuration, and incremental knowledge without changing application code. Use for bootstrapping or refreshing a project's AI engineering workflow; do not use for implementing product features.
---

# Project Bootstrap

Build the smallest project-specific guidance set that reflects the repository's actual stack and conventions.

## Workflow

1. Inspect the repository read-only: manifests, lockfiles, configs, tests, CI, deployment, Git state, recent commits, and existing agent guidance. Never execute target code during discovery.
2. Classify relevant effects: architecture, contracts, data, security, concurrency, errors, background work, observability, testing, performance, dependencies, deployment, and Git discipline.
3. Report current conventions separately from defects. Do not preserve a weak or unsafe pattern as a permanent rule; propose a migration and wait for approval before changing application code.
4. Run `python -m project_bootstrap.cli scan <root>` and `recommend <root>` when this package is available. Recommendations are informational until the user selects skills.
5. Present a short plan with risks and acceptance criteria. Creating bootstrap guidance is allowed when requested; dependency installation, application-code changes, architectural refactors, route changes, and API-contract changes require explicit authorization.
6. Generate a short `AGENTS.md`, scoped rules only where the target tool supports them, and project-local skills in `.agents/skills/`. Keep conditional detail in references.
7. If the user selects catalog skills, install only those names. Resolve dependencies and conflicts first; never fetch or execute an unreviewed external bundle.
8. Update the metadata-only knowledge index when enabled. Do not store source contents, secrets, or ignored files.
9. Validate links, frontmatter, scopes, duplication, configuration, and token overhead. Run project-relevant verification and report anything skipped.
10. Review status, final diff, and staged diff. Commit or push only when explicitly requested.

## Routing

- For Python/Django/DRF or backend-heavy work, read [references/backend.md](references/backend.md).
- For Next.js/Vite, React, and TypeScript work, read [references/frontend.md](references/frontend.md).
- For test selection and completion gates, read [references/verification.md](references/verification.md).
- For catalog selection, conflicts, profiles, headroom, knowledge, and learning, read [references/orchestration.md](references/orchestration.md).

Explicit user instructions take precedence over this workflow. Preserve unrelated work and state uncertainty plainly.
