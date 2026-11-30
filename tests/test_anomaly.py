"""Tests for Isolation Forest anomaly detection."""

import pandas as pd
import pytest

from services.anomaly_service import AnomalyDetectionError, detect_anomalies


def test_detects_anomalous_numeric_record() -> None:
    dataframe = pd.DataFrame(
        {
            "x": list(range(20)) + [1000],
            "y": list(range(20)) + [1000],
        }
    )
    result = detect_anomalies(dataframe, ["x", "y"], contamination=0.05)

    assert len(result.scored_data) == 21
    assert len(result.flagged_rows) >= 1
    assert bool(result.scored_data.iloc[-1]["Anomaly"])
    assert result.scored_data.iloc[-1]["Source row"] == 21


def test_missing_features_are_imputed_for_model_only() -> None:
    dataframe = pd.DataFrame({"value": [1.0, None, 3.0, 4.0]})
    result = detect_anomalies(dataframe, ["value"], contamination=0.25)

    assert pd.isna(result.scored_data.loc[1, "value"])
    assert len(result.scored_data) == 4


@pytest.mark.parametrize(
    ("columns", "contamination", "message"),
    [([], 0.05, "at least one"), (["label"], 0.05, "numeric"), (["value"], 0.0, "Contamination")],
)
def test_rejects_invalid_detection_requests(
    columns: list[str], contamination: float, message: str
) -> None:
    dataframe = pd.DataFrame({"value": [1, 2, 3], "label": ["a", "b", "c"]})
    with pytest.raises(AnomalyDetectionError, match=message):
        detect_anomalies(dataframe, columns, contamination)

