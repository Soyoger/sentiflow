"""Language profile value object."""

from dataclasses import dataclass

from ..errors import InvalidLanguageError


def _coerce_char_set(name: str, value: frozenset[str]) -> frozenset[str]:
    """Normalize a punctuation set and reject multi-character entries."""

    try:
        items = frozenset(value)
    except TypeError as exc:
        raise InvalidLanguageError(f"{name} must be a set of characters") from exc
    if any(not isinstance(item, str) or len(item) != 1 for item in items):
        raise InvalidLanguageError(f"{name} must contain single characters")
    return items


def _coerce_word_set(name: str, value: frozenset[str]) -> frozenset[str]:
    """Normalize an abbreviation set and reject empty entries."""

    try:
        items = frozenset(value)
    except TypeError as exc:
        raise InvalidLanguageError(f"{name} must be a set of strings") from exc
    if any(not isinstance(item, str) or not item for item in items):
        raise InvalidLanguageError(f"{name} must contain non-empty strings")
    return items


@dataclass(frozen=True)
class LanguageProfile:
    """Immutable punctuation and abbreviation rules for one language."""

    code: str
    terminators: frozenset[str]
    sentence_final: frozenset[str]
    closers: frozenset[str]
    abbreviations: frozenset[str] = frozenset()

    def __post_init__(self) -> None:
        # Normalize in place through object.__setattr__ so the frozen value
        # object is safe to share across streams and registries.
        code = self.code.strip() if isinstance(self.code, str) else ""
        if not code:
            raise InvalidLanguageError("code must be a non-empty string")
        object.__setattr__(self, "code", code)
        object.__setattr__(self, "terminators", _coerce_char_set("terminators", self.terminators))
        object.__setattr__(
            self,
            "sentence_final",
            _coerce_char_set("sentence_final", self.sentence_final),
        )
        object.__setattr__(self, "closers", _coerce_char_set("closers", self.closers))
        object.__setattr__(
            self,
            "abbreviations",
            _coerce_word_set("abbreviations", self.abbreviations),
        )
        if not self.sentence_final <= self.terminators:
            # The scanner only visits configured terminators, so a final mark
            # outside that set could never participate in confirmed timing.
            raise InvalidLanguageError("sentence_final must be a subset of terminators")


__all__ = ["LanguageProfile"]
