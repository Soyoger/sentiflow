"""Built-in strategy presets."""

from typing import cast

from ..enums import Timing, WindowCut
from ..errors import StrategyNotFoundError
from ..languages import EN_PROFILE
from .defaults import (
    DEFAULT_TERMINATORS,
    MULTILINGUAL_TERMINATORS,
    SENTENCE_FINAL_TERMINATORS,
)
from .regular import Strategy
from .types import UnionStrategy
from .window import Window, WindowStrategy


class _BuiltinStrategies:
    """Read-only access to the ten built-in strategy presets."""

    __slots__ = ()

    # General-purpose presets progress from basic punctuation to confirmed,
    # abbreviation-aware Markdown output.
    default = Strategy(name="default")
    standard = Strategy(
        name="standard",
        first_terminators=DEFAULT_TERMINATORS | MULTILINGUAL_TERMINATORS,
        rest_terminators=DEFAULT_TERMINATORS | MULTILINGUAL_TERMINATORS,
    )
    standard_markdown = standard.replace(
        name="standard_markdown",
        abbreviations=EN_PROFILE.abbreviations,
        strip_markdown=True,
        merge_list_markers=True,
    )
    # First-sentence presets trade later boundary richness for lower latency.
    first_fast = Strategy(
        name="first_fast",
        rest_terminators=SENTENCE_FINAL_TERMINATORS,
    )
    first_fast_capped = first_fast.replace(
        name="first_fast_capped",
        first_min_length=4,
        rest_max_length=30,
    )
    tts = first_fast_capped.replace(
        name="tts",
        strip_markdown=True,
        preserve_code=False,
        timeout=0.5,
        timing=Timing.EAGER,
    )
    # Window presets carry no terminators, so only thresholds cut. Callers opt
    # into NEAREST with replace(window_cut=WindowCut.NEAREST), or restore
    # punctuation with replace(rest_terminators=...), when boundaries matter.
    window_chars = WindowStrategy(
        name="window_chars",
        window=Window(chars=30),
        window_cut=WindowCut.DIRECT,
    )
    window_tokens = WindowStrategy(
        name="window_tokens",
        window=Window(tokens=20),
        window_cut=WindowCut.DIRECT,
    )
    window_time = WindowStrategy(
        name="window_time",
        window=Window(max_wait=0.1),
        window_cut=WindowCut.DIRECT,
    )
    window_hybrid = WindowStrategy(
        name="window_hybrid",
        window=Window(chars=30, tokens=20, max_wait=1.0),
        window_cut=WindowCut.DIRECT,
    )

    def get(self, name: str) -> UnionStrategy:
        """Resolve a built-in name without exposing arbitrary attributes."""

        if name not in STRATEGY_NAMES:
            raise StrategyNotFoundError(f"unknown strategy: {name}")
        return cast(UnionStrategy, getattr(self, name))


strategies = _BuiltinStrategies()
STRATEGY_NAMES: tuple[str, ...] = (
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
)

__all__ = ["STRATEGY_NAMES", "strategies"]
