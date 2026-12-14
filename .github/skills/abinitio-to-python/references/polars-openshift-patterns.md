# Polars / PyArrow Patterns for OpenShift & Harness Lightspeed

Use these patterns when generating Python migration code from the YAML job specification.

## 1. Ab Initio Component -> Polars LazyFrame Mapping

| Ab Initio Component | Polars Lazy Pattern | Notes |
|---|---|---|
| `Input File` (delimited) | `pl.scan_csv(path, separator=..., schema_overrides=..., null_values=...)` | Use `schema_overrides` from `.dml` to avoid costly type inference. |
| `Input File` (Parquet) | `pl.scan_parquet(path)` | Preferred when consolidating multiple Ab Initio/DB inputs. |
| `Input File` (fixed-width) | `pl.scan_csv(..., separator="\n", has_header=False)` + `.str.slice(offset, length)` | Parse slices lazily without loading full file into Python strings. |
| `Filter by Expression` | `.filter(pl.col(...) ...)` | Push filters as early as possible for predicate pushdown. |
| `Reformat` | `.with_columns([...]).select([...])` | Map `.xfr` expressions to vectorized Polars expressions; avoid `.map_elements()`. |
| `Lookup` (exact) | `lf.join(lkp_lf, on=[...], how="left")` | Use `broadcast` / small lookup `LazyFrame`; handle missing keys with `.fill_null(...)`. |
| `Lookup` (range/interval) | `lf.sort(key).join_asof(lkp_lf.sort(key), on=key, strategy="backward")` | Validate interval upper bound with `.filter(...)` if closed interval. |
| `Join` | `left.join(right, on=[...], how="inner" \| "left" \| "full")` | Suffix overlapping columns explicitly; route unmatched to reject if `.mp` has reject port. |
| `Rollup` | `.group_by([...]).agg([...])` | Use `pl.col(...).sum()`, `.first()`, `.last()`, `.len()`. |
| `Sort` + `Dedup Sorted` | `.sort([...]).unique(subset=[...], keep="first" \| "last")` | Or `.group_by(keys).first()` when order isn't strictly needed. |
| `Scan` (running total/seq) | `.with_columns(pl.col("x").cum_sum().over("group"))` | Use window functions `.over(...)`. |
| `Normalize` (vector flatten) | `.explode("vector_col")` | Flattens repeating groups/arrays into multiple rows. |
| `Denormalize Sorted` | `.group_by([...]).agg(pl.col("x"))` | Collects child rows into list/array or delimited string. |
| `Partition` + `Gather` | Collapse into single `LazyFrame` (or `pl.concat([...])`) | MFS parallelism is handled natively by Polars multithreading. |
| `Replicate` | Reuse the same `LazyFrame` variable across branches | Avoid re-scanning the input file; stage to `data/stage/*.parquet` only if reused across heavy phases. |
| `Phase Barrier` | Single `LazyFrame` DAG, or `sink_parquet("data/stage/...")` | Stage to `data/stage/` only when phase `N-1` builds a file/lookup read by phase `N`. |
| `Reject / Error Port` | Split via `.filter(~valid_expr)` -> `sink_csv("data/rejects/...")` | Never silently drop reject rows; log reject counts to `data/audit/`. |
| `Output File` | `lf.sink_csv(out_path, separator=..., include_header=...)` or `sink_parquet` | **Always** stream to `data/outputs/` with `sink_*` or `.collect(streaming=True)`. |

## 2. OpenShift Resource Efficiency Rules
1. **Memory-Bounded Execution**:
   - Never call `.collect()` without `streaming=True` on large datasets; prefer `sink_csv` / `sink_parquet`.
   - Never convert large `LazyFrame`s to Pandas (`.to_pandas()`) or Python `list[dict]`.
   - Set `POLARS_MAX_THREADS` from `os.environ.get("POLARS_MAX_THREADS")` or cgroup CPU limit so Polars doesn't oversubscribe threads in OpenShift.
   - Use `pl.Config.set_streaming_chunk_size(...)` if configured in YAML `runtime.polars.chunk_size`.
2. **Ephemeral Storage Hygiene**:
   - Write intermediate/temp files only to configured `TMPDIR` (e.g., `/tmp/work`) and clean up in `finally:`.
   - Write outputs atomically (write to `<exact_filename>.tmp`, then `os.replace` to `<exact_filename>`).
3. **Exact Output Parity**:
   - Preserve exact Ab Initio output filename, extension, delimiter, date/decimal formatting, null representation, and header/trailer records.
   - If Ab Initio writes a trailer with record count, compute `row_count` efficiently (e.g., `pl.scan_csv(out_path).select(pl.len()).collect().item()`) and append trailer without loading the file into memory.

## 3. Separate Logging Framework & Accelerator Wheels (`dependencies.json`)
- Read logging framework and accelerator wheel configuration from `dependencies.json` / YAML `dependencies`.
- Isolate external/internal wheel imports in `src/adapters/dependencies_adapter.py`:
  - `get_logger(job_name, config)`: initializes the separate logging framework (or falls back to structured JSON logging if running locally without the wheel).
  - `get_accelerators(config)`: exposes registered accelerator wheel helpers (file I/O, DML reader, metrics emitter, Harness Lightspeed hooks).

## 4. Harness Lightspeed Integration
- Emit structured start/stage/end events and row-count/duration metrics via the logging framework.
- Return deterministic exit codes:
  - `0`: Success (all outputs written and parity checks passed)
  - `1`: Configuration / input validation failure (missing file, schema mismatch)
  - `2`: Runtime / transformation / reject-threshold failure
  - `3`: Output parity / post-check failure
