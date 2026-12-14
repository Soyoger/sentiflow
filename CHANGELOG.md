# Changelog

[English](CHANGELOG.md) | [简体中文](CHANGELOG_ZH.md)

This file follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). `CHANGELOG_ZH.md` is a maintained translation.

## [Unreleased]

### Changed

- Window strategies no longer cut on punctuation. `WindowStrategy` terminator sets now default to empty, so `window_chars`, `window_tokens`, `window_time`, and `window_hybrid` cut only when a threshold is reached. Pass `first_terminators` / `rest_terminators` through `replace()` to let punctuation cut earlier.
- `window_time` now uses `Window(max_wait=0.1)` instead of `Window(max_wait=1.0)`.

## [1.0.0] - 2026-12-11

### Added

- Streaming split engine for Chinese and English with abbreviation/number protection, two-stage first-sentence rules, character/token/time windows, nearest cuts, and `hard_limit`.
- Ten built-in strategies, synchronous/asynchronous stream APIs, and `sentences()` / `asentences()` convenience functions.
- Incremental Markdown parsing with fenced/inline code protection, basic cleanup, and block output.
- Extensible language profiles and format parsers through `LanguageRegistry` and `FormatRegistry`.
- English-first documentation and community files with maintained Chinese localizations.
- Optional DeepSeek integration scripts with environment-based configuration and Chinese/English entry points.
- Unit, functional, and manual test suites, including 1000 bilingual functional records and 4112 passing tests.

### Changed

- Standardized the package on Python 3.10+, stable PEP 440 version `1.0.0`, English source comments, and a modular `src/` layout.
- Added CI, coverage, Ruff, mypy, build, and PyPI release workflows.

### Fixed

- Reduced orphan punctuation-only fragments from window strategies at punctuation boundaries; forced cuts at window limits may still isolate punctuation, and trailing punctuation is preserved by `flush()`.

[1.0.0]: https://github.com/Soyoger/sentiflow/releases/tag/v1.0.0
