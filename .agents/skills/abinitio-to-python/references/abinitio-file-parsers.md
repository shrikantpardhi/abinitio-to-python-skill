# Ab Initio File Parsing Reference

Use this guide when extracting metadata, schemas, business rules, and orchestration logic from Ab Initio artifacts.

## 1. `.ksh` / `.sh` (Wrapper & Orchestration Scripts)
Extract:
- **Environment & `.cfg` sourcing**: `export`, `. ./env.cfg`, `AI_*` variables, `AB_*` paths.
- **Input/Output File Resolution**: Date tokens (`$(date ...)`, `$RUN_DT`, `$BUS_DT`), input directory variables, exact output filename construction, header/trailer `cat`/`echo`/`wc -l` post-processing.
- **Graph Invocation**: `air sandbox run <graph>.mp ...` or `mp run` flags (`-param`, `-P`).
- **Pre/Post Checks & Error Handling**: Zero-byte checks, file-exists checks, archive/cleanup `mv`/`gzip`, non-zero exit codes, and email/alert hooks.

## 2. `.cfg` (Configuration Files)
Extract:
- Sandbox roots, landing/outbound directories, lookup directories.
- Database connection names (flag these for **DB-to-file replacement** in Python).
- Parallelism / layout depth (`AI_MFS_DEPTH`, `MAX_CORE`), batch sizes, encoding.

## 3. `.mp` / `.graph` (Graph Topology, Phases & MFS)
Extract:
- **Phases (`phase 0`, `phase 1`, ...)**: Dependency barriers where phase `N-1` finishes writing before phase `N` reads (critical when phase `N-1` builds a lookup or output consumed in phase `N`).
- **MFS & Parallelism**: `Partition by Key`, `Partition by Expression`, `Partition by Round-robin`, `Broadcast`, `Replicate`, `Gather`, `Concatenate`, `Merge`.
- **Core Components**:
  - `Input File` / `Output File` / `Input Table` / `Output Table`
  - `Reformat`, `Filter by Expression`, `Join`, `Rollup`, `Scan`, `Sort`, `Dedup Sorted`, `Lookup`, `Normalize`, `Denormalize Sorted`, `Fuse`, `Redefine Format`
- **Flows & Ports**: `in`, `out`, `reject`, `error`, `log`, `unused`. Document `reject`/`error` ports explicitly—route them to `data/rejects/` rather than silently dropping records.

## 4. `.dml` (Data Manipulation Language — Record Formats)
Extract:
- **Record Structure**: `record ... end`
- **Field Types & Polars Mapping**:
  - `string("\x01")` / `string("|")` / `string(N)` -> `pl.Utf8` (note fixed-width `N` for padding/trimming on output)
  - `ebcdic string(N)` -> decode `cp037`/`cp500` during ingestion before Polars processing
  - `decimal(N)` / `decimal(N, M)` / `decimal("|")` / `packed decimal(N)` -> `pl.Decimal(precision, scale)` (preferred for financial precision) or `pl.Float64` / `pl.Int64`
  - `integer(N)` / `big endian integer(4)` -> `pl.Int64` / `pl.Int32`
  - `date("YYYY-MM-DD")` / `date("YYYYMMDD")` -> `pl.Date` (preserve exact output format string!)
  - `datetime("YYYY-MM-DD HH24:MI:SS")` -> `pl.Datetime`
- **Delimiters & Encoding**: Field delimiter (`|`, `,`, `\t`, `\x01`), record delimiter (`\n`, `\r\n`), EBCDIC/ASCII/UTF-8, `NULL` representation (`NULL(...)`, `""`).
- **Conditional / Vector DML**: `if (...) ... else ...` (multi-record-type files with header/detail/trailer) or `record ...[N]` vectors (flattening via `Normalize` -> Polars `.explode()`).

## 5. `.xfr` (Transform Rules)
Extract:
- `out.* :: ...` direct mappings and expressions.
- Local variables (`let ...`), helper functions, `if / else` branches, `force_error`, `is_valid`, `is_defined`, `is_null`.
- String functions (`string_lrtrim`, `string_substring`, `string_concat`, `string_lpad`), date math (`datetime_add`, `date_difference_days`), lookup calls (`lookup("lkp_name", key)`).
- Aggregation functions in `Rollup` (`sum`, `count`, `first`, `last`, `min`, `max`, `concatenation`).

## 6. `.lkp` (Lookup Definitions)
Extract:
- Lookup file path and `.dml` format.
- Lookup key expression(s) and return field(s).
- Lookup mode: exact match, range/interval (`interval_bottom`, `interval_top`), or multi-match (`lookup_next`).
- Missing-key behavior: `NULL`, default value, or `force_error`/reject.

## 7. `.dat` (Data / Control / Sample Files)
Extract:
- Header/trailer record formats (e.g., `H|YYYYMMDD|...`, `T|ROW_COUNT`).
- Sample rows to validate `.dml` delimiters, date formats, and edge cases.
- Seed/reference values if `.dat` acts as a small static lookup.
