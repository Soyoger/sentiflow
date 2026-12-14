# Changelog

[English](CHANGELOG.md) | [简体中文](CHANGELOG_ZH.md)

This file follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/). `CHANGELOG_ZH.md` is a maintained translation.

## [1.0.2] - 2026-12-14

### Changed

- The pip install command in both READMEs and both quickstart guides now pins the official index and skips pip's cache: `python -m pip install --no-cache-dir --index-url https://pypi.org/simple sentiflow`. A mirror that has not synced yet no longer makes a fresh release look unavailable.

### Fixed

- The four README diagrams now use absolute `raw.githubusercontent.com` URLs instead of repo-relative paths, so they render on the PyPI project page as well as on GitHub.

## [1.0.1] - 2026-12-14

### Added

- `examples/en/` and `examples/zh/` each hold ten live DeepSeek scripts, one per built-in strategy; the four window scripts also demonstrate custom thresholds through `replace(window=Window(...))`.
- `requirements.txt` now carries `build>=1.2` and `twine>=5.0`, so `python -m build`, `twine check`, and `twine upload` work without the full `dev` extra.

### Changed

- Window strategies no longer cut on punctuation. `WindowStrategy` terminator sets now default to empty, so `window_chars`, `window_tokens`, `window_time`, and `window_hybrid` cut only when a threshold is reached. Pass `first_terminators` / `rest_terminators` through `replace()` to let punctuation cut earlier.
- `window_time` now uses `Window(max_wait=0.1)` instead of `Window(max_wait=1.0)`.

### Removed

- `examples/deepseek/` and its shared `examples.deepseek._deepseek_chat` helper, together with `tests/unit/test_llm_config.py`. Scripts import `sentiflow` directly, so `examples.deepseek` is no longer importable, and `.env` keeps only `DEEPSEEK_API_KEY`, `DEEPSEEK_BASE_URL`, and `DEEPSEEK_MODEL`.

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

[1.0.2]: https://github.com/Soyoger/sentiflow/releases/tag/v1.0.2
[1.0.1]: https://github.com/Soyoger/sentiflow/releases/tag/v1.0.1
[1.0.0]: https://github.com/Soyoger/sentiflow/releases/tag/v1.0.0
