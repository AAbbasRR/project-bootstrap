# Contributing

Use Python 3.11 or newer and keep runtime dependencies at zero unless a change clearly justifies one.

1. Create a focused branch.
2. Add or update behavior-focused tests.
3. Run `python -m unittest discover -s tests`.
4. Run `python -m project_bootstrap.cli validate .`.
5. Review the final and staged diffs.

Commit format:

```text
type: concise imperative title

Explain what changed, why, compatibility impact, and verification.
```

Do not include credentials, private repository data, generated knowledge indexes, or unrelated changes.
