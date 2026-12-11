"""English language profile."""

from ..base import LanguageProfile

EN_PROFILE = LanguageProfile(
    code="en",
    terminators=frozenset(",.?!:;"),
    sentence_final=frozenset(".!?"),
    closers=frozenset("\"')]}"),
    abbreviations=frozenset(
        {
            "a.m",
            "approx",
            "corp",
            "dr",
            "e.g",
            "etc",
            "mr",
            "mrs",
            "ms",
            "no",
            "p.m",
            "prof",
            "sr",
            "st",
            "u.s",
            "vs",
        }
    ),
)

__all__ = ["EN_PROFILE"]
