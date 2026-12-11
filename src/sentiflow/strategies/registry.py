"""Strategy resolution API."""

from ..errors import InvalidStrategyError, StrategyNotFoundError
from .presets import STRATEGY_NAMES, strategies
from .regular import Strategy
from .types import StrategyRef, UnionStrategy
from .window import WindowStrategy


def resolve_strategy(strategy: StrategyRef) -> UnionStrategy:
    """Resolve a preset name or return an existing strategy object."""

    if isinstance(strategy, (Strategy, WindowStrategy)):
        return strategy
    if isinstance(strategy, str):
        if strategy not in STRATEGY_NAMES:
            raise StrategyNotFoundError(f"unknown strategy: {strategy}")
        return strategies.get(strategy)
    raise InvalidStrategyError("strategy must be a name, Strategy, or WindowStrategy")


__all__ = ["STRATEGY_NAMES", "resolve_strategy", "strategies"]
