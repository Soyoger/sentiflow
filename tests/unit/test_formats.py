"""Tests for format parsers and their registry."""

import pytest

from sentiflow import FormatNotFoundError, FormatRegistry, StreamFormat
from sentiflow.formats import MarkdownFormatParser, PlainFormatParser, formats


def test_plain_format_parser_is_stateless() -> None:
    parser = PlainFormatParser()
    assert parser.atomic is False
    parser.feed("text")
    parser.flush()
    parser.reset()
    assert parser.atomic is False


def test_markdown_format_parser_tracks_atomic_fences() -> None:
    parser = MarkdownFormatParser()
    parser.feed("```py\nprint('.')\n")
    assert parser.atomic is True
    assert parser.protected_spans() == ((0, len("```py\nprint('.')\n")),)
    parser.feed("```\n")
    assert parser.atomic is False
    parser.flush()
    parser.reset()
    assert parser.atomic is False
    assert parser.protected_spans() == ()


def test_markdown_format_parser_leaves_unclosed_inline_code_unprotected() -> None:
    parser = MarkdownFormatParser()
    parser.feed("`unclosed")
    assert parser.atomic is False
    assert parser.protected_spans() == ()


def test_builtin_format_registry_creates_fresh_parsers() -> None:
    plain = formats.create(StreamFormat.PLAIN)
    markdown = formats.create("markdown")

    assert isinstance(plain, PlainFormatParser)
    assert isinstance(markdown, MarkdownFormatParser)
    assert formats.create("plain") is not plain


def test_format_registry_extension_and_duplicate_guard() -> None:
    registry = FormatRegistry()
    registry.register("plain", PlainFormatParser)

    assert isinstance(registry.create("plain"), PlainFormatParser)
    with pytest.raises(ValueError):
        registry.register("plain", PlainFormatParser)
    with pytest.raises(FormatNotFoundError):
        registry.create("markdown")


def test_format_registry_accepts_custom_format_names() -> None:
    registry = FormatRegistry()
    registry.register("table", PlainFormatParser)
    registry.register(StreamFormat.PLAIN, PlainFormatParser)

    assert isinstance(registry.create("table"), PlainFormatParser)
    assert isinstance(registry.create("plain"), PlainFormatParser)
