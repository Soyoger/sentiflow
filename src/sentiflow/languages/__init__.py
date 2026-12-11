"""Built-in language profiles and the extension registry."""

from .base import LanguageProfile
from .en import EN_PROFILE
from .registry import LanguageRegistry
from .zh import ZH_PROFILE

languages = LanguageRegistry()
languages.register(EN_PROFILE)
languages.register(ZH_PROFILE)

# Combine both built-in profiles so mixed Chinese and English streams need no
# language detection; set union keeps the result independent of code order.
DEFAULT_LANGUAGE_PROFILE = languages.combine("zh", "en")

__all__ = [
    "DEFAULT_LANGUAGE_PROFILE",
    "EN_PROFILE",
    "LanguageProfile",
    "LanguageRegistry",
    "ZH_PROFILE",
    "languages",
]
