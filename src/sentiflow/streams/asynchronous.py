"""Asynchronous stream facades."""

from ..engine import TokenCounter
from ..enums import StreamFormat, StreamMode
from ..strategies import StrategyRef
from .base import BaseStream


class AsyncStreamBase(BaseStream):
    """Shared asynchronous engine hooks."""

    async def feed(self, chunk: str) -> list[str]:
        self._validate_chunk(chunk)
        self._ensure_usable()
        try:
            outputs = self._engine.feed(chunk)
        except Exception:
            self._mark_error()
            raise
        self._sync_state()
        return outputs

    async def flush(self) -> list[str]:
        self._ensure_usable()
        try:
            outputs = self._engine.flush()
        except Exception:
            self._mark_error()
            raise
        self._sync_state()
        return outputs

    async def flush_due(self) -> list[str]:
        self._ensure_usable()
        try:
            outputs = self._engine.flush_due()
        except Exception:
            self._mark_error()
            raise
        self._sync_state()
        return outputs

    async def aclose(self) -> None:
        self.close()


class AsyncSentenceStream(AsyncStreamBase):
    """Asynchronous stream for plain text."""

    def __init__(
        self,
        strategy: StrategyRef = "default",
        *,
        mode: StreamMode = StreamMode.SENTENCE,
        hard_limit: int = 4096,
        token_counter: TokenCounter | None = None,
    ) -> None:
        super().__init__(
            strategy,
            mode=mode,
            hard_limit=hard_limit,
            token_counter=token_counter,
            format_value=StreamFormat.PLAIN,
        )


class AsyncMarkdownStream(AsyncStreamBase):
    """Asynchronous stream for Markdown text."""

    def __init__(
        self,
        strategy: StrategyRef = "standard_markdown",
        *,
        mode: StreamMode = StreamMode.SENTENCE,
        hard_limit: int = 4096,
        token_counter: TokenCounter | None = None,
    ) -> None:
        super().__init__(
            strategy,
            mode=mode,
            hard_limit=hard_limit,
            token_counter=token_counter,
            format_value=StreamFormat.MARKDOWN,
        )


__all__ = ["AsyncMarkdownStream", "AsyncSentenceStream", "AsyncStreamBase"]
