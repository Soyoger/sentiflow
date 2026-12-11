"""Compatibility exports for the former ``sentiflow.strategy`` module."""

from .strategies import (
    DEFAULT_CLOSERS,
    DEFAULT_TERMINATORS,
    MULTILINGUAL_TERMINATORS,
    SENTENCE_FINAL_TERMINATORS,
    STRATEGY_NAMES,
    Strategy,
    StrategyRef,
    UnionStrategy,
    WindowStrategy,
    resolve_strategy,
    strategies,
)

__all__ = [
    "DEFAULT_CLOSERS",
    "DEFAULT_TERMINATORS",
    "MULTILINGUAL_TERMINATORS",
    "SENTENCE_FINAL_TERMINATORS",
    "STRATEGY_NAMES",
    "Strategy",
    "StrategyRef",
    "UnionStrategy",
    "WindowStrategy",
    "resolve_strategy",
    "strategies",
]
