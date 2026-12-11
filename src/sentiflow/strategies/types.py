"""Public strategy type aliases."""

from .regular import Strategy
from .window import WindowStrategy

StrategyRef = str | Strategy | WindowStrategy
UnionStrategy = Strategy | WindowStrategy

__all__ = ["StrategyRef", "UnionStrategy"]
