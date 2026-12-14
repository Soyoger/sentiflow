# Contributing to SentiFlow

[English](CONTRIBUTING.md) | [简体中文](CONTRIBUTING_ZH.md)

Thank you for contributing to SentiFlow. Before submitting code, read [AGENT.md](AGENT.md), the [documentation home](docs/en/README.md), the [design guide](docs/en/design.md), and the [API reference](docs/en/reference.md).

## Development environment

Python 3.10 or newer is required.

```powershell
git clone https://github.com/Soyoger/sentiflow.git
cd sentiflow
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
```

On macOS / Linux:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -e ".[dev]"
```

## Local verification

```powershell
python -m pytest --cov=sentiflow --cov-report=term-missing --cov-fail-under=80
python -m ruff check .
python -m mypy src/sentiflow
python -m build
python -m twine check dist/*
```

## Test layout

The repository separates tests by purpose:

```text
tests/
├── unit/          # Models, registries, public API, engine, and stream lifecycle
├── functional/    # 1000 Chinese/English records with sync/async streaming tests
└── manual/        # Ten-strategy diagnostics for Chinese and English samples
examples/
├── en/            # One live DeepSeek script per built-in strategy (English)
└── zh/            # One live DeepSeek script per built-in strategy (Chinese)
```

Print the actual output for all ten strategies:

```powershell
python -m pytest tests/manual -s -rxX
```

The `examples/en/` and `examples/zh/` scripts make real network calls and are not collected by the default pytest run or executed in CI. There is one script per built-in strategy, ten in each language. They load the repository-root `.env` automatically; exported environment variables take precedence. Copy `.env.example` to `.env` and fill in your credentials. If you do not need the full development extra, install the local package and the example, documentation, and publishing dependencies from `requirements.txt`:

```powershell
python -m pip install -e .
python -m pip install -r requirements.txt
python examples/zh/deepseek_default_strategy.py
python examples/en/deepseek_default_strategy.py
```

`DEEPSEEK_API_KEY` is required. Never commit `.env` files or real credentials.

Functional fixtures and test modules are generated:

```powershell
python tests/functional/data/generate_data.py
python tests/functional/generate_tests.py
```

Generated files are committed. Use `--check` before submitting to verify that they match the generators:

```powershell
python tests/functional/data/generate_data.py --check
python tests/functional/generate_tests.py --check
```

## Documentation site

The documentation site is built with MkDocs and the `mkdocs-static-i18n` plugin. Each language's `README.md` is its homepage: English at the site root, Chinese under `/zh/`. Every page has a language switch link at the top.

[`.github/workflows/docs.yml`](.github/workflows/docs.yml) builds and deploys the site to GitHub Pages on every push to `main`; it can also be triggered manually (`workflow_dispatch`). One-time setup: repository **Settings → Pages → Build and deployment → Source** must be **GitHub Actions**. No `gh-pages` branch or extra secrets are needed. The site URL is <https://soyoger.github.io/sentiflow/>.

Local preview:

```powershell
python -m pip install mkdocs mkdocs-static-i18n
python -m mkdocs serve
```

## Submission workflow

1. Open an issue describing the problem, expected behavior, and reproduction steps.
2. Create a feature branch from `main`.
3. Write a failing test before implementing the behavior.
4. Minimize third-party runtime dependencies.
5. Update affected documentation, defaults, and public API tests.
6. Run the complete local verification suite.
7. Submit a pull request and complete the PR checklist.

Conventional Commits are recommended:

```text
feat: add window strategy support
fix: preserve closing quotes
docs: clarify async feed contract
test: cover mixed Chinese and English boundaries
```

## Strategy change rules

- Update the design guide and reference under both `docs/en/` and `docs/zh/` before changing a strategy.
- Use `Strategy` for regular policies; do not add a `window` field.
- Use `WindowStrategy` for window policies; do not add top-level `timeout` or `rest_max_length`.
- Keep strategy and window objects immutable.
- Add at least one table-driven test for every rule.
- Cover Chinese, English, and mixed input when relevant.
- Do not leak framework-specific logic into the core package.

## Documentation rules

- English is the primary documentation language; Chinese is a maintained localization.
- Keep `README.md` and `README_ZH.md` synchronized; `README.md` is the canonical English entry point.
- Update `docs/en/reference.md` and `docs/zh/reference.md` together when public APIs, enum values, or defaults change.
- Put user tasks in Quickstart or Guides, exact signatures in Reference, and design rationale in Design.
- Root community documents are English-first; Chinese translations use the `_ZH.md` suffix.
- Documentation must match the public API and actual behavior.

## Code of conduct

All participants must follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Security issues

Do not report security vulnerabilities in public issues. See [SECURITY.md](SECURITY.md) for the private reporting process.
