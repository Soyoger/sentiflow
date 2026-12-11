"""Registry for language profiles."""

from ..errors import InvalidLanguageError, LanguageNotFoundError
from .base import LanguageProfile


class LanguageRegistry:
    """Store language profiles and combine their rule sets."""

    def __init__(self) -> None:
        self._profiles: dict[str, LanguageProfile] = {}

    def register(self, profile: LanguageProfile) -> None:
        """Register a profile without silently replacing existing rules."""

        if not isinstance(profile, LanguageProfile):
            raise InvalidLanguageError("profile must be a LanguageProfile")
        if profile.code in self._profiles:
            raise InvalidLanguageError(f"language already registered: {profile.code}")
        self._profiles[profile.code] = profile

    def get(self, code: str) -> LanguageProfile:
        """Return the profile registered under a language code."""

        try:
            return self._profiles[code]
        except KeyError as exc:
            raise LanguageNotFoundError(f"unknown language: {code}") from exc

    def combine(self, *codes: str) -> LanguageProfile:
        """Merge profiles while preserving deterministic registration order."""

        if not codes:
            raise InvalidLanguageError("at least one language code is required")
        profiles = [self.get(code) for code in codes]
        if len(profiles) == 1:
            return profiles[0]
        return LanguageProfile(
            code="+".join(codes),
            terminators=frozenset().union(*(profile.terminators for profile in profiles)),
            sentence_final=frozenset().union(*(profile.sentence_final for profile in profiles)),
            closers=frozenset().union(*(profile.closers for profile in profiles)),
            abbreviations=frozenset().union(*(profile.abbreviations for profile in profiles)),
        )

    @property
    def codes(self) -> tuple[str, ...]:
        """Return registered language codes in registration order."""

        return tuple(self._profiles)


__all__ = ["LanguageRegistry"]
