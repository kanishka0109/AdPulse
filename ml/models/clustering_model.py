"""K-Means clustering wrapper with optional elbow heuristic."""

from __future__ import annotations

import pickle
from dataclasses import dataclass
from pathlib import Path

import pandas as pd
from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler


@dataclass
class ClusteringModel:
    feature_cols: list[str]
    n_clusters: int = 4
    scale: bool = True
    scaler_: StandardScaler | None = None
    kmeans_: KMeans | None = None

    def fit(self, X: pd.DataFrame) -> "ClusteringModel":
        Xv = X[self.feature_cols].values
        if self.scale:
            self.scaler_ = StandardScaler().fit(Xv)
            Xv = self.scaler_.transform(Xv)
        self.kmeans_ = KMeans(n_clusters=self.n_clusters, n_init=10, random_state=42).fit(Xv)
        return self

    def predict(self, X: pd.DataFrame) -> pd.Series:
        if self.kmeans_ is None:
            raise RuntimeError("Model not fitted")
        Xv = X[self.feature_cols].values
        if self.scaler_ is not None:
            Xv = self.scaler_.transform(Xv)
        return pd.Series(self.kmeans_.predict(Xv), index=X.index, name="cluster")

    def label_clusters(self, X: pd.DataFrame, clusters: pd.Series) -> pd.Series:
        """Map raw integer cluster labels to business-meaningful names by spend rank."""
        if "monetary" not in X.columns:
            return clusters.astype(str)
        df = X.assign(cluster=clusters)
        order = df.groupby("cluster")["monetary"].mean().sort_values(ascending=False).index.tolist()
        names = ["High value", "Mid value", "Low value", "Dormant", "Cluster 4", "Cluster 5"]
        mapping = {c: names[i] if i < len(names) else f"Cluster {i}" for i, c in enumerate(order)}
        return clusters.map(mapping)

    def save(self, dest_dir: Path) -> Path:
        dest_dir.mkdir(parents=True, exist_ok=True)
        path = dest_dir / "clustering_model.pkl"
        with open(path, "wb") as f:
            pickle.dump(self, f)
        return path

    @classmethod
    def load(cls, path: Path) -> "ClusteringModel":
        with open(path, "rb") as f:
            return pickle.load(f)
