"""Markdown evaluation report writers."""

from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd

from pipeline.settings import REPO_ROOT

CARDS_DIR = REPO_ROOT / "docs" / "ml_model_cards"


def write_churn_card(metrics: dict, importance: pd.DataFrame, params: dict) -> Path:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    path = CARDS_DIR / "churn_model.md"
    lines = [
        "# Churn Model — Card",
        "",
        f"_Generated: {datetime.utcnow().isoformat(timespec='seconds')}Z_",
        "",
        "## Task",
        "Binary classification of customers as churned (no purchase in last N days) vs active.",
        "",
        "## Metrics (held-out test set)",
        "",
        "| Metric | Value |",
        "|---|---|",
        f"| AUC | {metrics['auc']:.4f} |",
        f"| Accuracy | {metrics['accuracy']:.4f} |",
        f"| Precision | {metrics['precision']:.4f} |",
        f"| Recall | {metrics['recall']:.4f} |",
        f"| F1 | {metrics['f1']:.4f} |",
        "",
        "## Top Features",
        "",
        importance.head(10).to_markdown(index=False),
        "",
        "## Hyperparameters",
        "",
        "```yaml",
        *[f"{k}: {v}" for k, v in params.items()],
        "```",
        "",
        "## Limitations",
        "- Churn label is heuristic (recency threshold) — not an explicit ground-truth churn flag.",
        "- Trained on historical Kaggle data; behavior may not generalize to live operations.",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_clustering_card(n_clusters: int, sil: float, summary: pd.DataFrame) -> Path:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    path = CARDS_DIR / "clustering_model.md"
    lines = [
        "# Clustering Model — Card",
        "",
        f"_Generated: {datetime.utcnow().isoformat(timespec='seconds')}Z_",
        "",
        f"K-Means with k={n_clusters} on RFM features (recency_days, frequency, monetary).",
        "",
        f"**Silhouette score:** {sil:.4f}",
        "",
        "## Cluster Summary",
        "",
        summary.to_markdown(index=False),
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def write_forecast_card(horizon: int, backend: str, mape_value: float, head: pd.DataFrame) -> Path:
    CARDS_DIR.mkdir(parents=True, exist_ok=True)
    path = CARDS_DIR / "forecast_model.md"
    lines = [
        "# Forecast Model — Card",
        "",
        f"_Generated: {datetime.utcnow().isoformat(timespec='seconds')}Z_",
        "",
        f"Backend: **{backend}**, horizon: **{horizon} days**",
        f"In-sample MAPE: **{mape_value:.4f}**" if mape_value == mape_value else "MAPE: n/a",
        "",
        "## Forecast head",
        "",
        head.to_markdown(index=False),
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path
