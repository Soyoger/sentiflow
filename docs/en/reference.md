# Reference

[English](README.md) | [简体中文](../zh/reference.md)

This page documents the public API contract. For installation and a minimal runnable example, see [Quickstart](quickstart.md).

## 1. Public API

### Stream classes

```python
class SentenceStream:
    def __init__(
        self,
        strategy: StrategyRef = "default",
        *,
        mode: StreamMode = StreamMode.SENTENCE,
        hard_limit: int = 4096,
        token_counter: TokenCounter | None = None,
    ) -> None: ...

    @property
    def strategy(self) -> Strategy | WindowStrategy: ...

    @property
    def state(self) -> StreamState: ...

    @property
    def mode(self) -> StreamMode: ...

    @property
    def hard_limit(self) -> int: ...

    @property
    def buffered_chars(self) -> int: ...

    def feed(self, chunk: str) -> list[str]: ...
    def flush(self) -> list[str]: ...
    def flush_due(self) -> list[str]: ...
    def reset(self) -> None: ...
    def close(self) -> None: ...
```

`MarkdownStream` has the same signature and defaults to `strategy="standard_markdown"`.

```python
class AsyncSentenceStream:
    def __init__(
        self,
        strategy: StrategyRef = "default",
        *,
        mode: StreamMode = StreamMode.SENTENCE,
        hard_limit: int = 4096,
        token_counter: TokenCounter | None = None,
    ) -> None: ...

    async def feed(self, chunk: str) -> list[str]: ...
    async def flush(self) -> list[str]: ...
    async def flush_due(self) -> list[str]: ...
    async def aclose(self) -> None: ...
    def reset(self) -> None: ...
    def close(self) -> None: ...
```

`AsyncMarkdownStream` has the same signature and defaults to `strategy="standard_markdown"`.

### Iterator wrappers

```python
def sentences(
    chunks: Iterable[str],
    *,
    format: StreamFormat = StreamFormat.PLAIN,
    strategy: StrategyRef | None = None,
    mode: StreamMode = StreamMode.SENTENCE,
    hard_limit: int = 4096,
    token_counter: TokenCounter | None = None,
) -> Iterator[str]: ...


async def asentences(
    chunks: AsyncIterable[str],
    *,
    format: StreamFormat = StreamFormat.PLAIN,
    strategy: StrategyRef | None = None,
    mode: StreamMode = StreamMode.SENTENCE,
    hard_limit: int = 4096,
    token_counter: TokenCounter | None = None,
) -> AsyncIterator[str]: ...
```

Default strategy selection:

| Format | Default strategy |
| --- | --- |
| `StreamFormat.PLAIN` | `default` |
| `StreamFormat.MARKDOWN` | `standard_markdown` |

### Strategy resolution

```python
StrategyRef = str | Strategy | WindowStrategy

def resolve_strategy(strategy: StrategyRef) -> Strategy | WindowStrategy: ...
```

- Strings resolve to one of the ten built-in presets.
- Strategy objects are returned unchanged.
- Unknown names raise `StrategyNotFoundError`.
- `strategies.get(name)` provides preset lookup.

## 2. Strategy models

### `Window`

```python
@dataclass(frozen=True)
class Window:
    chars: int | None = None
    tokens: int | None = None
    max_wait: float | None = None
    timeout: float | None = None
    mode: WindowMode = WindowMode.ANY
```

| Field | Type | Default | Constraint |
| --- | --- | --- | --- |
| `chars` | `int \| None` | `None` | Positive integer when set |
| `tokens` | `int \| None` | `None` | Positive integer when set |
| `max_wait` | `float \| None` | `None` | Finite positive number when set |
| `timeout` | `float \| None` | `None` | Finite positive number when set |
| `mode` | `WindowMode` | `WindowMode.ANY` | `any` or `all` |

At least one dimension is required. `Window.dimensions` returns configured names in stable order: `chars`, `tokens`, `max_wait`, `timeout`.

