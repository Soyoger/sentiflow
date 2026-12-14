# Design

[English](README.md) | [简体中文](../zh/design.md)

This page explains why SentiFlow is designed the way it is. For exact signatures and defaults, use [Reference](reference.md).

## 1. Goals

SentiFlow normalizes streaming LLM tokens into sentence- or block-sized text for UI, TTS, translation, and similar consumers.

1. Separate plain-text and Markdown behavior.
2. Provide synchronous and asynchronous APIs over the same semantics.
3. Make splitting rules data-driven and replaceable.
4. Support Chinese and English by default, including mixed text.
5. Minimize third-party runtime dependencies.
6. Preserve text (unless Markdown stripping is enabled) and never retract emitted output.

## 2. Non-goals

- Semantic or topic-based chunking.
- Tokenization or part-of-speech analysis.
- Framework-specific pipelines in the core package.
- Full CommonMark parsing.
- HTML sanitization or content moderation.
- Automatic language detection in 1.0.

## 3. Architecture

```text
chunk → FormatParser → BoundaryScanner → Strategy → Emitter
```

| Layer | Responsibility |
| --- | --- |
| Stream facade | Input validation (accepts `str` only), scheduling, lifecycle |
| Format parser | Track plain/Markdown state and atomic blocks |
| Boundary scanner | Find candidate boundaries without deciding |
| Strategy | Decide whether to cut, wait, merge, or force a cut |
| Emitter | Conserve text, prevent duplicates, compact buffers |

### Source layout

```text
src/sentiflow/
├── engine/          # Engine protocol and internal models
├── formats/         # Format parsers and registry
├── languages/       # Language profiles and registry
├── strategies/      # Strategy models, presets, validation, resolution
├── streams/         # Sync/async facades and iterator wrappers
├── enums.py
├── errors.py
└── __init__.py      # Stable public API
```

Compatibility modules `lang.py`, `strategy.py`, and `window.py` only re-export public symbols.

### Dependency rules

- `strategies` does not depend on `streams`.
- `formats` does not depend on concrete strategies.
- `languages` provides immutable data and registration only.
- The core package does not depend on LLM frameworks or SDKs.
- `openai` and `python-dotenv` are development-only dependencies used by the live DeepSeek integration examples.

## 4. Core invariants

| Invariant | Meaning |
| --- | --- |
| Text conservation | `"".join(outputs) == "".join(inputs)` when `strip_markdown` is off; stripping intentionally removes Markdown syntax |
| No retraction | Emitted text is never modified or withdrawn |
| Idempotent flush | Repeated `flush()` does not duplicate output |
| Bounded ordinary text | Normal buffering respects configured limits |
| Atomic-block exception | Markdown atomic blocks may temporarily exceed limits |

Chunk-boundary independence is conditional:

| Configuration | Chunk-boundary independent |
| --- | --- |
| Character-based rules | Yes |
| Content-based `token_counter` without time dimensions | Yes |
| Default feed-count token window | No |
| `max_wait` or `timeout` | No |
| Markdown atomic blocks | Subject to block completeness |

## 5. Two-phase splitting

The `first_fast` family optimizes time-to-first-output while keeping later segments semantically whole. `default` and `standard` apply one punctuation set to the entire stream.

- First segment: rich punctuation and optional minimum length.
- Later segments (`first_fast` family only): sentence-final punctuation plus length bounds.
- `flush()` resets the first-segment state for the next round.

This is the main behavioral difference from splitters that apply one rule set to the entire stream.

## 6. Strategy families and built-in presets

### Regular `Strategy`

Use punctuation, `rest_max_length`, and top-level `timeout`. No `window` field is present.

### `WindowStrategy`

Use an explicit `Window` and `window_cut`. No `rest_max_length` or top-level `timeout` is present.

Terminator sets are empty by default, so only thresholds cut. Punctuation is opt-in through `replace()`.

The split avoids an ineffective `window=None` state and keeps regular APIs small.

### The ten built-in presets

