# Security policy

Report vulnerabilities privately through GitHub's security advisory feature for this repository. Do not open a public issue containing exploit details or secrets.

## Security model

- Repository scanning never executes target code.
- Files outside the target root are not followed.
- Symlinks are recorded but not traversed.
- Knowledge indexes contain metadata and hashes only.
- Skill installation requires explicit selection and copies only validated local bundles.
- Existing target files are preserved unless overwrite is explicitly requested.

No scanner can classify all sensitive filenames perfectly. Review generated metadata before publishing it.
