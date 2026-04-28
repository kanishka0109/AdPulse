"""ML config loader (configs/ml.yaml)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from pipeline.settings import REPO_ROOT

ML_CONFIG_PATH = REPO_ROOT / "configs" / "ml.yaml"


def load_ml_config(path: Path | None = None) -> dict[str, Any]:
    cfg_path = path or ML_CONFIG_PATH
    with open(cfg_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def artifacts_dir() -> Path:
    cfg = load_ml_config()
    p = REPO_ROOT / cfg.get("artifacts_dir", "ml/artifacts")
    p.mkdir(parents=True, exist_ok=True)
    return p