`strategies` exposes exactly ten presets: six regular `Strategy` values and four `WindowStrategy` values. Each preset is a frozen instance, so `replace()` derives a variant without mutating the preset. Names resolve through `strategies.get(name)`; an unknown name raises `StrategyNotFoundError`.

| Preset | Family | Cuts on | Bounds |
| --- | --- | --- | --- |
| `default` | Regular | zh+en terminators | `hard_limit` only |
| `standard` | Regular | zh+en terminators plus multilingual marks | `hard_limit` only |
| `standard_markdown` | Regular | Same as `standard` | `hard_limit` only |
| `first_fast` | Regular | Rich first segment, sentence-final later | `hard_limit` only |
| `first_fast_capped` | Regular | Same as `first_fast` | `first_min_length=4`, `rest_max_length=30` |
| `tts` | Regular | Same as `first_fast_capped`, eager | `first_min_length=4`, `rest_max_length=30`, `timeout=0.5` |
| `window_chars` | Window | Thresholds only | `chars=30` |
| `window_tokens` | Window | Thresholds only | `tokens=20` |
| `window_time` | Window | Thresholds only | `max_wait=0.1` |
| `window_hybrid` | Window | Thresholds only | `chars=30`, `tokens=20`, `max_wait=1.0` |

### Shared rule sets

| Name | Characters | Origin |
| --- | --- | --- |
| `DEFAULT_TERMINATORS` | `，。？！：；,.?!:;` | Union of the `zh` and `en` profiles |
| `SENTENCE_FINAL_TERMINATORS` | `。？！.!?` | Sentence-final marks of the same profiles |
| `MULTILINGUAL_TERMINATORS` | `｡؟۔।॥።։។။།` | Sentence-final marks of scripts without a built-in profile |
| `DEFAULT_CLOSERS` | `”’）》」』】` and `"')]}` | Closers of the same profiles |

Boundary rules shared by every preset that configures terminators:

- A boundary absorbs the terminator plus any immediately following terminators and closers.
- A `.` followed by an alphanumeric character is not a boundary, and neither is a `.` inside an abbreviation or a URL.
- With `protect_numbers`, a `,` or `.` between two digits is not a boundary.
- An ordered-list marker (`1.` or `1)`) at line start is not a boundary.
- Under `confirmed` timing, a sentence-final mark at the very end of the buffer is not yet definitive; `eager` emits it immediately.
- `flush()` is the only path that ignores every limit and atomic block, and it resets the first-segment state.

### Defaults shared by all ten presets

| Field | Default | Meaning |
| --- | --- | --- |
| `protect_numbers` | `True` | Digits around `,` or `.` stay in one segment |
| `closers` | `DEFAULT_CLOSERS` | Closing quotes and brackets stay with the segment they close |
| `abbreviations` | `frozenset()` | No abbreviation exemption unless a preset opts in |
| `strip_markdown` | `False` | Markdown syntax is preserved |
| `merge_list_markers` | `False` | List markers may be emitted on their own |
| `preserve_code` | `True` | Fenced and inline code stay atomic |
| `timing` | `Timing.CONFIRMED` | Sentence-final marks wait for trailing context |

`hard_limit` (4096 by default) bounds every preset, including those with no other limit. `strip_markdown`, `merge_list_markers`, and `preserve_code` only take effect on Markdown streams.

### Regular presets

#### `default`

```python
default = Strategy(name="default")
```

- Both phases use `DEFAULT_TERMINATORS`, so the first and later segments follow one rule set.
- No `first_min_length`, `rest_max_length`, or `timeout`: only `hard_limit` can force a cut.
- Segment length is driven entirely by punctuation, so it varies with the input.
- Use it when one uniform punctuation rule is enough.

#### `standard`

```python
standard = Strategy(
    name="standard",
    first_terminators=DEFAULT_TERMINATORS | MULTILINGUAL_TERMINATORS,
    rest_terminators=DEFAULT_TERMINATORS | MULTILINGUAL_TERMINATORS,
)
```

- Adds ten sentence-final marks from scripts without a built-in profile to both phases.
- Without those marks, a sentence in such a script has no candidate boundary and waits for `hard_limit` or `flush()`.
- Otherwise identical to `default`: no length or time bound.
- Use it for multilingual streams that mix zh/en with other scripts.

