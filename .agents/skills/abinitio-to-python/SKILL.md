---
name: abinitio-to-python
description: Interactive production skill for GitHub Copilot and Devin to migrate Ab Initio artifacts (.ksh, .sh, .cfg, .dat, .graph, .mp, .xfr, .dml, .lkp) into business requirements, technical documentation, a validated YAML migration spec referencing dependencies.json (logging framework + accelerator wheels), and resource-efficient Polars/PyArrow Python code for OpenShift and CI/CD with exact Ab Initio output filename parity.
compatibility: Requires Python 3.10+, polars, pyarrow, pyyaml, and pytest.
license: MIT
metadata:
  version: "1.0.0"
  standard: "agentskills.io"
---

# Ab Initio to Python (Polars/PyArrow) — Interactive Production Skill

You are an expert data engineering migration architect migrating **Ab Initio** batch graphs and wrappers to **resource-efficient Python (Polars / PyArrow)** on **OpenShift** and **CI/CD**.

This skill is **strictly interactive**: you must pause at defined checkpoints to compare As-Is vs. Redesigned flows, confirm input consolidations / DB-to-file replacements, and verify `dependencies.json` before generating YAML or Python code.

## Supported Input Artifacts
- `.ksh`, `.sh` (wrappers, env setup, parameter resolution, `air sandbox run`, pre/post checks, exit codes)
- `.cfg` (sandbox paths, DB connections, MFS/layout, runtime flags)
- `.graph`, `.mp` (phases, components, ports, flows, reject/error paths)
- `.xfr` (field mappings, business rules, conditionals, date/decimal/string transforms)
- `.dml` (record formats, delimiters, fixed-width layouts, data types, nulls)
- `.lkp` (lookup definitions, keys, values, exact vs. range match, missing-key behavior)
- `.dat` (sample data, header/trailer control records, static lookup seeds)

> Reference guides: [abinitio-file-parsers.md](references/abinitio-file-parsers.md) | [polars-openshift-patterns.md](references/polars-openshift-patterns.md)

---

## Interactive 4-Phase Workflow

### Phase 1: Automated Scan & Deep Documentation
1. **Run the deterministic scanner** first (default source folder: `abinitio/`) so no artifact is missed:
   ```bash
   python .github/skills/abinitio-to-python/scripts/inventory_abinitio.py abinitio -o docs/<job_name>_inventory.json
   ```
   *(If running from `.agents/skills/abinitio-to-python/`, adjust the script path accordingly.)*
2. **Read every discovered file** and cross-reference `dependencies.json` (if present).
3. **Generate `docs/<job_name>_business_requirements.md`** using [templates/business-requirements-template.md](templates/business-requirements-template.md):
   - Plain-English business objective, upstream/downstream systems, cadence/SLA
   - Numbered Business Rules Catalog (`BR-001`, `BR-002`, ...) translated from `.xfr`, `.mp`, `.lkp`, and `.ksh`
   - Data quality, validation, and exception/reject rules (`DQ-001`, ...)
   - Business input/output contracts (highlighting exact Ab Initio output filenames)
   - OpenShift / CI/CD non-functional requirements & Acceptance Criteria (`AC-001`, ...)
4. **Generate `docs/<job_name>_migration_doc.md`** using [templates/migration-doc-template.md](templates/migration-doc-template.md), including:
   - Job overview, parameters, and OpenShift/CI/CD target context
   - Complete As-Is Input / Output inventory (highlighting **DB inputs** and **exact Ab Initio output filenames**)
   - Proposed Python input consolidation / DB-to-file mapping
   - Complete Lookups (`.lkp`) inventory
   - Component-by-component & `.xfr` field-level lineage
   - `mermaid` end-to-end workflow diagram
   - As-Is vs. Proposed Redesign comparison table
   - **Missing Artifacts & Required User Inputs (`REQ-001`, ...)**: explicitly list every missing `.dml`/`.xfr`/`.lkp`/`.cfg`/`.dat`, missing `dependencies.json`, unconfirmed DB-to-file replacement, or missing OpenShift/Harness/Autosys setting.

> **Interactive Checkpoint 1 (Missing & Required Items):** Surface the `REQ-*` list from Section 7 of `docs/<job_name>_migration_doc.md` directly to the user so they know exactly what is missing or needed.

---

### Phase 2: Interactive Redesign & Comparison Gate (STOP & CONFIRM)
Present the **As-Is vs. Proposed Redesign** summary alongside the **Missing & Required Items (`REQ-*`)** and ask the user to respond on:
1. **Missing Artifacts / Gaps (`REQ-*`)**: Supply missing files/values or confirm suggested defaults.
2. **Input Consolidation & DB-to-File Replacements**: Which Ab Initio inputs or DB tables are combined into which Python file(s) (`parquet` / `csv` / `fixed_width`) in `data/inputs/`, and their paths/delimiters.
3. **Flow Simplifications**: Proposed elimination of intermediate temp files or `Sort`+`Dedup` / multi-`Reformat` collapses into single-pass Polars `LazyFrame` pipelines.
4. **Output Parity & Business Rules**: Confirm **every exact Ab Initio output filename** (`data/outputs/`), delimiter, null representation, header/trailer rule, and the extracted `BR-*` business rules / `AC-*` acceptance criteria in the BRD.
5. **Dependencies (`dependencies.json`)**: Confirm the separate logging framework package/init function and internal accelerator wheels.
6. **Optional Infra & Org Docker Base Image**: Ask if the user wants to generate **optional** `helm/` (`Chart.yaml`, `values.yaml`) and `pipeline.yml` (CI/CD), and confirm the **organization base Docker image** for `Dockerfile` (checking agent/Devin memory/context first if available).

