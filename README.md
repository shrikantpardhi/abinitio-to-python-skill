# Ab Initio to Python Migration Skill & Plugin

Cross-platform agent skill and plugin for migrating **Ab Initio** jobs (`.ksh`, `.sh`, `.cfg`, `.dat`, `.graph`, `.mp`, `.xfr`, `.dml`, `.lkp`) to resource-efficient **Python (Polars / PyArrow)** for **OpenShift** and **Harness Lightspeed**.

## Repository Layout
- **GitHub Copilot**:
  - `.github/copilot-instructions.md`
  - `.github/skills/abinitio-to-python/SKILL.md` (with `references/` and `templates/`)
- **Devin & Cross-Agent Standard**:
  - `.devin/abinitio-migration.md`
  - `.agents/skills/abinitio-to-python/SKILL.md` (mirrored skill bundle)
- **Antigravity Plugin**:
  - Installed at `~/.gemini/config/plugins/abinitio-to-python/`

## 4-Phase Migration Workflow
1. **Deep Discovery & Documentation**: Generates `docs/<job_name>_inventory.json`, `docs/<job_name>_business_requirements.md`, and `docs/<job_name>_migration_doc.md` (with `REQ-*` missing-items checklist and Mermaid lineage).
2. **Interactive Redesign & Missing-Items Gate**: Compares As-Is vs. redesigned flow (input consolidation, DB-to-file replacements) and confirms `REQ-*` items with the user.
3. **YAML Job Specification**: Generates and validates `<job_name>_migration.yaml` referencing `dependencies.json` (logging framework + accelerator wheels), OpenShift limits, Harness Lightspeed metadata, and exact Ab Initio output filenames.
4. **Polars/PyArrow Python Project**: Scaffolds `configs/`, `data/`, `src/`, `abinitio/`, `jil/`, `tests/`, `helm/`, `pipeline.yml`, `Dockerfile`, `env.example`, `entrypoint.sh`, and `requirements.txt`.

## License & Contributing
- Licensed under the [MIT License](LICENSE).
- See [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
