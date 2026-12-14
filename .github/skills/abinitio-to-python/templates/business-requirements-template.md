# Business Requirements Document (BRD): `<JOB_NAME>`

## 1. Business Objective & Scope
- **Business Purpose**: `<Plain-English summary of what business process this job supports>`
- **Upstream Producers**: `<Systems/teams providing inputs>`
- **Downstream Consumers**: `<Systems/teams consuming exact Ab Initio output files>`
- **Execution Cadence & SLA**: `<Daily/Monthly/Batch window from .ksh/.cfg>`
- **In Scope**: `<Migrating Ab Initio logic to OpenShift Python (Polars/PyArrow) orchestrated by Harness Lightspeed>`
- **Out of Scope**: `<Upstream extract changes, downstream consumer changes>`

## 2. Business Rules Catalog
*(Extracted from `.xfr`, `.mp`, `.lkp`, and `.ksh` logic and translated into business language.)*

| Rule ID | Category (Filter / Calculation / Enrichment / Aggregation / Routing) | Business Rule Description | Source Artifact & Component | Target Field / Output |
|---|---|---|---|---|
| `BR-001` | | | `<graph.mp / transform.xfr>` | |
| `BR-002` | | | | |

## 3. Data Quality, Validation & Exception Handling
| Rule ID | Condition / Trigger | Business Action (Reject / Default / Abort) | Logging & Alerting Requirement |
|---|---|---|---|
| `DQ-001` | | | Logged via `dependencies.json` logging framework |

## 4. Input & Output Business Contracts
### 4.1 Business Inputs (Including Consolidated / DB-to-File Sources)
| Input ID | Business Entity | Source Change (As-Is -> Python) | Key Business Identifiers |
|---|---|---|---|
| | | | |

### 4.2 Business Outputs (Exact Filename Parity)
| Output ID | **Exact Ab Initio Output Filename** | Business Purpose | Delivery Format & Header/Trailer |
|---|---|---|---|
| | | | |

## 5. Non-Functional Requirements (OpenShift & Harness Lightspeed)
- **Performance & Memory**: Must stream data within OpenShift pod limits (`<cpu_limit>`, `<memory_limit>`).
- **Observability**: Structured job start/end, row-count, and error telemetry via the configured logging framework and accelerator wheels in `dependencies.json`.
- **Reliability**: Atomic output writes and deterministic Harness Lightspeed exit codes (`0` = success, `1` = input/config error, `2` = runtime error, `3` = parity failure).

## 6. Acceptance Criteria
| Criteria ID | Description | Verification Method |
|---|---|---|
| `AC-001` | Output filename(s) match Ab Initio 1:1 (`<EXACT_FILENAME>`) | `tests/test_<job_name>_parity.py` |
| `AC-002` | All `BR-*` business rules produce identical output values & row counts | Parity test against `.dat` / baseline |
| `AC-003` | Job completes within OpenShift memory & CPU limits | OpenShift / local streaming run |
