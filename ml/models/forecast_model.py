"""Prophet wrapper with a standard fit/predict interface.

Falls back to a simple linear regression on day-ordinals if Prophet is not
installed (Prophet has heavy native deps that fail on some Windows setups).
"""

from __future__ import annotations

import pickle
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


def _try_import_prophet() -> Any | None:
    try:
        from prophet import Prophet  # type: ignore

        return Prophet
    except Exception:  # noqa: BLE001
        return None


@dataclass
class ForecastModel:
    params: dict[str, Any] = field(default_factory=dict)
    backend: str = "prophet"  # 'prophet' or 'linear'
    model_: Any | None = None
    history_: pd.DataFrame | None = None

    def fit(self, df: pd.DataFrame) -> "ForecastModel":
        if not {"ds", "y"}.issubset(df.columns):
            raise ValueError("df must have columns ds, y")
        self.history_ = df.copy()
        Prophet = _try_import_prophet()
        if Prophet is not None:
            m = Prophet(
                yearly_seasonality=self.params.get("yearly_seasonality", True),
                weekly_seasonality=self.params.get("weekly_seasonality", True),
                daily_seasonality=self.params.get("daily_seasonality", False),
                seasonality_mode=self.params.get("seasonality_mode", "additive"),
            )
            m.fit(df)
            self.model_ = m
            self.backend = "prophet"
        else:
            x = (df["ds"] - df["ds"].min()).dt.days.values.reshape(-1, 1)
            y = df["y"].values
            from sklearn.linear_model import LinearRegression

            self.model_ = LinearRegression().fit(x, y)
            self.backend = "linear"
        return self

    def predict(self, horizon_days: int) -> pd.DataFrame:
        if self.model_ is None or self.history_ is None:
            raise RuntimeError("Model not fitted")
        if self.backend == "prophet":
            future = self.model_.make_future_dataframe(periods=horizon_days, freq="D")
            fcst = self.model_.predict(future)
            return fcst[["ds", "yhat", "yhat_lower", "yhat_upper"]]

        last = self.history_["ds"].max()
        future_dates = pd.date_range(start=last + pd.Timedelta(days=1), periods=horizon_days, freq="D")
        all_dates = pd.concat([self.history_["ds"], pd.Series(future_dates)]).reset_index(drop=True)
        x = (all_dates - self.history_["ds"].min()).dt.days.values.reshape(-1, 1)
        yhat = self.model_.predict(x)
        std = float(
            np.std(
                self.history_["y"].values
                - self.model_.predict((self.history_["ds"] - self.history_["ds"].min()).dt.days.values.reshape(-1, 1))
            )
        )
        return pd.DataFrame(
            {
                "ds": all_dates,
                "yhat": yhat,
                "yhat_lower": yhat - 1.96 * std,
                "yhat_upper": yhat + 1.96 * std,
            }
        )

    def save(self, dest_dir: Path) -> Path:
        dest_dir.mkdir(parents=True, exist_ok=True)
        path = dest_dir / "forecast_model.pkl"
        with open(path, "wb") as f:
            pickle.dump(self, f)
        return path

    @classmethod
    def load(cls, path: Path) -> "ForecastModel":
        with open(path, "rb") as f:
            return pickle.load(f)
