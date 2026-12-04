# Frontend guidance

Apply only to a detected Next.js + React + TypeScript or Vite + React + TypeScript project. Do not introduce conventions from unrelated frameworks.

## Discovery and boundaries

Inspect `package.json`, lockfile, Node version, TypeScript, aliases, lint/format/style tools, tests, routing, design system, MUI/Sass, state/query/form tools, i18n, API/auth/error layers, environment variables, CI, Git state, and recent commits.

- Follow the existing Next.js App or Pages Router; do not mix them without an approved migration. Prefer Server Components and add `use client` only at real interactive boundaries. Keep secrets and server-only code out of the client bundle.
- In Vite, use the established React Router structure, test deep links/refresh/404, and treat guards as UX—not backend authorization.
- Prefer feature/domain ownership when it fits the repository. Do not rewrite a healthy structure merely to match a template.

## Components and types

Keep presentation, fetching, mutations, form orchestration, and business logic appropriately separated. Model loading/empty/error/disabled/permission states explicitly. Promote components to shared layers only after real reuse or a stable contract.

Keep TypeScript strict. Prefer `unknown` plus narrowing over `any`, discriminated unions for multi-state models, and distinct API/domain/view models. Validate or map external responses at boundaries. Avoid duplicate types and circular dependencies.

## State, forms, and API

- Use TanStack Query for interactive server state only when present or justified; in Next.js first consider server fetching. Use stable keys, targeted invalidation, bounded retry, cancellation, and rollback for optimistic updates.
- Use Zustand only for genuine shared client state, not server, local, derived, or form state. Version persisted state and clear it intentionally.
- Follow the existing form/validation stack. Map backend errors, prevent duplicate submission, protect sensitive values, and announce validation accessibly.
- Centralize HTTP behavior, typed application errors, refresh coordination, request IDs, timeout/cancellation, and safe retries. Never infer an undocumented API contract.

## UI quality

Use the established design tokens and theme as the source of truth. Keep user-facing and accessibility text translatable; handle RTL/LTR and locale formatting. Verify keyboard flow, focus, semantics, contrast, reduced motion, responsive states, loading/empty/error/populated views, and light/dark modes when applicable.

Measure before optimizing. Check bundle cost, waterfalls, duplicate queries, render/subscription breadth, hydration/client boundaries, images/fonts, and large lists.
