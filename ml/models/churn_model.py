"""XGBoost churn model wrapper."""

from __future__ import annotations

import json
import pickle
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


@dataclass
class ChurnModel:
    feature_cols: list[str]
    params: dict[str, Any]
    booster: Any | None = None

    def fit(self, X: pd.DataFrame, y: pd.Series) -> "ChurnModel":
        from xgboost import XGBClassifier

        self.booster = XGBClassifier(
            n_estimators=int(self.params.get("n_estimators", 300)),
            max_depth=int(self.params.get("max_depth", 5)),
            learning_rate=float(self.params.get("learning_rate", 0.08)),
            subsample=float(self.params.get("subsample", 0.9)),
            colsample_bytree=float(self.params.get("colsample_bytree", 0.9)),
            eval_metric=self.params.get("eval_metric", "auc"),
            random_state=42,
            n_jobs=-1,
            tree_method="hist",
        )
        self.booster.fit(X[self.feature_cols], y)
        return self

    def predict_proba(self, X: pd.DataFrame) -> np.ndarray:
        if self.booster is None:
            raise RuntimeError("Model not fitted")
        return self.booster.predict_proba(X[self.feature_cols])[:, 1]

    def feature_importance(self) -> pd.DataFrame:
        if self.booster is None:
            raise RuntimeError("Model not fitted")
        return pd.DataFrame(
            {"feature": self.feature_cols, "importance": self.booster.feature_importances_}
        ).sort_values("importance", ascending=False)

    def save(self, dest_dir: Path) -> Path:
        dest_dir.mkdir(parents=True, exist_ok=True)
        path = dest_dir / "churn_model.pkl"
        with open(path, "wb") as f:
            pickle.dump(self, f)
        with open(dest_dir / "churn_model.meta.json", "w", encoding="utf-8") as f:
            json.dump({"feature_cols": self.feature_cols, "params": self.params}, f, indent=2)
        return path

    @classmethod
    def load(cls, path: Path) -> "ChurnModel":
        with open(path, "rb") as f:
            return pickle.load(f)
