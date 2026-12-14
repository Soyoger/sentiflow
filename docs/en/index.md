# SentiFlow Documentation

[English](index.md) | [简体中文](../zh/index.md)

## Start here

1. [Quickstart](quickstart.md) — install SentiFlow and create your first stream.
2. [Guides](guides.md) — choose sync or async APIs, handle Markdown, and configure timing.
3. [Reference](reference.md) — look up classes, methods, strategies, windows, enums, and errors.
4. [Extending](extending.md) — add custom strategies, languages, and format parsers.
5. [Design](design.md) — understand architecture, invariants, trade-offs, and release requirements.
6. [Changelog](../../CHANGELOG.md) — review version history and upgrade-relevant changes.

## What each page is for

| Page | Reader question |
| --- | --- |
| Quickstart | “How do I run the smallest example?” |
| Guides | “How do I integrate this into a real application?” |
| Reference | “What is the exact signature or default?” |
| Extending | “How do I add behavior without changing the core?” |
| Design | “Why was the API designed this way?” |
| Changelog | “What changed between versions?” |

## Runtime status

The streaming engine is implemented for plain text and the documented Markdown subset. Synchronous and asynchronous facades share the same boundary, window, timeout, and text-conservation rules.

## Other language implementations

- [sentiflow4j](https://github.com/Soyoger/sentiflow4j) — the Java port, version 1.0.0 (Java 21+).

## Community documents

Root community documents are English-first:

- [Agent guide](../../AGENT.md) — repository constraints, commands, and definition of done.
- [Contributing](../../CONTRIBUTING.md) — development setup, test layout, and submission workflow.
- [Security policy](../../SECURITY.md) — private vulnerability reporting and security boundaries.
- [Changelog](../../CHANGELOG.md) — canonical version history and upgrade-relevant changes.
