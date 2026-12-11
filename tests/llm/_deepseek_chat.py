"""Shared implementation for the opt-in DeepSeek integration scripts."""

from __future__ import annotations

import os
from collections.abc import Callable
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from openai import OpenAI

from sentiflow import SentenceStream

DEFAULT_BASE_URL = "https://api.deepseek.com"
DEFAULT_MODEL = "deepseek-v4-flash"
DEFAULT_TEMPERATURE = 1.0
DEFAULT_MAX_TOKENS = 1024
DEFAULT_STRATEGY = "default"
EXAMPLE_API_KEY = "replace-with-your-deepseek-api-key"


def load_local_env() -> None:
    """Load the repository-root .env without overriding exported variables."""
    load_dotenv(Path(__file__).resolve().parents[2] / ".env", override=False)


class ConfigurationError(ValueError):
    """Raised when the DeepSeek environment configuration is invalid."""


@dataclass(frozen=True)
class DeepSeekConfig:
    """Validated configuration for an OpenAI-compatible DeepSeek client."""

    api_key: str = field(repr=False)
    base_url: str
    model: str
    system_prompt: str
    temperature: float
    max_tokens: int
    strategy: str
    reasoning_effort: str | None = None
    thinking_type: str | None = None

    @classmethod
    def from_env(cls, *, default_system_prompt: str) -> DeepSeekConfig:
        """Read configuration from the process environment."""
        api_key = _required_env("DEEPSEEK_API_KEY")
        if api_key == EXAMPLE_API_KEY:
            raise ConfigurationError(
                "DEEPSEEK_API_KEY still contains the placeholder from .env.example"
            )

        temperature = _float_env("DEEPSEEK_TEMPERATURE", DEFAULT_TEMPERATURE)
        if not 0.0 <= temperature <= 2.0:
            raise ConfigurationError("DEEPSEEK_TEMPERATURE must be between 0 and 2")

        max_tokens = _int_env("DEEPSEEK_MAX_TOKENS", DEFAULT_MAX_TOKENS)
        if max_tokens <= 0:
            raise ConfigurationError("DEEPSEEK_MAX_TOKENS must be greater than 0")

        return cls(
            api_key=api_key,
            base_url=_optional_env("DEEPSEEK_BASE_URL") or DEFAULT_BASE_URL,
            model=_optional_env("DEEPSEEK_MODEL") or DEFAULT_MODEL,
            system_prompt=_optional_env("DEEPSEEK_SYSTEM_PROMPT") or default_system_prompt,
            temperature=temperature,
            max_tokens=max_tokens,
            strategy=_optional_env("DEEPSEEK_STRATEGY") or DEFAULT_STRATEGY,
            reasoning_effort=_optional_env("DEEPSEEK_REASONING_EFFORT"),
            thinking_type=_optional_env("DEEPSEEK_THINKING_TYPE"),
        )

    def request_options(self) -> dict[str, Any]:
        """Build provider-specific options without assuming one SDK version."""
        extra_body: dict[str, Any] = {}
        if self.reasoning_effort:
            extra_body["reasoning_effort"] = self.reasoning_effort
        if self.thinking_type:
            extra_body["thinking"] = {"type": self.thinking_type}

        options: dict[str, Any] = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": self.system_prompt},
                {"role": "user", "content": ""},
            ],
            "temperature": self.temperature,
            "max_tokens": self.max_tokens,
        }
        if extra_body:
            options["extra_body"] = extra_body
        return options


@dataclass(frozen=True)
class ChatResult:
    """The model reply and the sentences emitted by SentiFlow."""

    reply: str
    delivered: tuple[str, ...]
    request_id: str | None
    usage: str | None = None


def run_chat(
    config: DeepSeekConfig,
    query: str,
    *,
    stream: bool,
    on_sentence: Callable[[str], None],
) -> ChatResult:
    """Run one chat request and emit complete sentences as they become available."""
    if not query.strip():
        raise ConfigurationError("query must not be empty")

    client = OpenAI(api_key=config.api_key, base_url=config.base_url)
    try:
        if stream:
            return _run_stream(client, config, query, on_sentence)
        return _run_non_stream(client, config, query, on_sentence)
    finally:
        client.close()


def _run_non_stream(
    client: OpenAI,
    config: DeepSeekConfig,
    query: str,
    on_sentence: Callable[[str], None],
) -> ChatResult:
    options = config.request_options()
    options["messages"][1]["content"] = query
    options["stream"] = False
    response = client.chat.completions.create(**options)
    if not response.choices:
        raise RuntimeError("DeepSeek returned no choices")

    reply = response.choices[0].message.content or ""
    sentence_stream = SentenceStream(config.strategy)
    delivered: list[str] = []
    try:
        delivered.extend(_dispatch(sentence_stream, reply, on_sentence))
        delivered.extend(_flush(sentence_stream, on_sentence))
    finally:
        sentence_stream.close()

    _assert_conserved(reply, delivered)
    usage = str(response.usage) if response.usage is not None else None
    return ChatResult(reply, tuple(delivered), response.id, usage)


def _run_stream(
    client: OpenAI,
    config: DeepSeekConfig,
    query: str,
    on_sentence: Callable[[str], None],
) -> ChatResult:
    options = config.request_options()
    options["messages"][1]["content"] = query
    options["stream"] = True

    sentence_stream = SentenceStream(config.strategy)
    request_id: str | None = None
    parts: list[str] = []
    delivered: list[str] = []
    try:
        with client.chat.completions.create(**options) as response:
            for chunk in response:
                if request_id is None and chunk.id:
                    request_id = chunk.id
                if not chunk.choices:
                    continue
                delta = chunk.choices[0].delta
                if delta is None or not delta.content:
                    continue
                parts.append(delta.content)
                delivered.extend(_dispatch(sentence_stream, delta.content, on_sentence))
        delivered.extend(_flush(sentence_stream, on_sentence))
    finally:
        sentence_stream.close()

    reply = "".join(parts)
    _assert_conserved(reply, delivered)
    return ChatResult(reply, tuple(delivered), request_id)


def _dispatch(
    stream: SentenceStream,
    text: str,
    on_sentence: Callable[[str], None],
) -> list[str]:
    if not text:
        return []
    delivered: list[str] = []
    for sentence in stream.feed(text):
        delivered.append(sentence)
        on_sentence(sentence)
    return delivered


def _flush(stream: SentenceStream, on_sentence: Callable[[str], None]) -> list[str]:
    delivered: list[str] = []
    for sentence in stream.flush():
        delivered.append(sentence)
        on_sentence(sentence)
    return delivered


def _assert_conserved(reply: str, delivered: list[str]) -> None:
    if "".join(delivered) != reply:
        raise RuntimeError("SentiFlow output did not conserve the DeepSeek response")


def _required_env(name: str) -> str:
    value = os.getenv(name, "").strip()
    if not value:
        raise ConfigurationError(f"{name} is required")
    return value


def _optional_env(name: str) -> str | None:
    value = os.getenv(name, "").strip()
    return value or None


def _float_env(name: str, default: float) -> float:
    raw = _optional_env(name)
    if raw is None:
        return default
    try:
        return float(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be a number") from exc


def _int_env(name: str, default: int) -> int:
    raw = _optional_env(name)
    if raw is None:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigurationError(f"{name} must be an integer") from exc
