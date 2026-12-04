# Backend guidance

Use only the sections relevant to the detected stack.

## Discovery

Inspect dependency and lock files, formatters, linters, type checkers, tests, CI, pre-commit, Docker/deployment, API/database/cache/queue architecture, authentication, permissions, errors, logging, audit, shared utilities, Git state, and recent commits.

For Django projects, determine the actual model, serializer, view, service, repository, routing, migration, and settings conventions before proposing rules.

## Project preferences

- Internal Django apps should start with `app_` when this is a Django codebase and no stronger established convention conflicts.
- Split `models/` by feature when model volume justifies it.
- Prefer API layout `api/<version>/<role>/` when the project exposes versioned role-specific APIs.
- Split views and serializers by endpoint or feature rather than accumulating oversized modules.
- Before adding serializers, generic views, permissions, pagination, versioning, soft delete, exceptions, or helpers, inspect `src/utils` and equivalent shared layers.
- Make user-facing messages translatable.

## Integrity and security

Evaluate authentication, role and object authorization, IDOR, mass assignment, sensitive-data masking, secret management, private storage, upload validation, rate limits, audit evidence, database constraints, rollback, idempotency, and sensitive values in logs/cache/task arguments.

Use transactions, atomic updates, constraints, or row locks only for a demonstrated invariant or race. Define lock order, retries, timeouts, rollback, and cache invalidation when relevant.

## Reuse

Before creating an abstraction, inspect base models, serializers, generic views/controllers, permissions, pagination, versioning, deletion, exceptions, validators, request helpers, audit utilities, cache/task bases, storage, and logging. Fix a defective shared abstraction with regression coverage after approval; do not route around it with a duplicate.
