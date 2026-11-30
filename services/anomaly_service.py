"""Optional statistical anomaly detection using Isolation Forest."""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import IsolationForest


class AnomalyDetectionError(ValueError):
    """Raised when an anomaly detection request is invalid."""


@dataclass(frozen=True)
class AnomalyResult:
    """Model output and metadata for one anomaly detection run."""

    selected_columns: list[str]
    contamination: float
    scored_data: pd.DataFrame

    @property
    def flagged_rows(self) -> pd.DataFrame:
        """Return only rows flagged as potential anomalies."""
        return self.scored_data[self.scored_data["Anomaly"]].copy()


def detect_anomalies(
    dataframe: pd.DataFrame,
    columns: list[str],
    contamination: float = 0.05,
    random_state: int = 42,
) -> AnomalyResult:
    """Flag unusual numeric records without modifying the source dataframe.

    Missing feature values are filled with the feature median for this model
    run. The original values remain unchanged in ``scored_data``.
    """
    if not columns:
        raise AnomalyDetectionError("Select at least one numeric column.")
    if not 0 < contamination <= 0.5:
        raise AnomalyDetectionError("Contamination must be greater than 0 and at most 0.5.")
    missing_columns = [column for column in columns if column not in dataframe.columns]
    if missing_columns:
        raise AnomalyDetectionError(f"Columns do not exist: {missing_columns}.")
    non_numeric = [column for column in columns if not pd.api.types.is_numeric_dtype(dataframe[column])]
    if non_numeric:
        raise AnomalyDetectionError(f"Columns must be numeric: {non_numeric}.")
    if len(dataframe) < 2:
        raise AnomalyDetectionError("At least two records are required for anomaly detection.")

    features = dataframe[columns].copy(deep=True)
    for column in columns:
        if features[column].notna().sum() == 0:
            raise AnomalyDetectionError(f"Column '{column}' has no usable numeric values.")
        features[column] = features[column].fillna(features[column].median())

    model = IsolationForest(
        contamination=contamination,
        n_estimators=200,
        random_state=random_state,
    )
    predictions = model.fit_predict(features)
    scores = model.decision_function(features)
    scored_data = dataframe.copy(deep=True)
    scored_data.insert(0, "Source row", np.arange(1, len(dataframe) + 1))
    scored_data["Anomaly"] = predictions == -1
    scored_data["Anomaly score"] = scores.round(6)
    return AnomalyResult(
        selected_columns=list(columns),
        contamination=contamination,
        scored_data=scored_data,
    )

