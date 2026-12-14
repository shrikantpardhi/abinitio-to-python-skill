#!/usr/bin/env python3
"""Validate a generated Ab Initio -> Python migration YAML specification."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

try:
    import yaml
except ImportError as exc:  # pragma: no cover
    raise SystemExit("PyYAML is required: pip install pyyaml") from exc


REQUIRED_TOP_KEYS = (
    "version",
    "metadata",
    "dependencies",
    "runtime",
    "inputs",
    "pipeline",
    "outputs",
)


def validate_spec(spec: dict[str, Any], check_deps_file: bool = False, base_dir: Path | None = None) -> list[str]:
    errors: list[str] = []

    for key in REQUIRED_TOP_KEYS:
        if key not in spec or spec[key] is None:
            errors.append(f"Missing required top-level key: '{key}'")

    metadata = spec.get("metadata") or {}
    if not metadata.get("job_name"):
        errors.append("metadata.job_name is required")

    deps = spec.get("dependencies") or {}
    deps_file = deps.get("dependencies_file")
    if not deps_file:
        errors.append("dependencies.dependencies_file is required")
    elif check_deps_file and base_dir is not None:
        resolved = base_dir / deps_file
        if not resolved.exists():
            errors.append(f"Referenced dependencies_file not found: {resolved}")
        else:
            try:
                json.loads(resolved.read_text(encoding="utf-8"))
            except json.JSONDecodeError as exc:
                errors.append(f"Invalid JSON in {resolved}: {exc}")

    logging_cfg = deps.get("logging_framework") or {}
    if not logging_cfg.get("package"):
        errors.append("dependencies.logging_framework.package is required")

    runtime = spec.get("runtime") or {}
    if runtime.get("platform") != "openshift":
        errors.append("runtime.platform must be 'openshift'")
    if runtime.get("orchestrator") != "harness_lightspeed":
        errors.append("runtime.orchestrator must be 'harness_lightspeed'")
    polars_cfg = runtime.get("polars") or {}
    if polars_cfg.get("streaming") is not True:
        errors.append("runtime.polars.streaming must be true for OpenShift memory efficiency")

    inputs = spec.get("inputs") or []
    if not isinstance(inputs, list) or not inputs:
        errors.append("inputs must be a non-empty list")

    outputs = spec.get("outputs") or []
    if not isinstance(outputs, list) or not outputs:
        errors.append("outputs must be a non-empty list")
    else:
        for idx, out in enumerate(outputs):
            if not out.get("exact_filename"):
                errors.append(f"outputs[{idx}].exact_filename is required for Ab Initio parity")

    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate migration YAML job specification.")
    parser.add_argument("yaml_path", type=Path, help="Path to <job_name>_migration.yaml")
    parser.add_argument(
        "--check-deps-file",
        action="store_true",
        help="Verify that dependencies.dependencies_file exists and is valid JSON",
    )
    args = parser.parse_args()

    if not args.yaml_path.exists():
        raise SystemExit(f"YAML file not found: {args.yaml_path}")

    spec = yaml.safe_load(args.yaml_path.read_text(encoding="utf-8"))
    if not isinstance(spec, dict):
        raise SystemExit("YAML root must be a mapping/object")

    errors = validate_spec(spec, check_deps_file=args.check_deps_file, base_dir=args.yaml_path.parent)
    if errors:
        print("VALIDATION FAILED:")
        for err in errors:
            print(f" - {err}")
        return 1

    print(f"VALIDATION PASSED: {args.yaml_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
