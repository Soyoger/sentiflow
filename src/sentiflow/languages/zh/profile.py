"""Chinese language profile."""

from ..base import LanguageProfile

ZH_PROFILE = LanguageProfile(
    code="zh",
    terminators=frozenset("，。？！：；"),
    sentence_final=frozenset("。？！"),
    closers=frozenset("”’）》」』】"),
)

__all__ = ["ZH_PROFILE"]
