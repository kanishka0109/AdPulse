"""Central settings loader.

Reads .env and configs/pipeline.yaml and exposes a typed Settings object
to the rest of the pipeline.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any
from urllib.parse import quote_plus

import yaml
from dotenv import load_dotenv

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_PIPELINE_CONFIG = REPO_ROOT / "configs" / "pipeline.yaml"


@dataclass(frozen=True)
class DBSettings:
    host: str
    port: int
    user: str
    password: str
    name: str

    @property
    def url(self) -> str:
        return (
            f"mysql+pymysql://{self.user}:{quote_plus(self.password)}"
            f"@{self.host}:{self.port}/{self.name}?charset=utf8mb4"
        )

    @property
    def url_no_db(self) -> str:
        return f"mysql+pymysql://{self.user}:{quote_plus(self.password)}" f"@{self.host}:{self.port}/?charset=utf8mb4"


@dataclass(frozen=True)
class Settings:
    repo_root: Path
    raw_dir: Path
    processed_dir: Path
    profiling_dir: Path
    exports_dir: Path
    sources: dict[str, dict[str, Any]] = field(default_factory=dict)
    load: dict[str, Any] = field(default_factory=dict)
    validation: dict[str, Any] = field(default_factory=dict)
    db: DBSettings | None = None
    app_env: str = "local"


def _abs(repo_root: Path, p: str) -> Path:
    path = Path(p)
    return path if path.is_absolute() else repo_root / path


def load_settings(config_path: Path | None = None) -> Settings:
    """Load .env + pipeline.yaml into a Settings object."""
    load_dotenv(REPO_ROOT / ".env", override=False)
    cfg_path = config_path or DEFAULT_PIPELINE_CONFIG
    with open(cfg_path, "r", encoding="utf-8") as f:
        cfg: dict[str, Any] = yaml.safe_load(f) or {}

    paths = cfg.get("paths", {})
    raw_dir = _abs(REPO_ROOT, paths.get("raw_dir", "data/raw"))
    processed_dir = _abs(REPO_ROOT, paths.get("processed_dir", "data/processed"))
    profiling_dir = _abs(REPO_ROOT, paths.get("profiling_dir", "data/profiling"))
    exports_dir = _abs(REPO_ROOT, paths.get("exports_dir", "data/exports"))

    for d in (processed_dir, profiling_dir, exports_dir):
        d.mkdir(parents=True, exist_ok=True)

    db = None
    if all(k in os.environ for k in ("DB_HOST", "DB_PORT", "DB_USER", "DB_PASSWORD", "DB_NAME")):
        db = DBSettings(
            host=os.environ["DB_HOST"],
            port=int(os.environ["DB_PORT"]),
            user=os.environ["DB_USER"],
            password=os.environ["DB_PASSWORD"],
            name=os.environ["DB_NAME"],
        )

    return Settings(
        repo_root=REPO_ROOT,
        raw_dir=raw_dir,
        processed_dir=processed_dir,
        profiling_dir=profiling_dir,
        exports_dir=exports_dir,
        sources=cfg.get("sources", {}),
        load=cfg.get("load", {}),
        validation=cfg.get("validation", {}),
        db=db,
        app_env=os.environ.get("APP_ENV", "local"),
    )
