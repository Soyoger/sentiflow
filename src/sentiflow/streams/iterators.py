"""Pull-mode helpers for synchronous and asynchronous inputs."""

import asyncio
from collections.abc import AsyncIterable, AsyncIterator, Iterable, Iterator
from contextlib import suppress

from ..engine import TokenCounter
from ..enums import StreamFormat, StreamMode
from ..strategies import StrategyRef
from .asynchronous import AsyncMarkdownStream, AsyncSentenceStream
from .sync import MarkdownStream, SentenceStream

SyncStream = SentenceStream | MarkdownStream
AsyncStream = AsyncSentenceStream | AsyncMarkdownStream


def _default_strategy(format_value: StreamFormat) -> str:
    if format_value is StreamFormat.MARKDOWN:
        return "standard_markdown"
    return "default"


def _make_sync_stream(
    format_value: StreamFormat,
    strategy: StrategyRef | None,
    mode: StreamMode,
    hard_limit: int,
    token_counter: TokenCounter | None,
) -> SyncStream:
    format_value = StreamFormat(format_value)
    mode_value = StreamMode(mode)
    strategy_value = strategy if strategy is not None else _default_strategy(format_value)
    if format_value is StreamFormat.MARKDOWN:
        return MarkdownStream(
            strategy_value,
            mode=mode_value,
            hard_limit=hard_limit,
            token_counter=token_counter,
        )
    return SentenceStream(
        strategy_value,
        mode=mode_value,
        hard_limit=hard_limit,
        token_counter=token_counter,
    )


def _make_async_stream(
    format_value: StreamFormat,
    strategy: StrategyRef | None,
    mode: StreamMode,
    hard_limit: int,
    token_counter: TokenCounter | None,
) -> AsyncStream:
    format_value = StreamFormat(format_value)
    mode_value = StreamMode(mode)
    strategy_value = strategy if strategy is not None else _default_strategy(format_value)
    if format_value is StreamFormat.MARKDOWN:
        return AsyncMarkdownStream(
            strategy_value,
            mode=mode_value,
            hard_limit=hard_limit,
            token_counter=token_counter,
        )
    return AsyncSentenceStream(
        strategy_value,
        mode=mode_value,
        hard_limit=hard_limit,
        token_counter=token_counter,
    )


def sentences(
    chunks: Iterable[str],
    *,
    format: StreamFormat = StreamFormat.PLAIN,
    strategy: StrategyRef | None = None,
    mode: StreamMode = StreamMode.SENTENCE,
    hard_limit: int = 4096,
    token_counter: TokenCounter | None = None,
) -> Iterator[str]:
    """Wrap a synchronous token iterator and always close the stream."""

    stream = _make_sync_stream(format, strategy, mode, hard_limit, token_counter)
    try:
        for chunk in chunks:
            for sentence in stream.feed(chunk):
                yield sentence
        for sentence in stream.flush():
            yield sentence
    finally:
        stream.close()


async def asentences(
    chunks: AsyncIterable[str],
    *,
    format: StreamFormat = StreamFormat.PLAIN,
    strategy: StrategyRef | None = None,
    mode: StreamMode = StreamMode.SENTENCE,
    hard_limit: int = 4096,
    token_counter: TokenCounter | None = None,
) -> AsyncIterator[str]:
    """Wrap an async token iterator and always close the stream.

    The next upstream item is kept in a task so timeout-based strategies can
    emit while the producer is idle. Without this scheduling point,
    ``asentences()`` could only evaluate timers after another token arrived.
    """

    stream = _make_async_stream(format, strategy, mode, hard_limit, token_counter)
    iterator = chunks.__aiter__()
    pending: asyncio.Future[str] = asyncio.ensure_future(anext(iterator))
    try:
        while True:
            timeout = stream.next_timeout
            if timeout is None:
                try:
                    chunk = await pending
                except StopAsyncIteration:
                    break
                pending = asyncio.ensure_future(anext(iterator))
            else:
                done, _ = await asyncio.wait({pending}, timeout=timeout)
                if pending not in done:
                    for sentence in await stream.flush_due():
                        yield sentence
                    # Re-arm the timer. While an atomic block suppresses output,
                    # next_timeout reports None, so this cannot spin on zero.
                    continue
                try:
                    chunk = pending.result()
                except StopAsyncIteration:
                    break
                pending = asyncio.ensure_future(anext(iterator))
            for sentence in await stream.feed(chunk):
                yield sentence
        for sentence in await stream.flush():
            yield sentence
    finally:
        if not pending.done():
            # Do not leave an upstream __anext__ task running after the
            # consumer stops iterating or a downstream error occurs.
            pending.cancel()
            with suppress(asyncio.CancelledError):
                await pending
        await stream.aclose()


__all__ = ["asentences", "sentences"]
