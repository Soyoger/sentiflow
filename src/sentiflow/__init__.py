"""Stable public API for SentiFlow."""

from .engine import TokenCounter
from .enums import StreamFormat, StreamMode, StreamState, Timing, WindowCut, WindowMode
from .errors import (
    EngineNotImplementedError,
    FormatNotFoundError,
    InvalidLanguageError,
    InvalidStrategyError,
    InvalidWindowError,
    LanguageNotFoundError,
    SentiFlowError,
    StrategyNotFoundError,
    StreamClosedError,
    StreamErrorStateError,
)
from .formats import FormatParser, FormatRegistry, formats
from .languages import LanguageProfile, LanguageRegistry, languages
from .strategies import Strategy, StrategyRef, Window, WindowStrategy, resolve_strategy, strategies
from .streams import (
    AsyncMarkdownStream,
    AsyncSentenceStream,
    MarkdownStream,
    SentenceStream,
    asentences,
    sentences,
)

__version__ = "1.0.0b0"

__all__ = [
    "AsyncMarkdownStream",
    "AsyncSentenceStream",
    "EngineNotImplementedError",
    "FormatNotFoundError",
    "FormatParser",
    "FormatRegistry",
    "InvalidLanguageError",
    "InvalidStrategyError",
    "InvalidWindowError",
    "LanguageNotFoundError",
    "LanguageProfile",
    "LanguageRegistry",
    "MarkdownStream",
    "SentiFlowError",
    "SentenceStream",
    "Strategy",
    "StrategyNotFoundError",
    "StrategyRef",
    "StreamClosedError",
    "StreamErrorStateError",
    "StreamFormat",
    "StreamMode",
    "StreamState",
    "Timing",
    "TokenCounter",
    "Window",
    "WindowCut",
    "WindowMode",
    "WindowStrategy",
    "__version__",
    "asentences",
    "formats",
    "languages",
    "resolve_strategy",
    "sentences",
    "strategies",
]
