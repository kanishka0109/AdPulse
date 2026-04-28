"""Chatbot config loader (configs/chatbot.yaml)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import yaml

from pipeline.settings import REPO_ROOT

CHATBOT_CONFIG_PATH = REPO_ROOT / "configs" / "chatbot.yaml"


def load_chatbot_config(path: Path | None = None) -> dict[str, Any]:
    cfg_path = path or CHATBOT_CONFIG_PATH
    with open(cfg_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}
