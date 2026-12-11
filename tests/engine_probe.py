"""Shared runtime capability checks for generated test suites."""

from collections.abc import Iterator

from sentiflow import sentences


def engine_available() -> bool:
    """Return whether the current build executes the splitting engine correctly."""

    return tuple(sentences(["Engine probe."])) == ("Engine probe.",)


def iter_chunks(text: str, size: int) -> Iterator[str]:
    """Yield fixed-size character chunks without dropping the tail."""

    if size <= 0:
        raise ValueError("chunk size must be positive")
    for start in range(0, len(text), size):
        yield text[start : start + size]
