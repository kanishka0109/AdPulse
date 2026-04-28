"""Loads configs/logging.yaml and configures module-level loggers."""

from __future__ import annotations

import logging
import logging.config
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_LOGGING_CONFIG = REPO_ROOT / "configs" / "logging.yaml"


def configure_logging(config_path: Path | None = None) -> None:
    """Configure logging once per process. Safe to call multiple times."""
    cfg_path = config_path or DEFAULT_LOGGING_CONFIG
    if not cfg_path.exists():
        logging.basicConfig(
            level=logging.INFO,
            format="%(asctime)s | %(levelname)-7s | %(name)s | %(message)s",
        )
        return

    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg = yaml.safe_load(f)

    log_path = cfg.get("handlers", {}).get("file", {}).get("filename")
    if log_path:
        Path(REPO_ROOT / log_path).parent.mkdir(parents=True, exist_ok=True)

    logging.config.dictConfig(cfg)


def get_logger(name: str) -> logging.Logger:
    return logging.getLogger(name)
