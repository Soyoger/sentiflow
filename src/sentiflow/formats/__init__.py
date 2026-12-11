"""Built-in format parsers and the extension registry."""

from .base import FormatParser
from .markdown import MarkdownFormatParser
from .plain import PlainFormatParser
from .registry import FormatRegistry

formats = FormatRegistry()
formats.register("plain", PlainFormatParser)
formats.register("markdown", MarkdownFormatParser)

__all__ = [
    "FormatParser",
    "FormatRegistry",
    "MarkdownFormatParser",
    "PlainFormatParser",
    "formats",
]