#### `standard_markdown`

```python
standard_markdown = standard.replace(
    name="standard_markdown",
    abbreviations=EN_PROFILE.abbreviations,
    strip_markdown=True,
    merge_list_markers=True,
)
```

- Same terminators as `standard`, plus the English abbreviation list, so `dr.`, `e.g.`, or `u.s.` does not cut.
- `strip_markdown=True` removes Markdown syntax from emitted text; this is the documented exception to text conservation.
- `merge_list_markers=True` drops the list marker while keeping its indentation, so a marker never becomes its own segment.
- `preserve_code=True` keeps fenced and inline code intact while the surrounding syntax is stripped.
- Use it for Markdown model output that is rendered as plain text.

#### `first_fast`

```python
first_fast = Strategy(name="first_fast", rest_terminators=SENTENCE_FINAL_TERMINATORS)
```

- First segment: `DEFAULT_TERMINATORS`, so the first comma or colon can release the opening text.
- Later segments: only `。？！.!?`, so segments stay semantically whole.
- No length or time bound; `flush()` re-applies the first-segment rules to the next round.
- Use it when time-to-first-output matters more than early granularity.

#### `first_fast_capped`

```python
first_fast_capped = first_fast.replace(
    name="first_fast_capped",
    first_min_length=4,
    rest_max_length=30,
)
```

- `first_min_length=4` requires the first boundary to end at offset 4 or later, so a one- or two-character opening is not emitted alone.
- `rest_max_length=30` forces a cut once a later segment buffers more than 30 characters; the first segment is not affected.
- A forced cut always uses `nearest`: punctuation, then whitespace, then a hard cut. Numbers, version strings, and URLs may push the offset out by at most two relaxations of 25% each.
- Use it for subtitles and speech, where long unpunctuated runs still need a bound.

#### `tts`

```python
tts = first_fast_capped.replace(
    name="tts",
    strip_markdown=True,
    preserve_code=False,
    timeout=0.5,
    timing=Timing.EAGER,
)
```

- Inherits `first_min_length=4`, `rest_max_length=30`, and the two-phase terminators.
- `timing=EAGER` emits as soon as a configured terminator appears, without waiting for trailing context; a closing quote that arrives in the next token lands in the following segment.
- `timeout=0.5` releases pending text after half a second without input, and the release still prefers punctuation through `nearest`.
- `strip_markdown=True` with `preserve_code=False` removes both Markdown syntax and code content, because speech should not read markup or code.
- Use it for real-time speech synthesis.

### Window presets

All four are `WindowStrategy` with `window_cut=WindowCut.DIRECT` and empty terminator sets, and none of them has `rest_max_length` or a top-level `timeout`. Only thresholds cut: a direct cut uses `max(1, limit)` and deliberately bypasses punctuation, whitespace, and atom protection. `flush()` still releases the tail.

#### `window_chars`

```python
window_chars = WindowStrategy(
    name="window_chars",
    window=Window(chars=30),
    window_cut=WindowCut.DIRECT,
)
```

- Emits as soon as the buffer holds 30 characters, at offset 30.
- Chunk-boundary independent: the same text produces the same segments regardless of chunking.
- Can split a word, number, or URL in half.
- Use it when a fixed character budget matters more than word integrity.

#### `window_tokens`

```python
window_tokens = WindowStrategy(
    name="window_tokens",
    window=Window(tokens=20),
    window_cut=WindowCut.DIRECT,
)
```

- Triggers when the token count reaches 20. Without a `token_counter`, the count is the number of non-empty `feed()` calls since the last emission and the offset is the whole buffer, so segment length depends on chunking.
- With an injected `token_counter`, the threshold is mapped back to a character offset through a small lexical partition, which keeps the cut deterministic and chunk-boundary independent.
- Use it when the consumer is paced or billed by token count.

#### `window_time`

```python
window_time = WindowStrategy(
    name="window_time",
    window=Window(max_wait=0.1),
    window_cut=WindowCut.DIRECT,
)
```

