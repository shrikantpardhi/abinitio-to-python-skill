"""Resource-efficient Polars/PyArrow batch job template for OpenShift & CI/CD."""

from __future__ import annotations

import datetime as dt
import json
import os
import re
import shutil
import tempfile
import time
from pathlib import Path
from typing import Any

import polars as pl
import yaml

from dependencies_adapter_template import init_logging, load_accelerators, load_dependencies_config


def resolve_run_date(control_file: Path) -> dt.date:
    """Read run date from data/control/control.dat; default to current date if missing or empty."""
    if control_file.exists():
        raw = control_file.read_text(encoding="utf-8").strip()
        if raw:
            match = re.search(r"(\d{4}-\d{2}-\d{2}|\d{8})", raw)
            if match:
                token = match.group(1)
                fmt = "%Y-%m-%d" if "-" in token else "%Y%m%d"
                return dt.datetime.strptime(token, fmt).date()
    return dt.date.today()


def load_runtime_config(environment: str | None = None, cluster: str | None = None) -> dict[str, Any]:
    """Load configs/base.yaml and merge configs/<ENVIRONMENT>/<CLUSTER>/config.yml."""
    env_name = environment or os.environ["ENVIRONMENT"]
    cluster_name = cluster or os.environ["CLUSTER"]
    base_path = Path("configs/base.yaml")
    env_path = Path(f"configs/{env_name}/{cluster_name}/config.yml")
    cfg: dict[str, Any] = yaml.safe_load(base_path.read_text(encoding="utf-8")) if base_path.exists() else {}
    if env_path.exists():
        env_cfg = yaml.safe_load(env_path.read_text(encoding="utf-8")) or {}
        for k, v in env_cfg.items():
            if isinstance(v, dict) and isinstance(cfg.get(k), dict):
                cfg[k].update(v)
            else:
                cfg[k] = v
    return cfg


def configure_polars_runtime(runtime_cfg: dict[str, Any]) -> None:
    """Configure Polars thread pool and streaming chunk size for OpenShift pod limits."""
    polars_cfg = runtime_cfg.get("polars", {})
    max_threads = str(polars_cfg.get("max_threads", os.environ.get("POLARS_MAX_THREADS", "2")))
    os.environ["POLARS_MAX_THREADS"] = max_threads

    chunk_size = polars_cfg.get("chunk_size")
    if chunk_size:
        pl.Config.set_streaming_chunk_size(int(chunk_size))


def atomic_sink_csv(
    lf: pl.LazyFrame,
    output_dir: Path,
    exact_filename: str,
    separator: str = "|",
    include_header: bool = False,
    null_value: str = "",
) -> Path:
    """Stream LazyFrame to a temp file and atomically rename to the exact Ab Initio filename."""
    output_dir.mkdir(parents=True, exist_ok=True)
    final_path = output_dir / exact_filename
    tmp_path = output_dir / f".{exact_filename}.tmp"

    lf.sink_csv(
        tmp_path,
        separator=separator,
        include_header=include_header,
        null_value=null_value,
    )
    os.replace(tmp_path, final_path)
    return final_path


def run_job(spec_path: Path) -> int:
    start_ts = time.monotonic()
    spec: dict[str, Any] = yaml.safe_load(spec_path.read_text(encoding="utf-8"))
    job_name = spec["metadata"]["job_name"]

    deps_path = spec_path.parent / spec["dependencies"]["dependencies_file"]
    deps_cfg = load_dependencies_config(deps_path)
    logger = init_logging(
        job_name=job_name,
        deps_cfg=deps_cfg,
        log_level=spec["dependencies"].get("logging_framework", {}).get("log_level", "INFO"),
    )
    accelerators = load_accelerators(deps_cfg, logger)
    configure_polars_runtime(spec["runtime"])

    tmp_root = Path(spec["runtime"].get("openshift", {}).get("tmp_dir", tempfile.gettempdir()))
    tmp_root.mkdir(parents=True, exist_ok=True)
    work_dir = Path(tempfile.mkdtemp(prefix=f"{job_name}_", dir=tmp_root))

    runtime_cfg = load_runtime_config()
    paths_cfg = runtime_cfg.get("paths", {})
    data_dirs = {
        "inputs": Path(paths_cfg.get("inputs_dir", "data/inputs")),
        "lookups": Path(paths_cfg.get("lookups_dir", "data/lookups")),
        "outputs": Path(paths_cfg.get("outputs_dir", "data/outputs")),
        "rejects": Path(paths_cfg.get("rejects_dir", "data/rejects")),
        "stage": Path(paths_cfg.get("stage_dir", "data/stage")),
        "audit": Path(paths_cfg.get("audit_dir", "data/audit")),
        "control": Path(paths_cfg.get("control_dir", "data/control")),
    }
    for d in data_dirs.values():
        d.mkdir(parents=True, exist_ok=True)

    control_file = Path(paths_cfg.get("control_file", str(data_dirs["control"] / "control.dat")))
    run_date = resolve_run_date(control_file)
    run_dt_compact = run_date.strftime("%Y%m%d")

    try:
        logger.info(
            "Job started",
            job_name=job_name,
            run_date=run_date.isoformat(),
            run_dt_compact=run_dt_compact,
            accelerators=list(accelerators.keys()),
        )

        # TODO: Replace with generated LazyFrame scan/lookup/transform pipeline from YAML stages
        # - Read from data_dirs["inputs"] and data_dirs["lookups"]
        # - Spill/stage intermediate Parquet in data_dirs["stage"] only if multi-phase
        # - Write exact Ab Initio outputs to data_dirs["outputs"] via atomic_sink_csv
        # - Write reject rows to data_dirs["rejects"] and audit metrics to data_dirs["audit"]
        audit_path = data_dirs["audit"] / f"{job_name}_audit.json"
        elapsed = round(time.monotonic() - start_ts, 3)
        audit_path.write_text(
            json.dumps({"job_name": job_name, "status": "SUCCESS", "elapsed_seconds": elapsed}, indent=2),
            encoding="utf-8",
        )
        logger.info("Job completed", job_name=job_name, elapsed_seconds=elapsed)
        return 0
    except FileNotFoundError as exc:
        logger.error("Input or config file missing", error=str(exc))
        return 1
    except Exception as exc:  # noqa: BLE001
        logger.error("Job failed during execution", error=str(exc))
        return 2
    finally:
        shutil.rmtree(work_dir, ignore_errors=True)


if __name__ == "__main__":
    raise SystemExit(run_job(Path(os.environ.get("MIGRATION_SPEC_PATH", "migration.yaml"))))