### `Strategy`

```python
@dataclass(frozen=True)
class Strategy:
    name: str = "custom"
    first_terminators: frozenset[str] = DEFAULT_TERMINATORS
    rest_terminators: frozenset[str] = DEFAULT_TERMINATORS
    first_min_length: int = 0
    rest_max_length: int | None = None
    timeout: float | None = None
    abbreviations: frozenset[str] = frozenset()
    protect_numbers: bool = True
    closers: frozenset[str] = DEFAULT_CLOSERS
    strip_markdown: bool = False
    merge_list_markers: bool = False
    preserve_code: bool = True
    timing: Timing = Timing.CONFIRMED
```

`Strategy` does not contain `window` or `window_cut`.

### `WindowStrategy`

```python
@dataclass(frozen=True)
class WindowStrategy:
    window: Window
    name: str = "custom_window"
    first_terminators: frozenset[str] = frozenset()
    rest_terminators: frozenset[str] = frozenset()
    first_min_length: int = 0
    abbreviations: frozenset[str] = frozenset()
    protect_numbers: bool = True
    closers: frozenset[str] = DEFAULT_CLOSERS
    strip_markdown: bool = False
    merge_list_markers: bool = False
    preserve_code: bool = True
    timing: Timing = Timing.CONFIRMED
    window_cut: WindowCut = WindowCut.DIRECT
```

`WindowStrategy` does not contain `rest_max_length` or a top-level `timeout`. Use `Window(timeout=...)` for idle time.

Terminator sets default to empty, so a window strategy cuts on thresholds only and never on punctuation. Pass marks through `replace()` when punctuation should still be able to cut earlier.

### Text-handling flags

`strip_markdown`, `merge_list_markers`, and `preserve_code` only take effect on Markdown streams (`MarkdownStream` / `AsyncMarkdownStream`) with `strip_markdown=True`. Plain streams ignore all three. `merge_list_markers` and `preserve_code` are sub-options of stripping: they control how list markers and code blocks are handled while Markdown syntax is removed. Because stripping removes syntax characters, text conservation does not hold when it is enabled.

### Immutable replacement

Both strategy classes provide:

```python
def replace(self, **changes: object) -> Strategy: ...
def replace(self, **changes: object) -> WindowStrategy: ...
```

`replace()` validates the new value and returns a new object.

## 3. Built-in strategies

### Regular strategies

| Name | First terminators | Rest terminators | `first_min_length` | `rest_max_length` | `timeout` | `timing` | Text handling |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `default` | Six Chinese/English marks | Six Chinese/English marks | 0 | `None` | `None` | `confirmed` | None |
| `standard` | Six marks + multilingual finals | Six marks + multilingual finals | 0 | `None` | `None` | `confirmed` | None |
| `standard_markdown` | Same as `standard` | Same as `standard` | 0 | `None` | `None` | `confirmed` | Strip emphasis, merge list markers, abbreviations |
| `first_fast` | Six marks | `。？！.!?` | 0 | `None` | `None` | `confirmed` | None |
| `first_fast_capped` | Six marks | `。？！.!?` | 4 | 30 | `None` | `confirmed` | None |
| `tts` | Six marks | `。？！.!?` | 4 | 30 | 0.5 | `eager` | Strip emphasis, do not preserve code blocks |

The six default marks are `，` `。` `？` `！` `：` `；` and `,` `.` `?` `!` `:` `;`.

### Window strategies

| Name | Window | `window_cut` | `timing` |
| --- | --- | --- | --- |
| `window_chars` | `Window(chars=30)` | `direct` | `confirmed` |
| `window_tokens` | `Window(tokens=20)` | `direct` | `confirmed` |
| `window_time` | `Window(max_wait=0.1)` | `direct` | `confirmed` |
| `window_hybrid` | `Window(chars=30, tokens=20, max_wait=1.0, mode="any")` | `direct` | `confirmed` |

