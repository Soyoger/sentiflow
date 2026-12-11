"""Fixtures for functional streaming tests."""

import pytest

from tests.engine_probe import engine_available


@pytest.fixture(scope="session", autouse=True)
def require_streaming_engine() -> None:
    """Fail generated functional tests if the streaming engine is unavailable."""

    if not engine_available():
        raise AssertionError("streaming engine did not produce the expected output")
