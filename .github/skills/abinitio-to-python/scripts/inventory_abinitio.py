#!/usr/bin/env python3
"""Deterministic Ab Initio artifact scanner for Phase 1 migration discovery.

Scans a directory for .ksh, .sh, .cfg, .dat, .graph, .mp, .xfr, .dml, .lkp files
and emits a structured JSON summary of files, potential DB references, lookups,
parameters, and output filename candidates.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path
from typing import Any

SUPPORTED_EXTENSIONS = {
    ".ksh",
    ".sh",
    ".cfg",
    ".dat",
    ".graph",
    ".mp",
    ".xfr",
    ".dml",
    ".lkp",
}

DB_PATTERNS = re.compile(
    r"\b(Input_Table|Output_Table|Update_Table|Join_with_DB|m_db|\.dbc|ora_|sqlplus|db2|teradata|snowflake)\b",
    re.IGNORECASE,
)
PARAM_PATTERN = re.compile(r"\$\{?([A-Z][A-Z0-9_]{1,})\}?")
DML_FIELD_PATTERN = re.compile(
    r"^\s*(string|decimal|integer|date|datetime|packed|utf8|void)\s*\([^)]*\)\s+([a-zA-Z_][a-zA-Z0-9_]*)",
    re.MULTILINE,
)
OUTPUT_CANDIDATE_PATTERN = re.compile(
    r"([A-Za-z0-9_./${}-]+\.(?:dat|csv|txt|out|parquet|gz))",
    re.IGNORECASE,
)
COMPONENT_PATTERN = re.compile(
    r"\b(Input_File|Output_File|Input_Table|Output_Table|Reformat|Filter_by_Expression|"
    r"Join|Rollup|Scan|Sort|Dedup_Sorted|Lookup|Normalize|Denormalize_Sorted|"
    r"Gather|Concatenate|Partition_by_Key|Partition_by_Expression|Replicate|Broadcast|Fuse)\b",
    re.IGNORECASE,
)
PHASE_PATTERN = re.compile(r"\bphase\s*[:=]?\s*(\d+)\b", re.IGNORECASE)
ARTIFACT_REF_PATTERN = re.compile(r"([A-Za-z0-9_./${}-]+\.(?:dml|xfr|lkp|cfg|ksh|sh))", re.IGNORECASE)


def scan_file(path: Path, root: Path) -> dict[str, Any]:
    text = path.read_text(encoding="utf-8", errors="replace")
    ext = path.suffix.lower()
    rel = str(path.relative_to(root)).replace("\\", "/")

    info: dict[str, Any] = {
        "path": rel,
        "extension": ext,
        "size_bytes": path.stat().st_size,
        "line_count": len(text.splitlines()),
        "parameters": sorted(set(PARAM_PATTERN.findall(text))),
        "db_indicators": sorted(set(DB_PATTERNS.findall(text))),
        "referenced_artifacts": sorted(set(ARTIFACT_REF_PATTERN.findall(text)))[:50],
        "file_references": sorted(set(OUTPUT_CANDIDATE_PATTERN.findall(text)))[:50],
    }

    if ext in {".mp", ".graph"}:
        info["components"] = sorted(set(COMPONENT_PATTERN.findall(text)))
        info["phases"] = sorted({int(p) for p in PHASE_PATTERN.findall(text)})

    if ext == ".dml":
        fields = [
            {"type": m.group(1), "name": m.group(2)}
            for m in DML_FIELD_PATTERN.finditer(text)
        ]
        info["dml_fields"] = fields

    return info


def main() -> int:
    parser = argparse.ArgumentParser(description="Scan Ab Initio artifacts for migration discovery.")
    parser.add_argument("source_dir", type=Path, help="Directory containing Ab Initio artifacts")
    parser.add_argument("-o", "--output", type=Path, help="Optional JSON output file path")
    args = parser.parse_args()

    if not args.source_dir.exists():
        raise SystemExit(f"Source directory not found: {args.source_dir}")

    artifacts: list[dict[str, Any]] = []
    by_ext: dict[str, int] = {}

    for path in sorted(args.source_dir.rglob("*")):
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS:
            ext = path.suffix.lower()
            by_ext[ext] = by_ext.get(ext, 0) + 1
            artifacts.append(scan_file(path, args.source_dir))

    summary = {
        "source_dir": str(args.source_dir),
        "total_files": len(artifacts),
        "counts_by_extension": by_ext,
        "has_db_indicators": any(a["db_indicators"] for a in artifacts),
        "artifacts": artifacts,
    }

    payload = json.dumps(summary, indent=2)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(payload, encoding="utf-8")
    else:
        print(payload)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
