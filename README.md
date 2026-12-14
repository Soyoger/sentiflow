# SentiFlow

[![CI](https://github.com/Soyoger/sentiflow/actions/workflows/ci.yml/badge.svg?style=flat-square)](https://github.com/Soyoger/sentiflow/actions/workflows/ci.yml)
[![Python versions](https://img.shields.io/pypi/pyversions/sentiflow?style=flat-square)](https://pypi.org/project/sentiflow/)
[![PyPI version](https://img.shields.io/pypi/v/sentiflow?style=flat-square)](https://pypi.org/project/sentiflow/)
[![Java port](https://img.shields.io/badge/Java-sentiflow4j%201.0.0-007396?style=flat-square)](https://github.com/Soyoger/sentiflow4j)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](./LICENSE)

**[Documentation](https://soyoger.github.io/sentiflow/)** · [Install](#installation) · [Quick start](#quick-start) · [Splitting rules](#splitting-rules) · [Java port](https://github.com/Soyoger/sentiflow4j) · [简体中文](./README_ZH.md)

> A Python SDK that normalizes streaming token output into natural-language sentences.

LLM streaming responses arrive as tokenizer fragments, not sentences:

```
"Today" " the" " weather" " is" " great" "."
```

Piping those fragments straight into a UI, a TTS engine, or a translation service produces half-sentences, punctuation split across chunks, and Markdown that gets torn apart mid-render. SentiFlow inserts a buffering layer and only emits at **semantically complete sentence boundaries**, so downstream consumers receive text they can read, speak, or translate directly.

![Token-by-token delivery versus sentence-by-sentence delivery](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/token-vs-sentence.png)

## Features

- **Sentence-level segmentation**: buffers tokens and emits at punctuation according to a strategy; `default` accepts six marks throughout, the `first_fast` variants keep rich punctuation for the first sentence and switch to sentence-final marks afterwards
- **Chinese + English**: handles CJK and Latin punctuation in the same stream; punctuation scanning protects numbers and version strings (`3.14`, `v1.2.0`), and `nearest` cuts prefer their boundaries; `direct` windows still cut by offset and may split them. Abbreviations (`e.g.`, `Mr.`) are exempted from `standard_markdown` onwards
- **Streaming-friendly**: the final sentence is not left hanging — `flush()` guarantees nothing is dropped
- **Minimal runtime dependencies**: pure Python; third-party dependencies are avoided where possible
- **Embeddable**: sync iterator and async interface, fits FastAPI / Flask / CLI / desktop apps

## Language support

Chinese and English are both covered by the default rules, with no language detection needed for mixed text:

| Language | Terminal markers | Typical pitfalls |
| --- | --- | --- |
| Chinese | `。` `！` `？` `……` | Full-width punctuation, runs of ellipsis, closing quotes (`。”`) |
| English | `.` `!` `?` | Decimals, abbreviations, version numbers, punctuation inside parentheses |
| Mixed | union of the above | A Chinese sentence followed by English, Latin period followed by Chinese |

`。` and `.` are not confused during punctuation scanning: `Pi is 3.14` does not split on its decimal point, while `第 1 点。` does; a `direct` window may still cut by offset.

## Installation

Requires Python 3.10+.

### Install with pip (recommended)

```bash
python -m pip install --no-cache-dir --index-url https://pypi.org/simple sentiflow
```

This pins the official index and skips pip's cache, so a new release is installable even if your configured mirror has not synced yet.

### Install from source

Use an editable install when developing SentiFlow locally:

```bash
git clone https://github.com/Soyoger/sentiflow.git
cd sentiflow
python -m pip install -e .
```

## Quick start

See the [Quickstart guide](docs/en/quickstart.md) for every built-in strategy, custom strategies, language/format extension, and error handling.

### Synchronous

```python
from sentiflow import SentenceStream

stream = SentenceStream()

for token in ["Today", " the", " weather", " is", " great", "."]:
    for sentence in stream.feed(token):
        print(sentence)          # Today the weather is great.

for sentence in stream.flush():  # handle a trailing fragment with no punctuation
    print(sentence)
```

### Asynchronous

```python
from sentiflow import AsyncSentenceStream

stream = AsyncSentenceStream()

async for token in llm_client.stream(prompt):      # any async token source
    for sentence in await stream.feed(token):
        await tts.speak(sentence)

for sentence in await stream.flush():              # speak the trailing fragment
    await tts.speak(sentence)
```

### Wrapping an iterator

```python
from sentiflow import sentences

for sentence in sentences(llm_client.stream(prompt)):
    print(sentence, end="")
```

## How it works

Each `feed()` call moves through one pipeline: format parsing, boundary scanning, strategy decisions, output buffering, and the stream facade.

![SentiFlow processing pipeline](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/pipeline.png)

## Splitting rules

SentiFlow ships with ten built-in strategies in two families. Regular strategies split at punctuation and can apply first-sentence, length, Markdown, or timeout rules. Window strategies emit when a character, token, or time threshold is reached.

![Ten built-in strategy presets](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/strategy-presets.png)

### Regular strategies

Regular `Strategy` objects do not use a `Window`. The `default` strategy recognizes six punctuation marks in both Chinese and English: `，` `。` `？` `！` `：` `；` and `,` `.` `?` `!` `:` `;`.

| Strategy | Behavior |
| --- | --- |
| `default` | All six punctuation marks |
| `standard` | Adds multilingual punctuation |
| `standard_markdown` | Adds Markdown emphasis stripping, list-marker merging, abbreviation handling |
| `first_fast` | Rich punctuation for the first sentence, sentence-final punctuation afterwards |
| `first_fast_capped` | First sentence needs at least 4 characters; later ones use `rest_max_length=30` with nearest-boundary cutting |
| `tts` | First-sentence priority + 30-character cap + Markdown stripping + 0.5-second idle timeout |

Boundary examples:

| Input fragment | Emitted | Reason |
| --- | --- | --- |
| `Hello.` | yes | Period |
| `你好。` | yes | Chinese full stop |
| `Really?` | yes | Question mark |
| `Wow!` | yes | Exclamation mark |
| `First,` | yes | Comma also splits — the `default` trade-off: finer output, faster start |
| `综上：` | yes | Colon |
| `Pi is 3.` | not yet | A period after a digit waits for the next character to rule out a decimal (`3.14`); emitted once confirmed or on `flush()` |
| `See e.g.` | depends on strategy | `default` splits once more text follows; `standard_markdown` exempts the abbreviation |

> `first_fast_capped` uses the regular `rest_max_length` field and fixed nearest-boundary cutting, with no `Window`.

### Window strategies

`WindowStrategy` objects bound output by characters, tokens, elapsed time, idle time, or a combination. They cut directly at the triggering offset by default; use `window_cut="nearest"` to prefer a nearby language boundary.

| Strategy | Behavior |
| --- | --- |
| `window_chars` | Cuts directly at index 30 by default; optional nearest-boundary cut |
| `window_tokens` | Cuts directly at the 20th token boundary by default; optional nearest-boundary cut |
| `window_time` | Cuts at the current buffer end after 1 second by default; optional nearest-boundary cut |
| `window_hybrid` | Cuts directly at the index chosen by the first triggered dimension; optional nearest-boundary cut |

> Switch with `.replace(window_cut="nearest")`.

> Decision details, fallback order, and customization are in the [design notes](docs/en/design.md); classes, methods, enums, defaults, and extension points are in the [reference](docs/en/reference.md) and [extension guide](docs/en/extending.md).

## Why you need it

- **TTS playback**: feeding a synthesizer token by token sounds choppy and strains prosody; sentence-level input sounds natural
- **Live translation**: half-sentences translate poorly; whole sentences are stable
- **Frontend rendering**: keeps Markdown, code blocks, and tables from being torn apart mid-render
- **Reading experience**: sentence-by-sentence display tracks human reading rhythm better than character jitter

## Other language implementations

| Language | Repository | Status |
| --- | --- | --- |
| Java | [Soyoger/sentiflow4j](https://github.com/Soyoger/sentiflow4j) | Released 1.0.0 — Java 21+, zero runtime dependencies, `io.github.soyoger:sentiflow4j:1.0.0` |

If you maintain a port or want one for another language, open an issue.

## Related work

This problem has been solved before, and not shallowly. Here is the honest landscape, so you can decide whether SentiFlow is worth adding:

![SentiFlow's position among streaming and text-splitting tools](https://raw.githubusercontent.com/Soyoger/sentiflow/main/images/positioning.png)

| Project | Language / distribution | Streaming sentences | Markdown / code-block aware | Notes |
| --- | --- | --- | --- | --- |
| [sentence-stream](https://github.com/OHF-Voice/sentence-stream) | Python · PyPI · Apache-2.0 | complete | no (emphasis markers stripped only) | Finest rules: abbreviations, initials, `U.S.`, CJK punctuation, trailing quotes. 750k+ downloads/month, 3 GitHub stars |
| [streamcut](https://github.com/acus9345/streamcut) | TypeScript · npm · MIT | complete | yes (sentence + block modes) | Closest to what this project intends, but there is no Python version |
| [pipecat](https://github.com/pipecat-ai/pipecat) `SentenceAggregator` | Python · framework built-in | basic | no | Only usable inside its frame pipeline |
| [LiveKit Agents](https://github.com/livekit/agents) | Python · framework built-in | basic | no | Only usable inside `AgentSession` |
| [pySBD](https://github.com/nipunsadvilkar/pySBD) / [Chonkie](https://github.com/chonkie-inc/chonkie) | Python | not applicable | no | Whole-text splitters for RAG chunking, not streaming latency |

The short version: **`sentence-stream` proves the demand is real, `streamcut` proves the Markdown-block route works, and the Python side of Markdown-aware chunking is still empty.**

> Figures reflect research done in December 2026 and will drift.

## Design differences

No claim of originality on the rules: `sentence-stream` implements the heuristic — Chinese/English punctuation, abbreviation exemptions, chunk-boundary-independent output — more thoroughly than our first draft did. SentiFlow only adds what it leaves out:

1. **Two-phase splitting**: the `first_fast` presets use a rich punctuation set (`，。？！：；`) for the first sentence so speech or rendering starts early, then only accept sentence-final punctuation to stay semantically whole. Window strategies are a separate family, bounding length and latency by characters / tokens / elapsed time / idle time. `sentence-stream` and `streamcut` apply one rule set to the whole stream.
2. **Markdown / code-block awareness**: block mode emits paragraphs, headings, lists, tables, and fenced code blocks. Nothing is ever split inside a fence, and half a table row is never emitted. This is the current gap in the Python ecosystem, and the main reason this project exists.
3. **Tunable time-to-first-word**: existing implementations wait for one more character after a period before committing to a boundary, which costs the final sentence a beat. SentiFlow offers an `eager` mode that emits on terminal punctuation, trading a tiny mis-split risk for lower latency where TTS is sensitive.
4. **Chinese closers and mixed-text details**: trailing `。”`, `）`, `》` stay attached to their sentence; Chinese list markers (`1.`) are not emitted as standalone sentences; punctuation scanning and `nearest` mode try to preserve numbers, units, and version strings. A `direct` window prioritizes the length bound and may hard-cut.

**Explicit non-goals**: semantic chunking (that is Chonkie / SemanticChunker territory), tokenization, framework lock-in.

## Changelog

See [CHANGELOG.md](CHANGELOG.md) for additions, changes, fixes, and upgrade notes by version.

## Contributing

Issues describing the split you hit are welcome — attach the raw token sequence if you can. Please open an issue to align on rules before coding, so the rules do not conflict. See [CONTRIBUTING.md](CONTRIBUTING.md) for the full workflow and [AGENT.md](AGENT.md) for collaboration rules.

## License

[MIT](./LICENSE) © 2026 Soyoger
