"""Unit tests for server configuration."""

import pytest

from server.config import Settings


def test_defaults() -> None:
    """Settings should have correct default values."""
    s = Settings()
    assert s.host == "0.0.0.0"
    assert s.port == 8000
    assert s.log_level == "info"
    assert s.max_file_size_mb == 50


def test_env_override(monkeypatch: pytest.MonkeyPatch) -> None:
    """Environment variables should override defaults."""
    monkeypatch.setenv("SERVER_PORT", "9000")
    monkeypatch.setenv("SERVER_LOG_LEVEL", "debug")
    monkeypatch.setenv("SERVER_MAX_FILE_SIZE_MB", "10")

    s = Settings()
    assert s.port == 9000
    assert s.log_level == "debug"
    assert s.max_file_size_mb == 10


def test_host_override(monkeypatch: pytest.MonkeyPatch) -> None:
    """SERVER_HOST env var should override host."""
    monkeypatch.setenv("SERVER_HOST", "127.0.0.1")
    s = Settings()
    assert s.host == "127.0.0.1"
