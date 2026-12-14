# Contributing

Contributions are welcome! This repository follows the **Agent Skills (`agentskills.io`)** open standard for **GitHub Copilot** and **Devin**.

## Development & Sync Rules
1. Keep `.github/skills/abinitio-to-python/` and `.agents/skills/abinitio-to-python/` in sync.
2. Validate YAML schema changes before opening a PR:
   ```bash
   python .github/skills/abinitio-to-python/scripts/validate_migration_yaml.py .github/skills/abinitio-to-python/templates/migration-job-schema.yaml
   ```
3. Compile-check Python templates:
   ```bash
   python -m py_compile .github/skills/abinitio-to-python/templates/*.py
   ```
4. Follow the Code of Conduct in `CODE_OF_CONDUCT.md`.