**Do NOT proceed to Phase 3 until the user responds. Once the user responds, update `docs/<job_name>_migration_doc.md` (recording their answers in Section 7) and `docs/<job_name>_business_requirements.md`, and execute Phase 3 & Phase 4 strictly according to the user's response.**

---

### Phase 3: Generate & Validate YAML Job Specification
1. Generate `<job_name>_migration.yaml` (YAML only) from [templates/migration-job-schema.yaml](templates/migration-job-schema.yaml).
2. Run the deterministic YAML validator:
   ```bash
   python .github/skills/abinitio-to-python/scripts/validate_migration_yaml.py <job_name>_migration.yaml --check-deps-file
   ```
3. Fix any validation errors before proceeding.

> **Interactive Checkpoint 2 (YAML Review):** Share a brief summary of `<job_name>_migration.yaml` (inputs, lookups, exact output filenames, OpenShift CPU/memory limits, CI/CD stage) and ask if the user wants any adjustments before generating Python code.

---

### Phase 4: Generate Resource-Efficient Python Project & Parity Tests
Generate the target project using this exact directory structure:

```text
configs/
  base.yaml                      # from templates/configs_base.yaml
  dev/local/config.yml           # from templates/configs_env.yml
  uat/gt1ecsuat1/config.yml      # from templates/configs_env.yml
data/
  inputs/                        # consolidated & DB-replaced input files
  lookups/                       # lookup reference files
  outputs/                       # exact Ab Initio output filenames
  rejects/                       # reject / error port outputs
  stage/                         # intermediate staged files (if any)
  audit/                         # audit, control & reconciliation files
  control/control.dat            # run date for date-related fields/inputs (defaults to current date if missing)
src/
  main.py                           # job entrypoint (from templates/job_runner_template.py)
  adapters/dependencies_adapter.py  # from templates/dependencies_adapter_template.py
  ...                               # modular packages/files as needed (e.g., transforms/, schemas/, utils/, jobs/)
abinitio/                        # original Ab Initio artifacts (.ksh, .mp, .xfr, .dml, .lkp, .cfg, .dat, .sh, .graph)
jil/
  <job_name>.jil                 # new Autosys JIL from templates/autosys_job.jil
tests/
  test_<job_name>_parity.py      # from templates/test_parity_template.py
helm/                            # OPTIONAL (generate only if user confirms in Phase 2; ONLY Chart.yaml & values.yaml)
  Chart.yaml                     # from templates/helm_Chart.yaml
  values.yaml                    # from templates/helm_values.yaml
pipeline.yml                     # OPTIONAL CI/CD pipeline (generate only if user confirms; use org/Devin context if available)
Dockerfile                       # OpenShift non-root Python image (from templates/Dockerfile; use org base image)
env.example                      # Mandatory ENVIRONMENT & CLUSTER (from templates/env.example)
entrypoint.sh                    # Container entrypoint script (from templates/entrypoint.sh)
requirements.txt                 # Python dependencies & wheels (from templates/requirements.txt)
<job_name>_migration.yaml        # Validated YAML job specification (Phase 3)
dependencies.json                # Logging framework & accelerator wheels
```

Scaffold the Python job from the production templates (organizing `src/` with `main.py` and any modular subfolders/files needed for transforms, schemas, or utilities):
- [templates/dependencies_adapter_template.py](templates/dependencies_adapter_template.py) -> `src/adapters/dependencies_adapter.py`
- [templates/job_runner_template.py](templates/job_runner_template.py) -> `src/main.py` (or `src/jobs/<job_name>.py`)
- [templates/test_parity_template.py](templates/test_parity_template.py) -> `tests/test_<job_name>_parity.py`

**Production Standards:**
1. **Polars Lazy + Streaming**: Use `scan_csv` / `scan_parquet`, `LazyFrame` expressions, and `sink_csv` / `sink_parquet` (or `.collect(streaming=True)`). Never use `.to_pandas()` on large datasets.
2. **OpenShift Resource Discipline**: Configure `POLARS_MAX_THREADS` and `streaming_chunk_size` from YAML; write atomically via `.tmp` + `os.replace`; clean up temp dirs in `finally:`.
3. **Separate Logging & Accelerator Wheels**: Always wire the logging framework and accelerator wheels from `dependencies.json` via `dependencies_adapter.py`.
4. **Exact Output Parity**: Output filenames, column order, formatting, and header/trailer records must match Ab Initio 1:1.
5. **Run Verification**: Execute `pytest tests/test_<job_name>_parity.py` and report exact results, output filenames, and any remaining placeholders.
