"""Unit tests for settings loaded from environment variables."""

from __future__ import annotations

import pytest

from nyc_taxi.config import Settings


def test_settings_defaults(monkeypatch: pytest.MonkeyPatch) -> None:
    """With no env vars set, defaults from config.py are used."""
    monkeypatch.delenv("NYC_MAX_DISTANCE", raising=False)

    assert Settings.from_env().max_distance == 100.0


def test_settings_read_environment_variables(monkeypatch: pytest.MonkeyPatch) -> None:
    """Env vars override the defaults and are converted to the right types."""
    monkeypatch.setenv("NYC_MAX_DISTANCE", "50")
    monkeypatch.setenv("NYC_ROW_LIMIT_PER_FILE", "1000")

    settings = Settings.from_env()

    assert settings.max_distance == 50.0
    assert settings.row_limit_per_file == 1000
