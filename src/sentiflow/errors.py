"""Public exception hierarchy for SentiFlow."""


class SentiFlowError(Exception):
    """Base class for all SentiFlow exceptions."""


class LanguageNotFoundError(SentiFlowError, ValueError):
    """Raised when a language code is not registered."""


class InvalidLanguageError(SentiFlowError, ValueError):
    """Raised when a language profile is invalid."""


class FormatNotFoundError(SentiFlowError, ValueError):
    """Raised when a stream format has no registered parser factory."""


class StrategyNotFoundError(SentiFlowError, ValueError):
    """Raised when a strategy name is not registered."""


class InvalidStrategyError(SentiFlowError, ValueError):
    """Raised when a strategy configuration is invalid."""


class InvalidWindowError(SentiFlowError, ValueError):
    """Raised when a window configuration is invalid."""


class StreamClosedError(SentiFlowError, RuntimeError):
    """Raised when input is sent to a closed stream."""


class StreamErrorStateError(SentiFlowError, RuntimeError):
    """Raised when a stream must be reset or closed after an error."""


class EngineNotImplementedError(SentiFlowError, NotImplementedError):
    """Raised when an optional operation is unavailable in a custom engine.

    The built-in engine implements every public operation; this exception is
    retained for compatibility with earlier integrations and custom backends.
    """


__all__ = [
    "EngineNotImplementedError",
    "FormatNotFoundError",
    "InvalidLanguageError",
    "InvalidStrategyError",
    "InvalidWindowError",
    "LanguageNotFoundError",
    "SentiFlowError",
    "StreamClosedError",
    "StreamErrorStateError",
    "StrategyNotFoundError",
]
