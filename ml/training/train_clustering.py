"""Train K-Means on RFM and persist cluster assignments to MySQL."""

from __future__ import annotations

import sys

import pandas as pd
from sqlalchemy import text

from ml.config import artifacts_dir, load_ml_config
from ml.evaluation.metrics import silhouette
from ml.evaluation.reports import write_clustering_card
from ml.features.rfm_features import build_rfm_features
from ml.models.clustering_model import ClusteringModel
from pipeline.load import make_engine
from pipeline.logging_config import configure_logging, get_logger
from pipeline.settings import load_settings

log = get_logger(__name__)

ASSIGNMENTS_TABLE = "ml_customer_clusters"


def _persist_assignments(engine, assignments: pd.DataFrame) -> None:
    with engine.begin() as conn:
        conn.execute(text(f"""
            CREATE TABLE IF NOT EXISTS {ASSIGNMENTS_TABLE} (
                customer_id BIGINT PRIMARY KEY,
                cluster INT NOT NULL,
                cluster_label VARCHAR(64) NOT NULL,
                created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            ) ENGINE=InnoDB
            """))
        conn.execute(text(f"TRUNCATE TABLE {ASSIGNMENTS_TABLE}"))
    assignments.to_sql(ASSIGNMENTS_TABLE, engine, if_exists="append", index=False, chunksize=2000)


def run() -> None:
    configure_logging()
    settings = load_settings()
    if settings.db is None:
        log.error("DB not configured")
        sys.exit(1)
    cfg = load_ml_config()
    cluster_cfg = cfg["clustering"]

    engine = make_engine(settings.db)
    df = build_rfm_features(engine)
    if df.empty:
        log.error("RFM features empty — run ETL first")
        sys.exit(1)

    feature_cols = cluster_cfg["features"]
    n_clusters = int(cluster_cfg.get("n_clusters", 4))

    model = ClusteringModel(
        feature_cols=feature_cols,
        n_clusters=n_clusters,
        scale=cluster_cfg.get("scale", True),
    )
    model.fit(df)

    clusters = model.predict(df)
    df_with = df.assign(cluster=clusters)
    df_with["cluster_label"] = model.label_clusters(df_with.rename(columns={"monetary": "monetary"}), clusters)

    Xv = df[feature_cols].values
    if model.scaler_ is not None:
        Xv = model.scaler_.transform(Xv)
    sil = silhouette(Xv, clusters.values)
    log.info("k=%d silhouette=%.4f", n_clusters, sil)

    summary = (
        df_with.groupby("cluster_label")
        .agg(
            customers=("customer_id", "count"),
            avg_recency=("recency_days", "mean"),
            avg_frequency=("frequency", "mean"),
            avg_monetary=("monetary", "mean"),
        )
        .round(2)
        .reset_index()
        .sort_values("avg_monetary", ascending=False)
    )

    artifact = model.save(artifacts_dir())
    log.info("Saved %s", artifact)

    _persist_assignments(engine, df_with[["customer_id", "cluster", "cluster_label"]])
    log.info("Persisted %d cluster assignments to %s", len(df_with), ASSIGNMENTS_TABLE)

    write_clustering_card(n_clusters, sil, summary)


if __name__ == "__main__":
    run()
