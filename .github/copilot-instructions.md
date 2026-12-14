# GitHub Copilot Instructions — Ab Initio to Python Migration

When migrating Ab Initio jobs (`.ksh`, `.sh`, `.cfg`, `.dat`, `.graph`, `.mp`, `.xfr`, `.dml`, `.lkp`) to Python, always follow the `abinitio-to-python` skill in `.github/skills/abinitio-to-python/SKILL.md`.

## Mandatory Rules
1. **Document First (BRD + Technical Doc)**: Always generate both the Business Requirements Document (`docs/<job_name>_business_requirements.md`) and the technical migration analysis document (`docs/<job_name>_migration_doc.md`) before writing YAML or Python.
2. **Confirm Redesign**: Ask the user to confirm input file consolidations, DB-to-file replacements, and flow simplifications before generating the YAML spec and Python code.
3. **YAML Only for Job Spec**: Generate `<job_name>_migration.yaml` following `.github/skills/abinitio-to-python/templates/migration-job-schema.yaml`.
4. **Exact Output Parity**: Every output filename, extension, delimiter, header/trailer, and field format MUST match Ab Initio 1:1.
5. **Dependencies & Accelerator Wheels**: Read the separate logging framework and internal accelerator wheels from `dependencies.json` (never replace them with ad-hoc `print()` or standard `logging` when the framework is configured).
6. **OpenShift & CI/CD Performance**: Use **Polars** (`LazyFrame`, `scan_*`, `sink_*`, `collect(streaming=True)`) and **PyArrow**. Avoid `.to_pandas()` or loading large files into memory. Respect `POLARS_MAX_THREADS` and OpenShift memory limits.
7. **Target Project Structure**: Always scaffold into `configs/{base.yaml,dev/local/config.yml,uat/gt1ecsuat1/config.yml}`, `data/{inputs,lookups,outputs,rejects,stage,audit,control}` (using `data/control/control.dat` for run date, defaulting to current date if missing), `src/` (`main.py` + modular packages), `abinitio/`, `jil/`, `tests/`, and root files `Dockerfile` (using the user's org base image), `env.example` (`ENVIRONMENT` & `CLUSTER` mandatory), `entrypoint.sh`, `requirements.txt`, `<job_name>_migration.yaml`, and `dependencies.json`. Ask the user before generating **optional** `helm/{Chart.yaml,values.yaml}` (only those two files in `helm/`) and `pipeline.yml` (CI/CD).
