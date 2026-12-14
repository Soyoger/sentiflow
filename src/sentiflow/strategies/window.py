"""Window value object and window-based strategy."""

import math
from dataclasses import dataclass, replace
from typing import Any

from ..enums import Timing, WindowCut, WindowMode
from ..errors import InvalidStrategyError, InvalidWindowError
from .defaults import DEFAULT_CLOSERS
from .validation import (
    coerce_char_set,
    coerce_word_set,
    validate_bool,
    validate_name,
    validate_nonnegative_int,
)


@dataclass(frozen=True)
class Window:
    """Immutable combination of character, token, and time thresholds.

    ``max_wait`` measures total buffer age, while ``timeout`` measures time
    since the latest feed. Keeping both dimensions explicit lets callers
    distinguish a slow continuous stream from a stalled producer.
    """

    chars: int | None = None
    tokens: int | None = None
    max_wait: float | None = None
    timeout: float | None = None
    mode: WindowMode = WindowMode.ANY

    def __post_init__(self) -> None:
        # bool is an int subclass, but accepting it here would make window
        # thresholds surprisingly equal to zero or one after coercion.
        for name in ("chars", "tokens"):
            value = getattr(self, name)
            if value is not None:
                if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
                    raise InvalidWindowError(f"{name} must be a positive integer")

        for name in ("max_wait", "timeout"):
            value = getattr(self, name)
            if value is not None:
                if isinstance(value, bool) or not isinstance(value, (int, float)):
                    raise InvalidWindowError(f"{name} must be a positive number")
                numeric = float(value)
                if not math.isfinite(numeric) or numeric <= 0:
                    raise InvalidWindowError(f"{name} must be a finite positive number")
                object.__setattr__(self, name, numeric)

        try:
            mode = WindowMode(self.mode)
        except ValueError as exc:
            raise InvalidWindowError("mode must be 'any' or 'all'") from exc
        object.__setattr__(self, "mode", mode)

        if not self.dimensions:
            raise InvalidWindowError("Window requires at least one dimension")

    @property
    def dimensions(self) -> tuple[str, ...]:
        """Return configured dimension names in stable order."""

        return tuple(
            name
            for name in ("chars", "tokens", "max_wait", "timeout")
            if getattr(self, name) is not None
        )


@dataclass(frozen=True)
class WindowStrategy:
    """Strategy that explicitly owns a :class:`Window` configuration.

    Window strategies intentionally omit ``rest_max_length`` and top-level
    ``timeout``; all triggering dimensions live in ``window`` so the two
    strategy families cannot express ambiguous configurations.

    Terminator sets default to empty: a window strategy cuts on thresholds
    only, never on punctuation. Pass explicit marks through :meth:`replace`
    when punctuation should still be able to cut before a threshold.
    """

    window: Window
    name: str = "custom_window"
    first_terminators: frozenset[str] = frozenset()
    rest_terminators: frozenset[str] = frozenset()
    first_min_length: int = 0
    abbreviations: frozenset[str] = frozenset()
    protect_numbers: bool = True
    closers: frozenset[str] = DEFAULT_CLOSERS
    strip_markdown: bool = False
    merge_list_markers: bool = False
    preserve_code: bool = True
    timing: Timing = Timing.CONFIRMED
    window_cut: WindowCut = WindowCut.DIRECT

    def __post_init__(self) -> None:
        if not isinstance(self.window, Window):
            raise InvalidStrategyError("window must be a Window instance")
        object.__setattr__(self, "name", validate_name(self.name))
        object.__setattr__(
            self,
            "first_terminators",
            coerce_char_set("first_terminators", self.first_terminators, allow_empty=True),
        )
        object.__setattr__(
            self,
            "rest_terminators",
            coerce_char_set("rest_terminators", self.rest_terminators, allow_empty=True),
        )
        object.__setattr__(
            self,
            "first_min_length",
            validate_nonnegative_int("first_min_length", self.first_min_length),
        )
        object.__setattr__(
            self,
            "abbreviations",
            coerce_word_set("abbreviations", self.abbreviations),
        )
        object.__setattr__(
            self,
            "protect_numbers",
            validate_bool("protect_numbers", self.protect_numbers),
        )
        object.__setattr__(self, "closers", coerce_char_set("closers", self.closers))
        object.__setattr__(
            self,
            "strip_markdown",
            validate_bool("strip_markdown", self.strip_markdown),
        )
        object.__setattr__(
            self,
            "merge_list_markers",
            validate_bool("merge_list_markers", self.merge_list_markers),
        )
        object.__setattr__(
            self,
            "preserve_code",
            validate_bool("preserve_code", self.preserve_code),
        )
        try:
            timing = Timing(self.timing)
        except ValueError as exc:
            raise InvalidStrategyError("timing must be 'confirmed' or 'eager'") from exc
        object.__setattr__(self, "timing", timing)
        try:
            window_cut = WindowCut(self.window_cut)
        except ValueError as exc:
            raise InvalidStrategyError("window_cut must be 'direct' or 'nearest'") from exc
        object.__setattr__(self, "window_cut", window_cut)

    def replace(self, **changes: Any) -> "WindowStrategy":
        """Return a validated copy with selected fields replaced."""

        return replace(self, **changes)


__all__ = ["Window", "WindowStrategy"]
