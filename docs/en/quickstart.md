# Quickstart

[English](README.md) | [简体中文](../zh/quickstart.md)

## Install

```bash
python -m pip install --no-cache-dir --index-url https://pypi.org/simple sentiflow
```

This pins the official index and skips pip's cache, so a new release is installable even if your configured mirror has not synced yet.

Python 3.10 or newer is required. To install from source instead:

```bash
git clone https://github.com/Soyoger/sentiflow.git
cd sentiflow
pip install -e .
```

## Choose a stream

| Input | Synchronous | Asynchronous |
| --- | --- | --- |
| Plain text | `SentenceStream` | `AsyncSentenceStream` |
| Markdown | `MarkdownStream` | `AsyncMarkdownStream` |
| Iterable wrapper | `sentences()` | `asentences()` |

## Synchronous plain text

```python
from sentiflow import SentenceStream

stream = SentenceStream("default")

for token in ["Today", " the", " weather", " is", " great", "."]:
    for sentence in stream.feed(token):
        print(sentence)

for sentence in stream.flush():
    print(sentence)
```

`feed()` returns completed segments. Always call `flush()` at end of input.

## Asynchronous plain text

```python
from sentiflow import AsyncSentenceStream

stream = AsyncSentenceStream("first_fast")

async for token in llm_client.stream(prompt):
    for sentence in await stream.feed(token):
        await tts.speak(sentence)

for sentence in await stream.flush():
    await tts.speak(sentence)

await stream.aclose()
```

## Wrap an iterator

```python
from sentiflow import sentences

for sentence in sentences(llm_client.stream(prompt), strategy="tts"):
    print(sentence)
```

```python
from sentiflow import asentences

async for sentence in asentences(llm_client.stream(prompt), strategy="first_fast"):
    await tts.speak(sentence)
```

## Live LLM streaming

SentiFlow does not require an LLM SDK. This optional example uses `openai` with an OpenAI-compatible endpoint:

```bash
python -m pip install openai
```

```python
import os

from openai import OpenAI
from sentiflow import sentences

client = OpenAI(
    api_key=os.environ["OPENAI_API_KEY"],
    base_url=os.environ.get("OPENAI_BASE_URL"),
)


def text_deltas():
    with client.chat.completions.create(
        model=os.environ.get("OPENAI_MODEL", "gpt-4o-mini"),
        messages=[{"role": "user", "content": "Say hello in two short sentences."}],
        stream=True,
    ) as response:
        for chunk in response:
            if chunk.choices and chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content


for sentence in sentences(text_deltas(), strategy="first_fast"):
    print(sentence)

client.close()
```

For DeepSeek, set `OPENAI_API_KEY`, `OPENAI_BASE_URL=https://api.deepseek.com`, and `OPENAI_MODEL=deepseek-chat` in the snippet above. The repository also includes opt-in Chinese and English DeepSeek scripts under `examples/en/` and `examples/zh/`; they read `DEEPSEEK_*` variables instead (see [`.env.example`](../../.env.example)) and are documented in [Contributing](../../CONTRIBUTING.md#test-layout).

## Choose a strategy

SentiFlow defines ten presets: six regular strategies and four window strategies.

```python
from sentiflow import MarkdownStream, SentenceStream

SentenceStream("default")
SentenceStream("standard")
MarkdownStream("standard_markdown")
SentenceStream("first_fast")
SentenceStream("first_fast_capped")
SentenceStream("tts")

SentenceStream("window_chars")
SentenceStream("window_tokens", token_counter=count_tokens)
SentenceStream("window_time")
SentenceStream("window_hybrid")
```

| Strategy | Use it when |
| --- | --- |
| `default` | You want general punctuation-based output |
| `standard` | You need additional multilingual sentence marks |
| `standard_markdown` | You render Markdown |
| `first_fast` | First-sentence latency matters most |
| `first_fast_capped` | You want fast start and bounded later output |
| `tts` | You synthesize speech |
| `window_chars` | You need a character bound |
| `window_tokens` | You need a token bound |
| `window_time` | You need an elapsed-time bound |
| `window_hybrid` | You need combined bounds |

Window strategies carry no terminators: they ignore punctuation and cut only when a threshold is reached.

See [Reference → Built-in strategies](reference.md#3-built-in-strategies) for exact defaults.

## Custom strategy

```python
from sentiflow import SentenceStream, Strategy

custom = Strategy(
    name="support",
    first_terminators=frozenset("，。？！：；,.?!:;"),
    rest_terminators=frozenset("。！？.!?"),
    first_min_length=4,
    rest_max_length=80,
    timeout=0.8,
)

stream = SentenceStream(custom)
```

See [Extending](extending.md) for window strategies, language profiles, and format parsers.

## Next steps

- [Guides](guides.md): streaming patterns, Markdown, timing, lifecycle, and production concerns.
- [Reference](reference.md): public API, strategies, windows, enums, and errors.
- [Extending](extending.md): customization and extension points.
- [Design](design.md): architecture and decision records.
