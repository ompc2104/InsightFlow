"""Tests for safe environment-backed settings."""

from config.settings import _read_positive_int


def test_invalid_positive_integer_setting_uses_default(monkeypatch) -> None:
    monkeypatch.setenv("INSIGHTFLOW_MAX_ROWS", "not-a-number")
    assert _read_positive_int("INSIGHTFLOW_MAX_ROWS", 1_000_000) == 1_000_000


def test_non_positive_integer_setting_uses_default(monkeypatch) -> None:
    monkeypatch.setenv("INSIGHTFLOW_MAX_UPLOAD_SIZE_MB", "0")
    assert _read_positive_int("INSIGHTFLOW_MAX_UPLOAD_SIZE_MB", 100) == 100
