# Risk-based verification

Select checks based on changed behavior; do not write meaningless tests for coverage.

## Backend matrix

Consider happy path, validation, unauthenticated and wrong-role cases, object access, regression, rollback, concurrency, duplicate delivery, limits, filtering/ordering, N+1, cache hit/miss/invalidation, retry/idempotency, migration from previous state, file security, sensitive leakage, logging, and audit evidence.

## Frontend matrix

Consider observable component behavior, interaction, forms/schema, loading/empty/error/permission states, query success/failure, invalidation and optimistic rollback, client-state actions/migrations, routing/redirects, i18n and RTL, responsive behavior, accessibility, security regressions, and critical end-to-end flows.

## Definition of done

Check all relevant items: behavior, architecture, type safety, authorization, errors, contracts, migrations, concurrency, state ownership, accessibility, i18n, security, performance, observability, deployment impact, documentation, tests, visual verification, final diff, and staged diff.

Never report a skipped check as passed. State the reason and residual risk.

Before a commit, inspect `git status`, the unstaged diff, and the staged diff. Keep each independently verified unit in a separate commit and never stage unrelated user work. Rebase, amend, force-push, or history rewriting requires explicit authorization.
