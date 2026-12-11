"""Dependency-free streaming sentence and block splitting engine."""

import re
import unicodedata
from collections.abc import Callable
from time import monotonic

from ..enums import StreamMode, WindowCut, WindowMode
from ..formats import FormatParser
from ..strategies import Strategy, StrategyRef, UnionStrategy, WindowStrategy, resolve_strategy
from .boundaries import (
    Boundary,
    BoundaryScanner,
    atom_spans,
    inside_spans,
    nearest_cut,
)
from .protocol import TokenCounter
from .text import strip_markdown

Clock = Callable[[], float]
_TOKEN_PART = re.compile(r"\s+|\w+|[^\w\s]")
_BLANK_LINE = re.compile(r"\r?\n[ \t]*\r?\n")
_TABLE_ROW = re.compile(r"^\s{0,3}\|")
_HEADING_LINE = re.compile(r"^\s{0,3}#{1,6}(?:\s|$)")
_THEMATIC_BREAK = re.compile(r"^\s{0,3}(?:(?:\*[ \t]*){3,}|(?:-[ \t]*){3,}|(?:_[ \t]*){3,})$")


def _has_content(text: str) -> bool:
    """Return whether text contains more than whitespace and punctuation."""

    return any(
        char.isalnum()
        or (not char.isspace() and not unicodedata.category(char).startswith("P"))
        for char in text
    )


