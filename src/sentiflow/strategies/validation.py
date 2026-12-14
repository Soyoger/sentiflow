"""Shared validation helpers for strategy models."""

import math

from ..errors import InvalidStrategyError


def validate_name(name: str) -> str:
    """Validate a human-readable strategy name without changing its spelling."""

    if not isinstance(name, str) or not name.strip():
        raise InvalidStrategyError("name must be a non-empty string")
    return name


def coerce_char_set(
    name: str,
    value: frozenset[str],
    *,
    allow_empty: bool = False,
) -> frozenset[str]:
    """Normalize a terminator or closer set to single-character strings.

    ``allow_empty`` exists for window strategies, which cut on thresholds
    instead of punctuation and therefore need a way to opt out of marks.
    """

    try:
        items = frozenset(value)
    except TypeError as exc:
        raise InvalidStrategyError(f"{name} must be a set of characters") from exc
    if not items and not allow_empty:
        raise InvalidStrategyError(f"{name} cannot be empty")
    if any(not isinstance(item, str) or len(item) != 1 for item in items):
        raise InvalidStrategyError(f"{name} must contain single characters")
    return items


def coerce_word_set(name: str, value: frozenset[str]) -> frozenset[str]:
    """Normalize an abbreviation set and reject empty entries."""

    try:
        items = frozenset(value)
    except TypeError as exc:
        raise InvalidStrategyError(f"{name} must be a set of strings") from exc
    if any(not isinstance(item, str) or not item for item in items):
        raise InvalidStrategyError(f"{name} must contain non-empty strings")
    return items


def validate_nonnegative_int(name: str, value: int) -> int:
    """Validate integer thresholds where zero disables the constraint."""

    if isinstance(value, bool) or not isinstance(value, int) or value < 0:
        raise InvalidStrategyError(f"{name} must be a non-negative integer")
    return value


def validate_positive_int(name: str, value: int | None) -> int | None:
    """Validate optional integer thresholds that must be greater than zero."""

    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, int) or value <= 0:
        raise InvalidStrategyError(f"{name} must be a positive integer")
    return value


def validate_positive_float(name: str, value: float | None) -> float | None:
    """Validate optional finite time thresholds and normalize them to float."""

    if value is None:
        return None
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise InvalidStrategyError(f"{name} must be a positive number")
    numeric = float(value)
    if not math.isfinite(numeric) or numeric <= 0:
        raise InvalidStrategyError(f"{name} must be a finite positive number")
    return numeric


def validate_bool(name: str, value: bool) -> bool:
    """Reject truthy substitutes so configuration errors fail early."""

    if not isinstance(value, bool):
        raise InvalidStrategyError(f"{name} must be bool")
    return value
