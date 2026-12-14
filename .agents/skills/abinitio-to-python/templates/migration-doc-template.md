# Ab Initio Migration Analysis: `<JOB_NAME>`

## 1. Executive Summary
- **Source Wrapper(s)**: `<.ksh / .sh files>`
- **Source Graph(s)**: `<.mp / .graph files>`
- **Configuration / Data Files**: `<.cfg / .dat files>`
- **Target Platform**: Python (Polars / PyArrow) on OpenShift + CI/CD
- **Dependencies Config**: `<dependencies.json path>`
- **Key Redesign Highlights**:
  - `<e.g., Consolidated 3 Ab Initio inputs into 1 Parquet/CSV input file>`
  - `<e.g., Replaced DB table lookup with flat/Parquet reference file>`

## 2. Input / Output Inventory

### 2.1 As-Is Ab Initio Inputs
| # | Logical Name | Source Type (File / DB) | Original Path / Filename | DML File | Delimiter / Format | Est. Volume / Role |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

### 2.2 Proposed Python Inputs (Post-Consolidation / DB-to-File)
| # | Python Input ID | Consolidated From (As-Is #) | Target Format (CSV/Parquet/Fixed) | Path / Pattern | Schema / Notes |
|---|---|---|---|---|---|
| 1 | | | | | |

### 2.3 Output Inventory (Exact Ab Initio Parity)
| # | Logical Name | **Exact Ab Initio Output Filename** | DML File | Delimiter / Format | Header / Trailer Rules | Reject / Error Port? |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

## 3. Lookups & Reference Data Inventory
| # | Lookup Name (`.lkp`) | Lookup File / Source | Key Column(s) | Value Column(s) | Match Type (Exact / Range) | Missing-Key Behavior |
|---|---|---|---|---|---|---|
| 1 | | | | | | |

## 4. Complete Workflow & Component Breakdown

### 4.1 Wrapper & Orchestration Logic (`.ksh` / `.sh` / `.cfg`)
- **Parameters & Date Tokens**: `<list all parameters>`
- **Pre-Processing Checks**: `<file checks, zero-byte checks, env setup>`
- **Post-Processing & Archiving**: `<header/trailer, compression, archiving, exit codes>`

### 4.2 Graph Phases & Components (`.mp` / `.graph`)
For each phase and component:
1. **Phase `<N>` — `<Component Name>` (`<Component Type>`)**
   - **Inputs / Ports**: `<in, reject, error>`
   - **Transform / Logic (`.xfr`)**:
     | Target Field | Source Field(s) | Transformation Rule / Expression | Null / Error Handling |
     |---|---|---|---|
     | | | | |

## 5. End-to-End Workflow Diagram
```mermaid
flowchart LR
  %% Replace with actual inputs, lookups, transforms, and exact output filenames
  IN1["Input 1"] --> T1["Reformat / Filter"]
  LKP1["Lookup 1"] --> J1["Join / Lookup"]
  T1 --> J1
  J1 --> OUT1["Exact Output Filename"]
```

## 6. As-Is vs. Redesigned Python Flow Comparison
| Aspect | As-Is Ab Initio | Proposed Python (Polars/PyArrow) | Impact / Question for User |
|---|---|---|---|
| Inputs | | | |
| Lookups / DB | | | |
| Processing | | | |
| Outputs | | Exact filename & schema preserved | |
| Dependencies | | `dependencies.json` (logging + accelerator wheels) | |

## 7. Missing Artifacts, Open Questions & Required User Inputs
*(Document everything missing or ambiguous so the user can confirm before Phase 3/4.)*

| ID | Category | Missing / Ambiguous Item | Why Required | Question / Suggested Default | User Response |
|---|---|---|---|---|---|
| `REQ-001` | Missing File | `<e.g., missing .dml or .xfr referenced in .mp>` | Needed for exact schema/transform | `<Provide file or confirm inference>` | |
| `REQ-002` | DB-to-File / Consolidation | `<e.g., DB table X -> flat/Parquet file>` | Python uses file inputs instead of DB | `<Confirm file format & path in data/inputs/>` | |
| `REQ-003` | Dependencies | `<e.g., dependencies.json / logging / wheels>` | Required for logging & accelerator wiring | `<Provide dependencies.json or confirm adapter>` | |
| `REQ-004` | OpenShift / CI-CD / Autosys | `<e.g., CPU/mem limits, pipeline_id, JIL machine>` | Needed for `jil/` & optional `helm/`/`pipeline.yml` | `<Provide values or confirm defaults>` | |
| `REQ-005` | Optional Infra & Base Image | `Generate helm/ & pipeline.yml? Org base Docker image?` | `helm/` and `pipeline.yml` are optional; base image varies by org | `<Confirm yes/no for helm/ & pipeline.yml + base image>` | |
