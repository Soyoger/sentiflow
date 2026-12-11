## Summary

Describe the change and the problem it solves.

## Related issue

Closes #

## Changes

-
-

## Verification

- [ ] `python -m pytest --cov=sentiflow --cov-report=term-missing --cov-fail-under=80`
- [ ] `python -m ruff check .`
- [ ] `python -m mypy src/sentiflow`
- [ ] `python -m build`
- [ ] `python -m twine check dist/*`

## Design checklist

- [ ] Public API and `__all__` are updated if needed.
- [ ] `docs/en/design.md` and `docs/zh/design.md` reflect new classes, methods, enums, and defaults.
- [ ] `docs/en/reference.md` and `docs/zh/reference.md` reflect public API changes.
- [ ] Both README languages are updated if user-facing behavior changed.
- [ ] English remains the primary language for root community documents.
- [ ] No runtime dependency was added.
- [ ] Strategy and window objects remain immutable.
- [ ] Tests cover Chinese, English, and mixed input where relevant.
- [ ] No secrets or private data are included.

## Screenshots or traces

Optional. For streaming bugs, include the exact token sequence and emitted output.
