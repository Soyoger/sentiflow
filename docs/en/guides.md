# Guides

[English](README.md) | [简体中文](../zh/guides.md)

## 1. Streaming models

SentiFlow exposes four stream classes and two iterator wrappers.

| API | Input | Output style |
| --- | --- | --- |
| `SentenceStream` | Synchronous plain-text chunks | Push |
| `AsyncSentenceStream` | Asynchronous plain-text chunks | Push |
| `MarkdownStream` | Synchronous Markdown chunks | Push |
| `AsyncMarkdownStream` | Asynchronous Markdown chunks | Push |
| `sentences()` | Synchronous iterable | Pull |
| `asentences()` | Asynchronous iterable | Pull |

### Push model

Use the push model when your application controls chunk arrival, scheduling, or backpressure.

```python
from sentiflow import SentenceStream

stream = SentenceStream("default")

for chunk in chunks:
    for sentence in stream.feed(chunk):
        handle(sentence)

for sentence in stream.flush():
    handle(sentence)

stream.close()
```

### Pull model

Use the pull model when you already have an iterable or async iterable.

```python
from sentiflow import StreamFormat, sentences

for sentence in sentences(
    chunks,
    format=StreamFormat.PLAIN,
    strategy="standard",
):
    handle(sentence)
```

The wrapper closes its internal stream on completion, exception, or early exit.

### Async push model

```python
from sentiflow import AsyncSentenceStream

stream = AsyncSentenceStream("first_fast")

async for chunk in chunks:
    for sentence in await stream.feed(chunk):
        await handle(sentence)

for sentence in await stream.flush():
    await handle(sentence)

await stream.aclose()
```

## 2. Markdown

`MarkdownStream` and `AsyncMarkdownStream` default to `standard_markdown`.

Markdown parsing protects atomic blocks before sentence strategies run:

| Construct | Intended behavior |
| --- | --- |
| Fenced code block | Emit as one complete block |
| Inline code | Do not split inside backticks |
| Table | Emit complete rows or tables, never half a row |
| Heading or quote | Allow sentence splits within a line and emit at block boundaries |
| List item | Merge the marker with the first sentence |
| HTML block | Preserve as an atomic block until a blank line |
| Unknown Markdown | Fall back to plain text without losing characters |

The parser targets a practical Markdown subset, not full CommonMark. Unclosed fences, malformed tables, and unknown constructs must degrade safely.

### Sentence mode vs block mode

- `StreamMode.SENTENCE` emits sentence-sized pieces while respecting atomic blocks.
- `StreamMode.BLOCK` emits Markdown blocks such as paragraphs, headings, list items, tables, and fences.

```python
from sentiflow import MarkdownStream, StreamMode

stream = MarkdownStream(
    "standard_markdown",
    mode=StreamMode.BLOCK,
)
```

## 3. Timing and windows

Two time concepts are deliberately separate:

| Concept | Starts when | Purpose |
| --- | --- | --- |
| `Window.max_wait` | The buffer becomes non-empty | Bound the worst wait |
| `Window.timeout` | The last `feed()` call | Flush an idle trailing fragment |
| `Strategy.timeout` | The last `feed()` call | Idle timeout for regular strategies |

### Synchronous timing

Synchronous streams do not run a background timer. Call `flush_due()` when elapsed-time conditions should be evaluated.

```python
from sentiflow import SentenceStream

stream = SentenceStream("window_time")

for chunk in chunks:
    for sentence in stream.feed(chunk):
        handle(sentence)
    for sentence in stream.flush_due():
        handle(sentence)

for sentence in stream.flush():
    handle(sentence)
```

### Token windows

Without a custom counter, one `feed()` call counts as one token. This is useful for pacing but depends on chunk boundaries.

Inject a content-based counter when you need model-token semantics or chunk-boundary-independent results.

```python
from sentiflow import SentenceStream


def count_tokens(text: str) -> int:
    return len(text.split())


stream = SentenceStream("window_tokens", token_counter=count_tokens)
```

### Direct vs nearest cuts

- `WindowCut.DIRECT` cuts at the configured offset. It is deterministic and cheap but may split a word, number, or URL.
- `WindowCut.NEAREST` prefers nearby punctuation or whitespace before falling back to a hard cut.

```python
from sentiflow import SentenceStream, WindowCut, strategies

nearest = strategies.window_chars.replace(window_cut=WindowCut.NEAREST)
stream = SentenceStream(nearest)
```

Window strategies carry no terminators, so punctuation never cuts and `NEAREST` falls back to whitespace and then a hard cut. Restore marks when you want semantic boundaries:

```python
marked = strategies.window_chars.replace(
    first_terminators=frozenset("。！？.!?"),
    rest_terminators=frozenset("。！？.!?"),
    window_cut=WindowCut.NEAREST,
)
```

## 4. Lifecycle

| Method | Purpose |
| --- | --- |
| `feed(chunk)` | Append one string and return completed segments |
| `flush()` | Emit the remaining buffer and reset |
| `flush_due()` | Evaluate elapsed-time thresholds without closing |
| `reset()` | Clear an open stream after an error or reuse |
| `close()` / `aclose()` | Close the stream; create a new instance afterwards |

`close()` does not implicitly flush. Call `flush()` first if the remaining text matters.

## 5. Errors and recovery

| Error | Meaning | Recovery |
| --- | --- | --- |
| `StrategyNotFoundError` | Unknown preset name | Use a valid name or pass a strategy object |
| `InvalidStrategyError` | Invalid strategy field | Fix constructor arguments |
| `InvalidWindowError` | Invalid window configuration | Configure at least one valid dimension |
| `StreamClosedError` | Operation after close | Create a new stream |
| `StreamErrorStateError` | Operation from an error state | Call `reset()` or `close()` |
| `EngineNotImplementedError` | An optional operation is unavailable in a custom engine integration | Check the custom engine implementation |
| `TypeError` | `feed()` received a non-string | Pass `str` input |

User-provided components such as `token_counter` should be pure functions. If one raises, treat the stream as poisoned and reset it before reuse.

## 6. Concurrency

- A stream instance is not thread-safe.
- Do not share one instance across concurrent requests.
- Do not call `feed()` concurrently on the same async instance.
- Strategy and window objects are immutable and safe to share.
- Iterators are single-consumer.

## 7. Production checklist

- Call `flush()` on every completion path.
- Call `flush_due()` for synchronous time-based strategies.
- Use a content-based `token_counter` for token windows.
- Keep one stream per request or conversation.
- Set `hard_limit` according to your memory budget.
- Expect Markdown atomic blocks to exceed normal bounds temporarily.
- Handle cancellation without swallowing `CancelledError`.
- Add integration tests with your real chunk source and downstream consumer.

## 8. Performance

The current implementation rescans the pending buffer after each `feed()`:

- Ordinary text stays bounded by `hard_limit`, `rest_max_length`, or window dimensions, so per-feed work stays bounded in practice.
- Open atomic blocks (fences, HTML blocks) buffer until closed or flushed; per-feed cost grows with the block.
- Incremental scanning is a possible future optimization, not a current guarantee.

See [design notes §11](design.md#11-performance-characteristics) for details.
