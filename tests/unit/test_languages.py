"""Tests for language profiles and registry extension points."""

from dataclasses import FrozenInstanceError

import pytest

from sentiflow import (
    InvalidLanguageError,
    LanguageNotFoundError,
    LanguageProfile,
    LanguageRegistry,
    languages,
)
from sentiflow.languages import DEFAULT_LANGUAGE_PROFILE, EN_PROFILE, ZH_PROFILE


def test_builtin_language_profiles_are_registered() -> None:
    assert languages.get("en") is EN_PROFILE
    assert languages.get("zh") is ZH_PROFILE
    assert languages.codes == ("en", "zh")


def test_default_profile_combines_chinese_and_english() -> None:
    assert DEFAULT_LANGUAGE_PROFILE.code == "zh+en"
    assert "。" in DEFAULT_LANGUAGE_PROFILE.terminators
    assert "." in DEFAULT_LANGUAGE_PROFILE.terminators
    assert DEFAULT_LANGUAGE_PROFILE.sentence_final == frozenset("。？！.!?")
    assert "dr" in DEFAULT_LANGUAGE_PROFILE.abbreviations


def test_language_registry_supports_custom_profiles() -> None:
    registry = LanguageRegistry()
    registry.register(EN_PROFILE)
    custom = LanguageProfile(
        code="xx",
        terminators=frozenset(".!?"),
        sentence_final=frozenset(".!?"),
        closers=frozenset(")"),
    )
    registry.register(custom)

    combined = registry.combine("en", "xx")

    assert registry.get("xx") is custom
    assert combined.code == "en+xx"
    assert combined.terminators == frozenset(",.?!:;")
    assert combined.closers == frozenset("\"')]}")


def test_language_registry_rejects_duplicate_and_unknown_codes() -> None:
    registry = LanguageRegistry()
    registry.register(EN_PROFILE)

    with pytest.raises(InvalidLanguageError):
        registry.register(EN_PROFILE)
    with pytest.raises(LanguageNotFoundError):
        registry.get("missing")
    with pytest.raises(InvalidLanguageError):
        registry.combine()


def test_language_profile_is_immutable_and_validated() -> None:
    profile = LanguageProfile(
        code="xx",
        terminators=frozenset("."),
        sentence_final=frozenset("."),
        closers=frozenset(),
    )
    with pytest.raises(FrozenInstanceError):
        profile.code = "yy"  # type: ignore[misc]
    with pytest.raises(InvalidLanguageError):
        LanguageProfile(
            code="",
            terminators=frozenset("."),
            sentence_final=frozenset("."),
            closers=frozenset(),
        )
    with pytest.raises(InvalidLanguageError):
        LanguageProfile(
            code="xx",
            terminators=frozenset("."),
            sentence_final=frozenset("!"),
            closers=frozenset(),
        )
