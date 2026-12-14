"""Adapter for loading the separate logging framework and accelerator wheels from dependencies.json."""

from __future__ import annotations

import importlib
import json
import logging
import sys
from pathlib import Path
from typing import Any


class _FallbackJsonLogger:
    """Structured JSON fallback used only if the configured logging wheel is unavailable locally."""

    def __init__(self, name: str, level: str = "INFO") -> None:
        self._logger = logging.getLogger(name)
        self._logger.setLevel(getattr(logging, level.upper(), logging.INFO))
        if not self._logger.handlers:
            handler = logging.StreamHandler(sys.stdout)
            handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s %(message)s"))
            self._logger.addHandler(handler)

    def info(self, msg: str, **kwargs: Any) -> None:
        self._logger.info("%s | %s", msg, json.dumps(kwargs) if kwargs else "")

    def warning(self, msg: str, **kwargs: Any) -> None:
        self._logger.warning("%s | %s", msg, json.dumps(kwargs) if kwargs else "")

    def error(self, msg: str, **kwargs: Any) -> None:
        self._logger.error("%s | %s", msg, json.dumps(kwargs) if kwargs else "")


def load_dependencies_config(deps_path: Path) -> dict[str, Any]:
    if not deps_path.exists():
        raise FileNotFoundError(f"dependencies.json not found at {deps_path}")
    return json.loads(deps_path.read_text(encoding="utf-8"))


def init_logging(job_name: str, deps_cfg: dict[str, Any], log_level: str = "INFO") -> Any:
    """Initialize the separate logging framework declared in dependencies.json."""
    log_spec = deps_cfg.get("logging", {})
    module_name = log_spec.get("module")
    init_fn_name = log_spec.get("init_function", "setup_logger")

    if module_name:
        try:
            mod = importlib.import_module(module_name)
            init_fn = getattr(mod, init_fn_name)
            return init_fn(job_name=job_name, level=log_level)
        except ImportError:
            pass

    logger = _FallbackJsonLogger(job_name, level=log_level)
    logger.warning(
        "Configured logging wheel not installed; using structured fallback",
        configured_module=module_name,
    )
    return logger


def load_accelerators(deps_cfg: dict[str, Any], logger: Any) -> dict[str, Any]:
    """Import internal accelerator wheels declared in dependencies.json."""
    loaded: dict[str, Any] = {}
    for wheel in deps_cfg.get("accelerator_wheels", []):
        name = wheel.get("name", "unknown")
        module_name = wheel.get("module")
        if not module_name:
            continue
        try:
            loaded[name] = importlib.import_module(module_name)
            logger.info("Loaded accelerator wheel", wheel=name, module=module_name)
        except ImportError:
            logger.warning("Accelerator wheel not installed", wheel=name, module=module_name)
    return loaded
