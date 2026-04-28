"""Train the daily revenue forecast and emit a CSV for downstream consumers."""

from __future__ import annotations

import sys

from ml.config import artifacts_dir, load_ml_config
from ml.evaluation.metrics import mape
from ml.evaluation.reports import write_forecast_card
from ml.features.forecast_features import build_daily_metric
from ml.models.forecast_model import ForecastModel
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
    f_cfg = cfg["forecast"]

    engine = make_engine(settings.db)
    df = build_daily_metric(engine, metric=f_cfg.get("metric", "revenue"))
    if df.empty:
        log.error("No daily metric — run ETL first")
        sys.exit(1)
    log.info("Training on %d daily points (%s -> %s)", len(df), df["ds"].min(), df["ds"].max())

    model = ForecastModel(params=f_cfg.get("prophet_params", {}))
    model.fit(df)

    horizon = int(f_cfg.get("horizon_days", 30))
    fcst = model.predict(horizon)
    out_csv = settings.exports_dir / "forecast.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    fcst.to_csv(out_csv, index=False)
    log.info("Wrote forecast CSV: %s", out_csv)

    artifact = model.save(artifacts_dir())
    log.info("Saved %s (backend=%s)", artifact, model.backend)

    in_sample = fcst[fcst["ds"].isin(df["ds"])].merge(df, on="ds", how="inner")
    m = mape(in_sample["y"], in_sample["yhat"])
    log.info("In-sample MAPE: %.4f", m)
    write_forecast_card(horizon, model.backend, m, fcst.tail(7))


if __name__ == "__main__":
    run()
