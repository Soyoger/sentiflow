# AGENT.md

[English](AGENT.md) | [简体中文](AGENT_ZH.md)

This file defines the working agreement for human contributors and AI agents in the SentiFlow repository. Read these files before making changes:

1. [docs/en/design.md](docs/en/design.md): product goals, strategy semantics, and architectural constraints.
2. [docs/en/reference.md](docs/en/reference.md): public API, defaults, and extension contracts.
3. [CONTRIBUTING.md](CONTRIBUTING.md): development, testing, and submission workflow.

## Project purpose

SentiFlow is a pure-Python SDK that normalizes streaming LLM tokens into natural-language sentences or Markdown blocks for UI, TTS, real-time translation, and other downstream consumers.

## Required design constraints

- Support Python 3.10+ while minimizing third-party runtime dependencies.
- Name convenience functions `sentences()` / `asentences()`; do not add `split` / `asplit` aliases.
- Keep two strategy families:
  - `Strategy`: regular strategy without `window`; uses `rest_max_length` and top-level `timeout`.
  - `WindowStrategy`: owns `window` / `window_cut`; has no `rest_max_length` or top-level `timeout`.
- Expose window presets through the same `strategies` namespace; do not add a separate `windows` namespace.
- Keep `Strategy`, `WindowStrategy`, and `Window` immutable and safe to share across streams.
- Stream instances are not thread-safe; one instance serves one stream at a time.
- Preserve text conservation (unless Markdown stripping is enabled), forward-only progress, idempotent `flush()`, and bounded plain-text buffering.
- Markdown atomic-block integrity takes precedence over windows, `rest_max_length`, and `hard_limit`.
- Write source files, classes, functions, and inline comments in English. Explain why non-obvious constraints exist instead of restating each line.
- Root documents are English-first; Chinese translations use the `_ZH.md` suffix, including `README_ZH.md`, and stay in sync with the English versions.
- Keep modules single-purpose: separate models, validation, presets, registries, lifecycle, and scheduling.

## Code organization

```text
src/sentiflow/
├── __init__.py          # Stable public API
├── enums.py             # Public enums
├── errors.py            # Exception hierarchy
├── engine/              # Engine contracts and internal models
├── strategies/          # Strategy models, validation, presets, and resolution
├── streams/             # Lifecycle, sync/async facades, and convenience functions
├── formats/             # Format parsers and format registry
├── languages/           # LanguageProfile, registry, and en/zh profiles
├── lang.py              # Compatibility layer
├── strategy.py          # Compatibility layer
└── window.py            # Compatibility layer
```

Add languages under `languages/<code>/`, describe their data with `LanguageProfile`, and register them with `LanguageRegistry`. Add formats by implementing `FormatParser` and registering a factory with `FormatRegistry`; custom string format names are supported and built-in `StreamFormat` values are normalized automatically. Compatibility modules only re-export symbols and must not contain new implementations.

## Development commands

```powershell
python -m pip install -e ".[dev]"
python -m pytest --cov=sentiflow --cov-report=term-missing --cov-fail-under=80
python -m ruff check .
python -m mypy src/sentiflow
python -m build
python -m mkdocs build --strict
```

Run at least the following before submitting:

```powershell
python -m pytest --cov=sentiflow --cov-report=term-missing --cov-fail-under=80
python -m ruff check .
python -m mypy src/sentiflow
python -m build
python -m mkdocs build --strict
```

## Change policy

1. Write a failing test before implementing behavior.
2. Strategy semantic changes must update `docs/en/design.md`, `docs/zh/design.md`, both `reference.md` files, and both READMEs.
3. New public symbols must update `src/sentiflow/__init__.py`, `__all__`, and API tests.
4. Do not compile regular expressions in hot paths or repeatedly concatenate long strings in ways that cause quadratic behavior.
5. Do not add framework adapters to the core package; pipecat, LiveKit, and LangChain adapters must live outside it.
6. Do not run `git commit`, `git push`, or change Git configuration without explicit user approval.

## Definition of done

- New or changed behavior has test coverage.
- Public APIs, defaults, and enum values match the design documentation.
- `ruff`, `mypy`, `pytest`, and build commands pass.
- Avoid new runtime dependencies unless they are explicitly justified.
- Text conservation, forward-only progress, idempotent reset, and buffer bounds remain intact.
- Documentation matches the public API, defaults, and actual behavior.
