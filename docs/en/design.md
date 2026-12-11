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

## 6. Strategy families

### Regular `Strategy`

Use punctuation, `rest_max_length`, and top-level `timeout`. No `window` field is present.

### `WindowStrategy`

Use an explicit `Window` and `window_cut`. No `rest_max_length` or top-level `timeout` is present.

The split avoids an ineffective `window=None` state and keeps regular APIs small.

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
