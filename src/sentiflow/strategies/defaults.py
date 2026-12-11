"""Default rule sets derived from registered language profiles."""

from ..languages import DEFAULT_LANGUAGE_PROFILE

DEFAULT_TERMINATORS = DEFAULT_LANGUAGE_PROFILE.terminators
SENTENCE_FINAL_TERMINATORS = DEFAULT_LANGUAGE_PROFILE.sentence_final
DEFAULT_CLOSERS = DEFAULT_LANGUAGE_PROFILE.closers
# ``standard`` adds sentence-final marks from languages that do not yet have a
# dedicated built-in profile, without changing the default six-mark policy.
MULTILINGUAL_TERMINATORS = frozenset("｡؟۔।॥።։។။།")

__all__ = [
    "DEFAULT_CLOSERS",
    "DEFAULT_TERMINATORS",
    "MULTILINGUAL_TERMINATORS",
    "SENTENCE_FINAL_TERMINATORS",
]