- Emits the whole buffer once it has been non-empty for 100 ms.
- `max_wait` measures buffer age, not idle time, so a continuously fed stream still emits roughly every 100 ms.
- Timers are evaluated in `feed()` and `flush_due()`; a producer that stops feeding needs `flush_due()` or `flush()` to release text.
- Use it for latency-critical UI where segment length may vary.

#### `window_hybrid`

```python
window_hybrid = WindowStrategy(
    name="window_hybrid",
    window=Window(chars=30, tokens=20, max_wait=1.0),
    window_cut=WindowCut.DIRECT,
)
```

- `WindowMode.ANY` is the default, so the first satisfied dimension triggers: 30 characters, 20 tokens, or one second, whichever comes first.
- The offset comes from the first triggered dimension in the stable order `chars`, `tokens`, `max_wait`, `timeout`.
- `replace(window=Window(chars=30, tokens=20, max_wait=1.0, mode=WindowMode.ALL))` requires every dimension and uses the last triggered offset.
- Use it as a general-purpose upper bound: short segments under load, a time bound when the stream stalls.

### Deriving variants

```python
from sentiflow import Window, WindowCut, strategies

short = strategies.window_chars.replace(window=Window(chars=20))
marked = strategies.window_chars.replace(
    first_terminators=frozenset("。！？.!?"),
    rest_terminators=frozenset("。！？.!?"),
    window_cut=WindowCut.NEAREST,
)
```

- `replace()` revalidates and returns a new frozen instance; presets are never mutated.
- Restoring terminators on a window strategy re-enables punctuation cuts, and `nearest` then prefers punctuation, then whitespace, then a hard cut.
- The two families cannot be mixed: `Strategy` has no `window`, and `WindowStrategy` has no `rest_max_length` or top-level `timeout`.

## 7. Window dimensions

| Dimension | Measures | Starts |
| --- | --- | --- |
| `chars` | Buffered characters | When text is buffered |
| `tokens` | Feed count or injected token count | When text is buffered |
| `max_wait` | Elapsed time | When the buffer becomes non-empty |
| `timeout` | Idle time | After the last `feed()` |

`WindowMode.ANY` is the default because it preserves a latency bound. `ALL` is for specialized cases where every condition must hold.

## 8. Cut selection

`direct` prioritizes a deterministic offset and low cost. It may split words, numbers, or URLs.

`nearest` prioritizes semantic boundaries:

1. Nearest punctuation and closers.
2. Whitespace or token boundary.
3. Hard cut.

With no terminators configured, `nearest` falls back to whitespace and then a hard cut.

Regular `rest_max_length` always uses `nearest`.

## 9. Markdown compatibility

The parser targets a practical subset:

- ATX headings.
- Fenced code blocks with backticks or tildes.
- Single- and multi-backtick inline code.
- Block-level HTML tags and comments, protected until a blank line.
- Emphasis, lists, quotes, links, images, tables, and thematic breaks.
- Hard line breaks.

In block mode (`MarkdownStream`), emission follows block structure instead of sentence punctuation: complete table rows, whole heading and thematic-break lines, paragraphs delimited by blank lines, and atomic fenced-code or HTML blocks. List markers stay attached to their first sentence.

It does not promise full CommonMark, footnote resolution, entity decoding, math rendering, or nested-block semantic fidelity.

Fallback rules:

- Unclosed fence: emit as one code block at end of input.
- Unclosed inline code: treat the backtick as ordinary text.
- Malformed table: degrade to paragraphs without losing text.
- Unknown Markdown: degrade to plain text.

Priority order:

1. Text conservation.
2. Atomic-block completeness.
3. Window, `rest_max_length`, and `hard_limit`.
4. Sentence punctuation.

Window presets configure no terminators, so step 4 never applies to them.

## 10. Lifecycle and concurrency

```text
EMPTY → BUFFERING → EMPTY
  │          │
  │          └── flush() → EMPTY
  └── close() → CLOSED
```

- Stream instances are not thread-safe.
- Async instances do not accept concurrent `feed()` calls.
- Strategy and window objects are immutable and shareable.
- Cancellation propagates without being swallowed.
- `close()` does not implicitly flush.

