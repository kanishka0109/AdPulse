"""Train the churn model.

Run: `python -m ml.training.train_churn`
"""

from __future__ import annotations

import sys

from sklearn.model_selection import train_test_split

from ml.config import artifacts_dir, load_ml_config
from ml.evaluation.metrics import classification_metrics
from ml.evaluation.reports import write_churn_card
from ml.features.churn_features import build_churn_features
from ml.models.churn_model import ChurnModel
from pipeline.load import make_engine
from pipeline.logging_config import configure_logging, get_logger
from pipeline.settings import load_settings

log = get_logger(__name__)


def run() -> None:
    configure_logging()
    settings = load_settings()
    if settings.db is None:
        log.error("DB not configured")
        sys.exit(1)
    cfg = load_ml_config()
    churn_cfg = cfg["churn"]

    engine = make_engine(settings.db)
    df = build_churn_features(engine, recency_threshold_days=churn_cfg.get("recency_threshold_days", 60))
    if df.empty:
        log.error("No churn features — run the ETL first.")
        sys.exit(1)
    log.info("Loaded %d rows for churn training", len(df))

    feature_cols = churn_cfg["features"]
    target = churn_cfg["target_col"]

    X = df[feature_cols]
    y = df[target]

    X_tr, X_te, y_tr, y_te = train_test_split(
        X,
        y,
        test_size=churn_cfg.get("test_size", 0.2),
        random_state=cfg.get("random_seed", 42),
        stratify=y,
    )

    model = ChurnModel(feature_cols=feature_cols, params=churn_cfg["xgb_params"])
    model.fit(X_tr, y_tr)

    proba = model.predict_proba(X_te)
    metrics = classification_metrics(y_te, proba)
    log.info(
        "AUC=%.4f  acc=%.4f  prec=%.4f  rec=%.4f  f1=%.4f",
        metrics["auc"],
        metrics["accuracy"],
        metrics["precision"],
        metrics["recall"],
        metrics["f1"],
    )

    artifact_path = model.save(artifacts_dir())
    log.info("Saved %s", artifact_path)

    write_churn_card(metrics, model.feature_importance(), churn_cfg["xgb_params"])
    log.info("Wrote model card")


if __name__ == "__main__":
    run()
