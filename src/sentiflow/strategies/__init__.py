"""Strategy models, presets, and resolution helpers."""

from .defaults import (
    DEFAULT_CLOSERS,
    DEFAULT_TERMINATORS,
    MULTILINGUAL_TERMINATORS,
    SENTENCE_FINAL_TERMINATORS,
)
from .presets import STRATEGY_NAMES, strategies
from .registry import resolve_strategy
from .regular import Strategy
from .types import StrategyRef, UnionStrategy
from .window import Window, WindowStrategy

__all__ = [
    "DEFAULT_CLOSERS",
    "DEFAULT_TERMINATORS",
    "MULTILINGUAL_TERMINATORS",
    "SENTENCE_FINAL_TERMINATORS",
    "STRATEGY_NAMES",
    "Strategy",
    "StrategyRef",
    "UnionStrategy",
    "Window",
    "WindowStrategy",
    "resolve_strategy",
    "strategies",
]
