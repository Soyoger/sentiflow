"""Compatibility exports for the former ``sentiflow.lang`` module."""

from .languages import EN_PROFILE, ZH_PROFILE

EN_TERMINATORS = EN_PROFILE.terminators
EN_SENTENCE_FINAL = EN_PROFILE.sentence_final
EN_CLOSERS = EN_PROFILE.closers
EN_ABBREVIATIONS = EN_PROFILE.abbreviations

ZH_TERMINATORS = ZH_PROFILE.terminators
ZH_SENTENCE_FINAL = ZH_PROFILE.sentence_final
ZH_CLOSERS = ZH_PROFILE.closers

__all__ = [
    "EN_ABBREVIATIONS",
    "EN_CLOSERS",
    "EN_SENTENCE_FINAL",
    "EN_TERMINATORS",
    "ZH_CLOSERS",
    "ZH_SENTENCE_FINAL",
    "ZH_TERMINATORS",
]