## 11. Performance characteristics

The current implementation re-analyses the pending buffer after each `feed()` and compaction. This keeps offsets correct across arbitrary chunk boundaries at the cost of rescanning buffered text.

- Ordinary text is bounded by `hard_limit`, `rest_max_length`, or window dimensions, so the pending buffer — and therefore per-feed work — stays bounded in practice.
- Atomic blocks (open fences, open HTML blocks) are the exception: they buffer until closed or explicitly flushed, and per-feed cost grows with the block.
- Emission compacts the buffer by the consumed offset; candidates are not cached across feeds.
- Incremental scanning is a possible future optimization, not a current guarantee.

Integrators feeding untrusted or very long atomic content should cap input size and use `flush()` as an escape hatch.

## 12. Design patterns

| Pattern | Application |
| --- | --- |
| Strategy | Rules are separated from stream orchestration |
| State | Lifecycle and Markdown parser states |
| Chain of responsibility | Parser → scanner → strategy → emitter |
| Adapter | Four format/sync facades over shared semantics |
| Factory method | Iterator wrappers choose a stream by format |
| Immutable value object | `Window`, `Strategy`, `WindowStrategy`, `LanguageProfile` |
| Template method | Shared sync/async lifecycle hooks |
| Registry | Language and format extension points |

## 13. Decision records

| Decision | Reason |
| --- | --- |
| `sentences()` / `asentences()` names | The output unit is a sentence or block; no `split` aliases |
| Four stream classes | Plain and Markdown state machines differ; sync and async scheduling differ |
| Two strategy families | Regular strategies should not carry an unused `window=None` |
| Ten presets | Six regular behaviors cover common use cases; four windows cover explicit bounds |
| Two-phase splitting in `first_fast` presets | First-sentence latency and later semantic completeness need different rules; other presets keep one rule set |
| `max_wait` and `timeout` separated | Worst wait and idle trailing text are different problems |
| `first_min_length=4` | Avoid very short openings while keeping common starts fast |
| `rest_max_length=30` | Practical bound for speech and subtitle segments |
| `direct` default for windows | Deterministic upper bound and low processing cost |
| Window presets without terminators | A window is a pure upper bound; punctuation would make segment length unpredictable |
| No global mutable strategy registry | Avoid shared state and accidental cross-request changes |

## 14. Testing strategy

| Layer | Coverage |
| --- | --- |
| Package | Version, exports, compatibility imports, `py.typed` |
| Models | Enums, defaults, immutability, validation, presets |
| Languages | Built-in profiles, combination, registration, validation |
| Formats | Plain parser, Markdown contract, registry |
| Streams | Construction, lifecycle, sync/async wrappers, errors |
| Behavior | Table-driven rules, golden cases, chunk-boundary properties |
| Invariants | Conservation, no retraction, idempotent flush, bounded buffers |
| Live LLM integration | Opt-in OpenAI-compatible streaming scripts; require environment credentials and are not part of default CI |

Time-based tests should use an injectable clock instead of real sleeps.

## 15. Open-source and release engineering

Required repository files:

- `LICENSE`
- `README.md` and `README_ZH.md`
- `AGENT.md`
- `CONTRIBUTING.md`
- `CODE_OF_CONDUCT.md`
- `SECURITY.md`
- `CHANGELOG.md`
- `NOTICE.md`
- `CITATION.cff`
- `pyproject.toml`
- CI and publish workflows
- Issue and pull-request templates

Root community documents are English-first. Chinese localizations use the
`_ZH.md` suffix and must link back to the corresponding English document.

Packaging constraints:

- `src/` layout.
- `py.typed` included in the wheel.
- No runtime dependencies in the current release.
- Python 3.10–3.13 CI matrix.
- Hatchling build backend.

Release checklist:

1. Update version metadata, changelog, and documentation.
2. Run tests, Ruff, mypy, build, and `twine check`.
3. Install the wheel in a clean environment.
4. Confirm the target version is not published, then create a Git tag and GitHub Release.
5. Publish through PyPI Trusted Publishing.
6. Verify the published package and documentation links.
