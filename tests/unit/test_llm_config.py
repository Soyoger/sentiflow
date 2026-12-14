"""Tests for the environment-only DeepSeek integration configuration."""

from __future__ import annotations

import pytest

from examples.deepseek._deepseek_chat import ConfigurationError, DeepSeekConfig

ENV_NAMES = (
    "DEEPSEEK_API_KEY",
    "DEEPSEEK_BASE_URL",
    "DEEPSEEK_MODEL",
    "DEEPSEEK_SYSTEM_PROMPT",
    "DEEPSEEK_TEMPERATURE",
    "DEEPSEEK_MAX_TOKENS",
    "DEEPSEEK_STRATEGY",
    "DEEPSEEK_REASONING_EFFORT",
    "DEEPSEEK_THINKING_TYPE",
)


@pytest.fixture(autouse=True)
def clear_deepseek_env(monkeypatch: pytest.MonkeyPatch) -> None:
    for name in ENV_NAMES:
        monkeypatch.delenv(name, raising=False)


def test_config_requires_api_key() -> None:
    with pytest.raises(ConfigurationError, match="DEEPSEEK_API_KEY is required"):
        DeepSeekConfig.from_env(default_system_prompt="helpful")


def test_config_reads_defaults_and_overrides(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    monkeypatch.setenv("DEEPSEEK_BASE_URL", "https://example.test/v1")
    monkeypatch.setenv("DEEPSEEK_MODEL", "test-model")
    monkeypatch.setenv("DEEPSEEK_TEMPERATURE", "0.5")
    monkeypatch.setenv("DEEPSEEK_MAX_TOKENS", "256")
    monkeypatch.setenv("DEEPSEEK_STRATEGY", "first_fast")

    config = DeepSeekConfig.from_env(default_system_prompt="helpful")

    assert config.api_key == "test-key"
    assert config.base_url == "https://example.test/v1"
    assert config.model == "test-model"
    assert config.system_prompt == "helpful"
    assert config.temperature == 0.5
    assert config.max_tokens == 256
    assert config.strategy == "first_fast"
    assert "test-key" not in repr(config)


def test_config_rejects_example_placeholder(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "replace-with-your-deepseek-api-key")

    with pytest.raises(ConfigurationError, match="placeholder"):
        DeepSeekConfig.from_env(default_system_prompt="helpful")


@pytest.mark.parametrize(
    ("name", "value", "message"),
    [
        ("DEEPSEEK_TEMPERATURE", "hot", "must be a number"),
        ("DEEPSEEK_TEMPERATURE", "3", "must be between 0 and 2"),
        ("DEEPSEEK_MAX_TOKENS", "many", "must be an integer"),
        ("DEEPSEEK_MAX_TOKENS", "0", "must be greater than 0"),
    ],
)
def test_config_rejects_invalid_numbers(
    monkeypatch: pytest.MonkeyPatch,
    name: str,
    value: str,
    message: str,
) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    monkeypatch.setenv(name, value)

    with pytest.raises(ConfigurationError, match=message):
        DeepSeekConfig.from_env(default_system_prompt="helpful")


def test_request_options_include_optional_deepseek_extensions(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setenv("DEEPSEEK_API_KEY", "test-key")
    monkeypatch.setenv("DEEPSEEK_REASONING_EFFORT", "high")
    monkeypatch.setenv("DEEPSEEK_THINKING_TYPE", "disabled")

    config = DeepSeekConfig.from_env(default_system_prompt="helpful")
    options = config.request_options()

    assert options["extra_body"] == {
        "reasoning_effort": "high",
        "thinking": {"type": "disabled"},
    }
    assert options["messages"][0] == {"role": "system", "content": "helpful"}