Window strategies carry no terminators, so only thresholds cut. A window forces a cut when its condition is reached; add marks with `replace()` to let punctuation cut earlier.

## 4. Cut selection

### `direct`

Outputs `buffer[:limit]` directly. It does not search for punctuation, whitespace, or protected atoms.

Use `direct` when a deterministic upper bound and low processing cost matter more than semantic completeness.

### `nearest`

Within `buffer[:limit]`, selects a cut in this order:

1. Nearest punctuation, including trailing closers.
2. Whitespace or token boundary when the limit falls inside a word or number.
3. Hard cut at the limit.

For numbers, URLs, and version strings, `nearest` may relax the threshold by 25% up to twice per buffer, never beyond `hard_limit`.

Without terminators, `nearest` falls back to whitespace and then a hard cut.

Regular `Strategy.rest_max_length` always uses `nearest` semantics.

## 5. Enums

### `Timing`

| Value | Meaning |
| --- | --- |
| `confirmed` | Confirm a boundary using following context when needed |
| `eager` | Attempt to emit as soon as terminal punctuation appears |

### `WindowCut`

| Value | Meaning |
| --- | --- |
| `direct` | Cut at the computed offset |
| `nearest` | Prefer a nearby semantic boundary |

### `WindowMode`

| Value | Meaning |
| --- | --- |
| `any` | Trigger when any configured dimension is satisfied |
| `all` | Trigger only when all configured dimensions are satisfied |

### `StreamFormat`

| Value | Meaning |
| --- | --- |
| `plain` | Plain text |
| `markdown` | Markdown |

### `StreamMode`

| Value | Meaning |
| --- | --- |
| `sentence` | Emit sentence-sized segments |
| `block` | Emit block-sized segments |

### `StreamState`

| Value | Meaning |
| --- | --- |
| `empty` | No buffered text |
| `buffering` | Text is buffered |
| `closed` | Permanently closed |
| `error` | Recovery requires `reset()` or `close()` |

## 6. Errors

```text
SentiFlowError
├── StrategyNotFoundError (ValueError)
├── InvalidStrategyError (ValueError)
├── InvalidWindowError (ValueError)
├── LanguageNotFoundError (ValueError)
├── InvalidLanguageError (ValueError)
├── FormatNotFoundError (ValueError)
├── StreamClosedError (RuntimeError)
├── StreamErrorStateError (RuntimeError)
└── EngineNotImplementedError (NotImplementedError)
```

| Error | Trigger |
| --- | --- |
| `StrategyNotFoundError` | Unknown built-in strategy name |
| `InvalidStrategyError` | Invalid strategy fields |
| `InvalidWindowError` | Invalid window fields |
| `LanguageNotFoundError` | Unknown language code |
| `InvalidLanguageError` | Invalid or duplicate language profile |
| `FormatNotFoundError` | No parser factory for a format |
| `StreamClosedError` | Operation after close |
| `StreamErrorStateError` | Operation from an error state |
| `EngineNotImplementedError` | An optional operation is unavailable in a custom engine integration; built-in engines implement all public operations |
| `TypeError` | Non-string `feed()` input or invalid callback |

## 7. Extension APIs

```python
class LanguageProfile:
    code: str
    terminators: frozenset[str]
    sentence_final: frozenset[str]
    closers: frozenset[str]
    abbreviations: frozenset[str] = frozenset()


class LanguageRegistry:
    def register(self, profile: LanguageProfile) -> None: ...
    def get(self, code: str) -> LanguageProfile: ...
    def combine(self, *codes: str) -> LanguageProfile: ...


class FormatRegistry:
    def register(self, format_value: StreamFormat | str, factory: FormatParserFactory) -> None: ...
    def create(self, format_value: StreamFormat | str) -> FormatParser: ...
```

See [Extending](extending.md) for examples and extension boundaries.