class StreamingSplitEngine:
    """Own the pending buffer and apply strategy rules incrementally.

    The engine is shared by synchronous and asynchronous facades so both APIs
    make identical split decisions. It never rewinds emitted text; ``compact``
    keeps format-parser offsets aligned with the remaining buffer.
    """

    def __init__(
        self,
        strategy: StrategyRef,
        parser: FormatParser,
        *,
        mode: StreamMode = StreamMode.SENTENCE,
        hard_limit: int = 4096,
        token_counter: TokenCounter | None = None,
        markdown: bool = False,
        clock: Clock | None = None,
    ) -> None:
        self._strategy: UnionStrategy = resolve_strategy(strategy)
        self._parser = parser
        self._mode = StreamMode(mode)
        self._hard_limit = hard_limit
        self._token_counter = token_counter
        self._markdown = markdown
        self._clock = clock or monotonic
        self._scanner = BoundaryScanner(self._strategy)
        self._buffer = ""
        self._first = True
        self._buffer_feeds = 0
        self._buffer_started: float | None = None
        self._last_feed = 0.0
        self._relaxations = 0

    @property
    def buffered_chars(self) -> int:
        return len(self._buffer)

    @property
    def next_timeout(self) -> float | None:
        """Return seconds until the next time-driven emission, if predictable."""

        if not self._buffer:
            return None
        if self._parser.atomic:
            # An open atomic block suppresses every time-driven emission, so no
            # timeout can fire. Report None to wait for input instead of letting
            # pull-mode callers spin on a zero timeout.
            return None
        now = self._clock()
        if isinstance(self._strategy, Strategy):
            if self._strategy.timeout is None:
                return None
            return max(0.0, self._strategy.timeout - (now - self._last_feed))

        window = self._strategy.window
        remaining: list[float] = []
        non_time_ready = True
        for dimension in window.dimensions:
            if dimension == "chars":
                non_time_ready &= len(self._buffer) >= int(window.chars or 0)
            elif dimension == "tokens":
                non_time_ready &= self._token_count() >= int(window.tokens or 0)
            elif dimension == "max_wait":
                started = self._buffer_started if self._buffer_started is not None else now
                remaining.append(max(0.0, float(window.max_wait or 0) - (now - started)))
            elif dimension == "timeout":
                remaining.append(max(0.0, float(window.timeout or 0) - (now - self._last_feed)))

        if window.mode is WindowMode.ALL and not non_time_ready:
            # A time dimension cannot unlock an ALL window before every
            # non-time dimension is also satisfied.
            return None
        if not remaining:
            return None
        # ANY fires at the first elapsed timer; ALL fires when the last
        # configured timer elapses.
        return max(remaining) if window.mode is WindowMode.ALL else min(remaining)

    def feed(self, chunk: str) -> list[str]:
        # Evaluate timers before accepting new input so an idle timeout can
        # emit the previous buffer instead of being postponed by fresh tokens.
        outputs = self.flush_due()
        if not chunk:
            return outputs

        self._buffer += chunk
        self._parser.feed(chunk)
        now = self._clock()
        self._last_feed = now
        if self._buffer_started is None:
            self._buffer_started = now
        self._buffer_feeds += 1
        outputs.extend(self._evaluate())
        return outputs

    def flush(self) -> list[str]:
        if not self._buffer:
            self._parser.flush()
            return []
        self._parser.flush()
        outputs = self._evaluate(final=True)
        self.reset()
        return outputs

    def flush_due(self) -> list[str]:
        if not self._buffer or not self._time_due(self._clock()):
            return []
        return self._evaluate(time_due=True)

    def reset(self) -> None:
        self._buffer = ""
        self._parser.reset()
        self._first = True
        self._buffer_feeds = 0
        self._buffer_started = None
        self._last_feed = 0.0
        self._relaxations = 0

    def _evaluate(self, *, final: bool = False, time_due: bool = False) -> list[str]:
        outputs: list[str] = []
        while self._buffer:
            if final:
                # Flush is the only path allowed to ignore strategy limits and
                # atomic Markdown state, guaranteeing no trailing text is lost.
                self._emit(len(self._buffer), outputs)
                break
            if self._parser.atomic:
                # An open fenced block must remain intact even when a window or
                # hard limit would otherwise force a split.
                break
            if self._mode is StreamMode.BLOCK:
                # Block mode emits whole blocks, not sentence fragments, so
                # punctuation boundaries never drive emission here.
                if self._emit_block(outputs, time_due=time_due):
                    continue
                break

            protected = self._parser.protected_spans()
            boundaries = self._scanner.scan(self._buffer, first=self._first, protected=protected)
            forced_limit = self._forced_limit(time_due=time_due)
            cap = (
                min(forced_limit, self._hard_limit)
                if forced_limit is not None
                else self._hard_limit
            )
            min_length = self._strategy.first_min_length if self._first else 0
            boundary = next(
                (
                    item
                    for item in boundaries
                    if item.definitive
                    and min_length <= item.end <= cap
                    # A direct window can leave leading punctuation behind.
                    # Keep it for the next segment instead of emitting an
                    # orphan punctuation-only fragment.
                    and _has_content(self._buffer[: item.end])
                ),
                None,
            )
            if boundary is not None:
                # Confirmed punctuation always wins over length-based cuts.
                self._emit(boundary.end, outputs)
                continue
            if forced_limit is not None:
                protected_end = next(
                    (end for start, end in protected if start < cap < end),
                    None,
                )
                if protected_end is not None:
                    # If a forced offset lands inside inline code, emit the
                    # complete protected span rather than tearing it apart.
                    self._emit(protected_end, outputs)
                    continue
                cut = self._select_cut(cap, boundaries, min_length=min_length)
                self._emit(cut, outputs)
                continue
            break
        return outputs

    def _emit_block(self, outputs: list[str], *, time_due: bool) -> bool:
        block_end = self._block_end()
        if block_end is not None:
            self._emit(block_end, outputs)
            return True
        # No complete block is available yet; only a safety bound may force a
        # cut, and it must not tear an atomic or protected span.
        forced_limit = self._forced_limit(time_due=time_due)
        if forced_limit is not None:
            cut = self._select_cut(forced_limit, [], min_length=0)
            self._emit(cut, outputs)
            return True
        return False

    def _forced_limit(self, *, time_due: bool) -> int | None:
        # hard_limit is the final safety bound; strategy limits may only make
        # the current buffer shorter, never larger.
        limits: list[int] = []
        if len(self._buffer) >= self._hard_limit:
            limits.append(self._hard_limit)
        if isinstance(self._strategy, Strategy):
            maximum = self._strategy.rest_max_length
            if not self._first and maximum is not None and len(self._buffer) > maximum:
                limits.append(min(maximum, self._hard_limit))
        else:
            window_limit = self._window_limit()
            if window_limit is not None:
                limits.append(min(window_limit, self._hard_limit))
        if time_due:
            limits.append(len(self._buffer))
        return min(limits) if limits else None

    def _window_limit(self) -> int | None:
        if not isinstance(self._strategy, WindowStrategy):
            return None
        window = self._strategy.window
        triggered: list[tuple[str, int]] = []
        now = self._clock()
        for dimension in window.dimensions:
            if dimension == "chars" and len(self._buffer) >= int(window.chars or 0):
                triggered.append((dimension, min(int(window.chars or 0), len(self._buffer))))
            elif dimension == "tokens" and self._token_count() >= int(window.tokens or 0):
                triggered.append((dimension, self._token_offset(int(window.tokens or 0))))
            elif dimension == "max_wait":
                started = self._buffer_started if self._buffer_started is not None else now
                if now - started >= float(window.max_wait or 0):
                    triggered.append((dimension, len(self._buffer)))
            elif dimension == "timeout":
                if now - self._last_feed >= float(window.timeout or 0):
                    triggered.append((dimension, len(self._buffer)))

        if not triggered:
            return None
        if window.mode is WindowMode.ALL and len(triggered) != len(window.dimensions):
            return None
        # Dimension order is stable, so ANY and ALL select deterministic
        # offsets even when several thresholds are reached together.
        return triggered[-1][1] if window.mode is WindowMode.ALL else triggered[0][1]

    def _time_due(self, now: float) -> bool:
        if isinstance(self._strategy, Strategy):
            return self._strategy.timeout is not None and now - self._last_feed >= float(
                self._strategy.timeout
            )

        if not isinstance(self._strategy, WindowStrategy):
            return False
        window = self._strategy.window
        time_dimensions = {"max_wait", "timeout"}
        if not time_dimensions.intersection(window.dimensions):
            return False
        states: list[bool] = []
        for dimension in window.dimensions:
            if dimension == "chars":
                states.append(len(self._buffer) >= int(window.chars or 0))
            elif dimension == "tokens":
                states.append(self._token_count() >= int(window.tokens or 0))
            elif dimension == "max_wait":
                started = self._buffer_started if self._buffer_started is not None else now
                states.append(now - started >= float(window.max_wait or 0))
            elif dimension == "timeout":
                states.append(now - self._last_feed >= float(window.timeout or 0))
        return any(states) if window.mode is WindowMode.ANY else all(states)

    def _select_cut(
        self,
        limit: int,
        boundaries: list[Boundary],
        *,
        min_length: int,
    ) -> int:
        if (
            isinstance(self._strategy, WindowStrategy)
            and self._strategy.window_cut is WindowCut.DIRECT
        ):
            # DIRECT is an explicit offset contract and intentionally bypasses
            # punctuation, whitespace, and atom protection.
            return max(1, limit)

        atoms = atom_spans(self._buffer)
        cut = max(1, limit)
        # Nearest cuts may move past an atom by at most two bounded relaxations;
        # this keeps numbers and URLs intact without defeating hard_limit.
        while inside_spans(atoms, cut) and self._relaxations < 2 and cut < self._hard_limit:
            cut = min(self._hard_limit, max(cut + 1, int(cut * 1.25)))
            self._relaxations += 1
        if not inside_spans(atoms, cut):
            return nearest_cut(self._buffer, cut, boundaries, min_length=min_length)
        return cut

    def _emit(self, cut: int, outputs: list[str]) -> None:
        if cut <= 0:
            return
        text = self._buffer[:cut]
        self._buffer = self._buffer[cut:]
        # Parser spans are relative to the pending buffer, so they must be
        # compacted by exactly the same offset after every emission.
        self._parser.compact(cut)
        if self._markdown and self._strategy.strip_markdown:
            text = strip_markdown(
                text,
                preserve_code=self._strategy.preserve_code,
                merge_lists=self._strategy.merge_list_markers,
            )
        if text:
            outputs.append(text)
        self._first = False
        self._buffer_feeds = 0
        self._relaxations = 0
        self._buffer_started = self._clock() if self._buffer else None

    def _token_count(self) -> int:
        if self._token_counter is None:
            return self._buffer_feeds
        return max(0, self._token_counter(self._buffer))

    def _token_offset(self, threshold: int) -> int:
        if self._token_counter is None:
            return len(self._buffer)
        # Custom counters need not be tokenizer-aware, so map their counts back
        # to a deterministic character offset using a small lexical partition.
        count = 0
        offset = 0
        for match in _TOKEN_PART.finditer(self._buffer):
            count += max(0, self._token_counter(match.group()))
            offset = match.end()
            if count >= threshold:
                return offset
        return len(self._buffer)

    def _block_end(self) -> int | None:
        newline = self._buffer.find("\n")
        if newline != -1:
            first_line = self._buffer[:newline].rstrip("\r")
            # Tables emit complete rows only; headings and thematic breaks are
            # standalone blocks. Emitting the whole line avoids half a row.
            if (
                _TABLE_ROW.match(first_line)
                or _HEADING_LINE.match(first_line)
                or _THEMATIC_BREAK.match(first_line)
            ):
                return newline + 1
        match = _BLANK_LINE.search(self._buffer)
        if match is not None:
            return match.end()
        return None


__all__ = ["Clock", "StreamingSplitEngine"]
