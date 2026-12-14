# Devin Playbook: Interactive Ab Initio to Python (Polars/PyArrow) Migration

Use the `abinitio-to-python` skill (`.agents/skills/abinitio-to-python/SKILL.md` / `.github/skills/abinitio-to-python/SKILL.md`) whenever migrating Ab Initio artifacts (`.ksh`, `.sh`, `.cfg`, `.dat`, `.graph`, `.mp`, `.xfr`, `.dml`, `.lkp`).

## Interactive Execution Checklist
1. **Scan & Document (Phase 1)**:
   - Run `python .agents/skills/abinitio-to-python/scripts/inventory_abinitio.py <source_dir> -o docs/<job_name>_inventory.json`.
   - Generate `docs/<job_name>_business_requirements.md` (numbered `BR-*` business rules, `DQ-*` rules, and `AC-*` acceptance criteria) and `docs/<job_name>_migration_doc.md` (full I/O inventory, lookups, `.xfr` field mappings, `.ksh`/`.cfg` orchestration, and a Mermaid workflow diagram).
2. **Interactive Redesign & Missing-Items Gate (Phase 2 — STOP & ASK USER)**:
   - Present all missing/required items (`REQ-*` from Section 7 of `docs/<job_name>_migration_doc.md`) alongside the As-Is vs. Proposed Python redesign table.
   - Wait for the user's response, record their decisions in `docs/`, and proceed strictly according to their answers.
3. **YAML Job Spec & Validation (Phase 3)**:
   - Generate `<job_name>_migration.yaml` referencing `dependencies.json`, OpenShift resource limits, CI/CD metadata, and **exact Ab Initio output filenames**.
   - Validate with `python .agents/skills/abinitio-to-python/scripts/validate_migration_yaml.py <job_name>_migration.yaml --check-deps-file`.
   - Confirm YAML summary with the user if any runtime/input values were inferred.
4. **Python Implementation, Configs, JIL, Optional Infra & Parity Tests (Phase 4)**:
   - Scaffold into `configs/{base.yaml,dev/local/config.yml,uat/gt1ecsuat1/config.yml}`, `data/{inputs,lookups,outputs,rejects,stage,audit,control}` (read run date from `data/control/control.dat`, defaulting to current date if missing), `src/`, `abinitio/`, `jil/<job_name>.jil`, `tests/`, plus root `Dockerfile`, `env.example` (`ENVIRONMENT` & `CLUSTER` mandatory), `entrypoint.sh`, and `requirements.txt`.
   - **Optional Infra & Org Context**: `helm/{Chart.yaml,values.yaml}` (only those two files in `helm/`) and `pipeline.yml` (CI/CD) are **optional**—ask the user if they want them generated. Use Devin's organization memory/context for the org's approved base Docker image (`Dockerfile`) and CI/CD `pipeline.yml` conventions when available.
   - Generate streaming Polars/PyArrow code (`src/main.py` + `src/adapters/dependencies_adapter.py` and any modular `src/` subfolders as needed) from the templates.
   - Generate and run `pytest tests/test_<job_name>_parity.py` to verify exact output filenames, row counts, schema parity, and bounded memory usage.
