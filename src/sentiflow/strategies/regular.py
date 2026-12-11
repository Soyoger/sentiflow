"""Regular sentence strategy without window configuration."""

from dataclasses import dataclass, replace
from typing import Any

from ..enums import Timing
from ..errors import InvalidStrategyError
from .defaults import DEFAULT_CLOSERS, DEFAULT_TERMINATORS
from .validation import (
    coerce_char_set,
    coerce_word_set,
    validate_bool,
    validate_name,
    validate_nonnegative_int,
    validate_positive_float,
    validate_positive_int,
)


@dataclass(frozen=True)
class Strategy:
    """Immutable rules for punctuation, length, timing, and text cleanup.

    ``first_*`` fields apply only until the first segment is emitted. Later
    segments use ``rest_*`` fields, which enables low-latency openings without
    forcing the rest of the stream to use overly aggressive boundaries.
    """

    name: str = "custom"
    first_terminators: frozenset[str] = DEFAULT_TERMINATORS
    rest_terminators: frozenset[str] = DEFAULT_TERMINATORS
    first_min_length: int = 0
    rest_max_length: int | None = None
    timeout: float | None = None
    abbreviations: frozenset[str] = frozenset()
    protect_numbers: bool = True
    closers: frozenset[str] = DEFAULT_CLOSERS
    strip_markdown: bool = False
    merge_list_markers: bool = False
    preserve_code: bool = True
    timing: Timing = Timing.CONFIRMED

    def __post_init__(self) -> None:
        # Frozen dataclasses still need runtime normalization so equivalent
        # constructor inputs always produce the same validated value object.
        object.__setattr__(self, "name", validate_name(self.name))
        object.__setattr__(
            self,
            "first_terminators",
            coerce_char_set("first_terminators", self.first_terminators),
        )
        object.__setattr__(
            self,
            "rest_terminators",
            coerce_char_set("rest_terminators", self.rest_terminators),
        )
        object.__setattr__(
            self,
            "first_min_length",
            validate_nonnegative_int("first_min_length", self.first_min_length),
        )
        object.__setattr__(
            self,
            "rest_max_length",
            validate_positive_int("rest_max_length", self.rest_max_length),
        )
        object.__setattr__(self, "timeout", validate_positive_float("timeout", self.timeout))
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

    def replace(self, **changes: Any) -> "Strategy":
        """Return a validated copy with selected fields replaced."""

        return replace(self, **changes)


__all__ = ["Strategy"]
