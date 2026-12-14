"""Tests for strategy, window, and enum models."""

from dataclasses import FrozenInstanceError, fields

import pytest

from sentiflow import (
    InvalidStrategyError,
    InvalidWindowError,
    Strategy,
    StrategyNotFoundError,
    Timing,
    Window,
    WindowCut,
    WindowMode,
    WindowStrategy,
    resolve_strategy,
    strategies,
)
from sentiflow.strategy import STRATEGY_NAMES


def test_enum_values() -> None:
    assert Timing.CONFIRMED.value == "confirmed"
    assert Timing.EAGER.value == "eager"
    assert WindowCut.DIRECT.value == "direct"
    assert WindowCut.NEAREST.value == "nearest"
    assert WindowMode.ANY.value == "any"
    assert WindowMode.ALL.value == "all"


def test_window_defaults_and_coercion() -> None:
    window = Window(chars=30, mode="any")
    assert window.chars == 30
    assert window.tokens is None
    assert window.mode is WindowMode.ANY
    assert window.dimensions == ("chars",)


@pytest.mark.parametrize(
    "kwargs",
    [
        {},
        {"chars": 0},
        {"chars": -1},
        {"chars": True},
        {"tokens": 0},
        {"max_wait": 0},
        {"timeout": float("inf")},
        {"chars": 30, "mode": "bad"},
    ],
)
def test_window_rejects_invalid_values(kwargs: dict[str, object]) -> None:
    with pytest.raises(InvalidWindowError):
        Window(**kwargs)


def test_window_is_immutable() -> None:
    window = Window(chars=30)
    with pytest.raises(FrozenInstanceError):
        window.chars = 40  # type: ignore[misc]


def test_strategy_defaults() -> None:
    strategy = Strategy()
    assert strategy.name == "custom"
    assert strategy.first_min_length == 0
    assert strategy.rest_max_length is None
    assert strategy.timeout is None
    assert strategy.protect_numbers is True
    assert strategy.timing is Timing.CONFIRMED
    assert "window" not in {field.name for field in fields(Strategy)}


def test_strategy_replace_returns_new_object() -> None:
    base = strategies.first_fast_capped
    changed = base.replace(rest_max_length=20)
    assert changed is not base
    assert base.rest_max_length == 30
    assert changed.rest_max_length == 20


@pytest.mark.parametrize(
    "kwargs",
    [
        {"name": ""},
        {"first_terminators": frozenset()},
        {"first_terminators": frozenset({"ab"})},
        {"first_terminators": 42},
        {"first_min_length": -1},
        {"rest_max_length": 0},
        {"timeout": -0.5},
        {"timeout": True},
        {"abbreviations": frozenset({""})},
        {"abbreviations": 42},
        {"protect_numbers": 1},
        {"timing": "bad"},
    ],
)
def test_strategy_rejects_invalid_values(kwargs: dict[str, object]) -> None:
    with pytest.raises(InvalidStrategyError):
        Strategy(**kwargs)


def test_window_strategy_shape() -> None:
    strategy = WindowStrategy(window=Window(tokens=20))
    names = {field.name for field in fields(WindowStrategy)}
    assert "window" in names
    assert "window_cut" in names
    assert "rest_max_length" not in names
    assert "timeout" not in names
    assert strategy.window_cut is WindowCut.DIRECT
    assert strategy.first_terminators == frozenset()
    assert strategy.rest_terminators == frozenset()
    changed = strategy.replace(window_cut=WindowCut.NEAREST)
    assert changed is not strategy
    assert changed.window_cut is WindowCut.NEAREST


def test_window_strategy_accepts_empty_terminators() -> None:
    strategy = WindowStrategy(
        window=Window(chars=10),
        first_terminators=frozenset(),
        rest_terminators=frozenset(),
    )
    assert strategy.first_terminators == frozenset()
    assert strategy.rest_terminators == frozenset()


@pytest.mark.parametrize(
    "kwargs",
    [
        {"window": object()},
        {"window": Window(chars=1), "timing": "bad"},
        {"window": Window(chars=1), "window_cut": "bad"},
    ],
)
def test_window_strategy_rejects_invalid_values(kwargs: dict[str, object]) -> None:
    with pytest.raises(InvalidStrategyError):
        WindowStrategy(**kwargs)


def test_builtin_strategy_catalog() -> None:
    assert len(STRATEGY_NAMES) == 10
    assert set(STRATEGY_NAMES) == {
        "default",
        "standard",
        "standard_markdown",
        "first_fast",
        "first_fast_capped",
        "tts",
        "window_chars",
        "window_tokens",
        "window_time",
        "window_hybrid",
    }
    assert isinstance(strategies.default, Strategy)
    assert isinstance(strategies.window_chars, WindowStrategy)
    assert strategies.first_fast_capped.first_min_length == 4
    assert strategies.first_fast_capped.rest_max_length == 30
    assert strategies.tts.timeout == 0.5
    assert strategies.tts.timing is Timing.EAGER
    assert strategies.window_chars.window.chars == 30
    assert strategies.window_tokens.window.tokens == 20
    assert strategies.window_time.window.max_wait == 0.1
    assert strategies.window_hybrid.window.dimensions == ("chars", "tokens", "max_wait")
    for name in ("window_chars", "window_tokens", "window_time", "window_hybrid"):
        preset = strategies.get(name)
        assert isinstance(preset, WindowStrategy)
        assert preset.first_terminators == frozenset()
        assert preset.rest_terminators == frozenset()


def test_resolve_strategy() -> None:
    assert resolve_strategy("default") is strategies.default
    assert strategies.get("default") is strategies.default
    custom = Strategy(name="mine")
    assert resolve_strategy(custom) is custom
    assert resolve_strategy(strategies.window_chars) is strategies.window_chars
    with pytest.raises(StrategyNotFoundError):
        resolve_strategy("missing")
    with pytest.raises(StrategyNotFoundError):
        strategies.get("get")
    with pytest.raises(InvalidStrategyError):
        resolve_strategy(42)  # type: ignore[arg-type]
