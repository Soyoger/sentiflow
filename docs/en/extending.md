# Extending

[English](README.md) | [简体中文](../zh/extending.md)

SentiFlow exposes three extension points:

1. Strategy objects for punctuation, length, timing, and cleanup rules.
2. Language profiles for punctuation, closers, and abbreviations.
3. Format parsers for format-specific atomic blocks.

## 1. Custom regular strategy

Construct a `Strategy` and pass it directly to a stream or wrapper. No global registration is required.

```python
from sentiflow import SentenceStream, Strategy

support = Strategy(
    name="support",
    first_terminators=frozenset("，。？！：；,.?!:;"),
    rest_terminators=frozenset("。！？.!?"),
    first_min_length=4,
    rest_max_length=80,
    timeout=0.8,
    timing="eager",
)

stream = SentenceStream(support)
```

Strategy objects are immutable. Derive a variant with `replace()`:

```python
stricter = support.replace(rest_max_length=50)
```

## 2. Custom window strategy

Use `WindowStrategy` when the behavior needs character, token, elapsed-time, or idle-time windows.

```python
from sentiflow import SentenceStream, Window, WindowCut, WindowMode, WindowStrategy

bounded = WindowStrategy(
    name="bounded",
    window=Window(
        chars=120,
        tokens=40,
        max_wait=1.5,
        mode=WindowMode.ANY,
    ),
    window_cut=WindowCut.NEAREST,
)

stream = SentenceStream(bounded)
```

`WindowStrategy` carries no terminators by default, so only thresholds cut. Pass `first_terminators` / `rest_terminators` when punctuation should cut earlier; with `WindowCut.NEAREST` and no terminators, cuts fall back to whitespace and then a hard cut.

Use `WindowMode.ALL` only when every configured dimension must be satisfied.

## 3. Derive from a preset

```python
from sentiflow import SentenceStream, Window, WindowCut, strategies

fast = strategies.first_fast_capped.replace(rest_max_length=24)

windowed = strategies.window_chars.replace(
    name="long_chunks",
    window=Window(chars=160),
    window_cut=WindowCut.NEAREST,
)

SentenceStream(fast)
SentenceStream(windowed)
```

Built-in presets are shared immutable values. Never mutate them in place.

## 4. Language profiles

A language profile contains data only. Register it, combine it with existing profiles, and use the combined rule sets in a custom strategy.

```python
from sentiflow import LanguageProfile, Strategy, languages

languages.register(
    LanguageProfile(
        code="es",
        terminators=frozenset(".!?¡¿"),
        sentence_final=frozenset(".!?"),
        closers=frozenset(")]}\"'"),
    )
)

profile = languages.combine("zh", "en", "es")

custom = Strategy(
    name="zh_en_es",
    first_terminators=profile.terminators,
    rest_terminators=profile.sentence_final,
    closers=profile.closers,
    abbreviations=profile.abbreviations,
)
```

Rules:

- `sentence_final` must be a subset of `terminators`.
- Character sets contain single characters.
- Duplicate language codes are rejected.
- Built-in presets combine `zh + en` once at import time. Later registrations do not silently change them.

## 5. Format parsers

Implement `FormatParser` and register a factory with `FormatRegistry`.

```python
from sentiflow import FormatParser, formats


class TableFormatParser(FormatParser):
    @property
    def atomic(self) -> bool:
        return False

    def feed(self, text: str) -> None:
        pass

    def flush(self) -> None:
        pass

    def reset(self) -> None:
        pass


formats.register("table", TableFormatParser)
parser = formats.create("table")
```

`FormatRegistry` accepts custom string names. The high-level `sentences()` / `asentences()` `format` argument currently accepts only `StreamFormat.PLAIN` or `StreamFormat.MARKDOWN`. A custom registry name is a parser-layer extension point.

Use an isolated registry for tests or plugins:

```python
from sentiflow import FormatRegistry

registry = FormatRegistry()
registry.register("table", TableFormatParser)
parser = registry.create("table")
```

## 6. Extension boundaries

Extensions must preserve these rules:

- Do not perform I/O, start threads, or create global timers.
- Do not bypass text conservation or emit already-emitted text.
- Do not disable format-layer atomic protection.
- Keep strategy and window objects immutable.
- Add table-driven tests for every new rule.
- Cover Chinese, English, and mixed input when relevant.
- Update both English and Chinese documentation in the same change.

## 7. Choosing an extension point

| Need | Extension point |
| --- | --- |
| Different punctuation or length policy | `Strategy` |
| Character/token/time bounds | `WindowStrategy` |
| New language punctuation or abbreviations | `LanguageProfile` |
| New atomic format construct | `FormatParser` |
| Framework-specific pipeline | External adapter package |
