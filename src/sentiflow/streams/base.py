"""Shared stream lifecycle and configuration validation."""

from ..engine import StreamingSplitEngine, TokenCounter
from ..enums import StreamFormat, StreamMode, StreamState
from ..errors import StreamClosedError, StreamErrorStateError
from ..formats import formats
from ..strategies import StrategyRef, UnionStrategy, resolve_strategy


def validate_hard_limit(hard_limit: int) -> int:
    if isinstance(hard_limit, bool) or not isinstance(hard_limit, int) or hard_limit <= 0:
        raise ValueError("hard_limit must be a positive integer")
    return hard_limit


def validate_token_counter(token_counter: TokenCounter | None) -> TokenCounter | None:
    if token_counter is not None and not callable(token_counter):
        raise TypeError("token_counter must be callable")
    return token_counter


class BaseStream:
    """Own configuration and lifecycle shared by all stream facades.

    Subclasses only adapt synchronous or asynchronous call syntax. Validation,
    error state, reset semantics, and engine ownership stay here so every
    facade behaves consistently.
    """

    def __init__(
        self,
        strategy: StrategyRef,
        *,
        mode: StreamMode,
        hard_limit: int,
        token_counter: TokenCounter | None,
        format_value: StreamFormat,
    ) -> None:
        self._strategy = resolve_strategy(strategy)
        self._mode = StreamMode(mode)
        self._hard_limit = validate_hard_limit(hard_limit)
        self._token_counter = validate_token_counter(token_counter)
        self._format = StreamFormat(format_value)
        self._state = StreamState.EMPTY
        self._engine = StreamingSplitEngine(
            self._strategy,
            formats.create(self._format),
            mode=self._mode,
            hard_limit=self._hard_limit,
            token_counter=self._token_counter,
            markdown=self._format is StreamFormat.MARKDOWN,
        )

    @property
    def strategy(self) -> UnionStrategy:
        return self._strategy

    @property
    def state(self) -> StreamState:
        return self._state

    @property
    def mode(self) -> StreamMode:
        return self._mode

    @property
    def hard_limit(self) -> int:
        return self._hard_limit

    @property
    def buffered_chars(self) -> int:
        """Return the current number of buffered characters."""

        return self._engine.buffered_chars

    @property
    def next_timeout(self) -> float | None:
        """Return seconds until the next time-driven emission."""

        return self._engine.next_timeout

    def _ensure_usable(self) -> None:
        if self._state is StreamState.CLOSED:
            raise StreamClosedError("stream is closed; create a new instance")
        if self._state is StreamState.ERROR:
            raise StreamErrorStateError("stream is in an error state; call reset() or close()")

    @staticmethod
    def _validate_chunk(chunk: str) -> None:
        if not isinstance(chunk, str):
            raise TypeError("feed() only accepts str")

    def _sync_state(self) -> None:
        self._state = (
            StreamState.BUFFERING if self._engine.buffered_chars else StreamState.EMPTY
        )

    def _mark_error(self) -> None:
        # Once user code raises, buffered text may be partially processed and
        # must not be reused without an explicit reset.
        self._state = StreamState.ERROR

    def reset(self) -> None:
        if self._state is StreamState.CLOSED:
            raise StreamClosedError("a closed stream cannot be reset")
        self._engine.reset()
        self._state = StreamState.EMPTY

    def close(self) -> None:
        # Closing is deliberately not flushing; callers that need trailing text
        # must call flush() while the stream is still usable.
        self._engine.reset()
        self._state = StreamState.CLOSED


__all__ = ["BaseStream"]
