"""Tests for stream facades and lifecycle behavior."""

import asyncio
from collections.abc import AsyncIterator

import pytest

from sentiflow import (
    AsyncMarkdownStream,
    AsyncSentenceStream,
    MarkdownStream,
    SentenceStream,
    Strategy,
    StreamClosedError,
    StreamFormat,
    StreamState,
    asentences,
    sentences,
    strategies,
)


def test_sync_stream_defaults_and_close() -> None:
    stream = SentenceStream()
    assert stream.strategy is strategies.default
    assert stream.state is StreamState.EMPTY
    assert stream.hard_limit == 4096
    stream.close()
    stream.close()
    assert stream.state is StreamState.CLOSED
    with pytest.raises(StreamClosedError):
        stream.feed("x")


def test_sync_stream_reset() -> None:
    stream = SentenceStream()
    stream.reset()
    assert stream.state is StreamState.EMPTY
    stream.close()
    with pytest.raises(StreamClosedError):
        stream.reset()


def test_feed_validates_type_before_engine() -> None:
    stream = SentenceStream()
    with pytest.raises(TypeError):
        stream.feed(b"bytes")  # type: ignore[arg-type]
    assert stream.state is StreamState.EMPTY


def test_sync_engine_emits_and_flushes() -> None:
    stream = SentenceStream()
    assert stream.feed("Hello") == []
    assert stream.state is StreamState.BUFFERING
    assert stream.buffered_chars == 5
    assert stream.feed(".") == []
    assert stream.flush() == ["Hello."]
    assert stream.state is StreamState.EMPTY
    assert stream.flush() == []


def test_markdown_default_strategy() -> None:
    stream = MarkdownStream()
    assert stream.strategy is strategies.standard_markdown


def test_stream_constructor_validation() -> None:
    with pytest.raises(ValueError):
        SentenceStream(hard_limit=0)
    with pytest.raises(TypeError):
        SentenceStream(token_counter=42)  # type: ignore[arg-type]
    with pytest.raises(ValueError):
        SentenceStream(mode="bad")  # type: ignore[arg-type]


def test_markdown_engine_emits_and_flushes() -> None:
    stream = MarkdownStream()
    assert stream.feed("Hello") == []
    assert stream.flush() == ["Hello"]
    assert stream.flush() == []


def test_sentences_wrapper_uses_engine() -> None:
    assert list(sentences(["Hello", "."])) == ["Hello."]
    assert list(sentences(["Hello", "."], format=StreamFormat.MARKDOWN)) == ["Hello."]


def test_async_stream_lifecycle() -> None:
    async def run() -> None:
        stream = AsyncSentenceStream()
        assert stream.state is StreamState.EMPTY
        assert await stream.feed("Hello") == []
        assert await stream.flush() == ["Hello"]
        assert await stream.flush() == []
        await stream.aclose()
        await stream.aclose()
        assert stream.state is StreamState.CLOSED
        with pytest.raises(StreamClosedError):
            await stream.flush()

    asyncio.run(run())


def test_async_markdown_engine_emits_and_flushes() -> None:
    async def run() -> None:
        stream = AsyncMarkdownStream()
        assert await stream.feed("Hello") == []
        assert await stream.flush() == ["Hello"]
        assert await stream.flush_due() == []
        await stream.aclose()

    asyncio.run(run())


def test_asentences_wrapper_uses_engine() -> None:
    async def chunks() -> AsyncIterator[str]:
        yield "Hello"
        yield "."

    async def run() -> None:
        assert [item async for item in asentences(chunks())] == ["Hello."]
        assert [item async for item in asentences(chunks(), format=StreamFormat.MARKDOWN)] == [
            "Hello."
        ]

    asyncio.run(run())


def test_asentences_emits_timeout_while_upstream_is_idle() -> None:
    async def run() -> None:
        finished = False
        outputs: list[str] = []

        async def chunks() -> AsyncIterator[str]:
            nonlocal finished
            yield "Hello"
            await asyncio.sleep(0.05)
            finished = True
            yield "!"

        async for item in asentences(chunks(), strategy=Strategy(timeout=0.01)):
            outputs.append(item)
            if len(outputs) == 1:
                assert finished is False

        assert outputs == ["Hello", "!"]

    asyncio.run(run())


def test_async_markdown_default_strategy() -> None:
    stream = AsyncMarkdownStream()
    assert stream.strategy is strategies.standard_markdown
