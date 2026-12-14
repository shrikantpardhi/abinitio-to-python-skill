---
mode: agent
description: Interactive Ab Initio to Python (Polars/PyArrow) migration workflow for OpenShift & Harness Lightspeed.
---

Use the `abinitio-to-python` skill in `.github/skills/abinitio-to-python/SKILL.md`.

Start **Phase 1** on the Ab Initio artifacts in `${input:source_dir:the workspace}`:
1. Run `python .github/skills/abinitio-to-python/scripts/inventory_abinitio.py` on the source folder.
2. Generate `docs/<job_name>_business_requirements.md` (business rules `BR-*`, data quality `DQ-*`, and acceptance criteria `AC-*`) and `docs/<job_name>_migration_doc.md` (full I/O inventory, lookups, `.xfr`/`.mp`/`.ksh` workflow, Mermaid diagram, and Section 7 `REQ-*` missing/required items).
3. Pause at **Checkpoint 2** to present what is missing/required from me (`REQ-*`) alongside the As-Is vs. Proposed Redesign comparison (input consolidations, DB-to-file replacements, `dependencies.json`, exact Ab Initio output filenames), then apply my responses before generating the YAML spec and Python project.
