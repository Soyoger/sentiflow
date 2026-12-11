# SentiFlow Documentation

[English](en/README.md) | [简体中文](zh/README.md)

This directory contains the user guide, API reference, extension guide, and design notes for SentiFlow.

## Documentation map

| Path | Purpose |
| --- | --- |
| [`en/README.md`](en/README.md) | English documentation home and reading order |
| [`en/quickstart.md`](en/quickstart.md) | Install and run the first stream |
| [`en/guides.md`](en/guides.md) | Streaming, Markdown, timing, lifecycle, and production usage |
| [`en/reference.md`](en/reference.md) | Public API, built-in strategies, windows, enums, and errors |
| [`en/extending.md`](en/extending.md) | Custom strategies, language profiles, and format parsers |
| [`en/design.md`](en/design.md) | Goals, architecture, invariants, trade-offs, and release engineering |
| [`../CHANGELOG.md`](../CHANGELOG.md) | Canonical English version history, release notes, and upgrade-relevant changes |
| [`zh/`](zh/README.md) | Chinese mirror of the English documentation |
| [`../AGENT.md`](../AGENT.md) | English-first agent and contributor working agreement |
| [`../CONTRIBUTING.md`](../CONTRIBUTING.md) | English-first development and submission workflow |
| [`../SECURITY.md`](../SECURITY.md) | English-first security policy and private reporting process |

## Structure

```text
docs/
├── README.md
├── en/
│   ├── README.md
│   ├── quickstart.md
│   ├── guides.md
│   ├── reference.md
│   ├── extending.md
│   └── design.md
├── zh/
│   ├── README.md
│   ├── quickstart.md
│   ├── guides.md
│   ├── reference.md
│   ├── extending.md
│   └── design.md
```

## Release notes

[`CHANGELOG.md`](../CHANGELOG.md) is the canonical release record. It follows Keep a Changelog and tracks unreleased changes, published versions, and upgrade-relevant differences. GitHub Releases provide the corresponding tagged artifacts and download links.

## Language policy

English is the primary language for all root community documents and the `docs/en/` tree. Chinese translations are maintained locally.

| English | Chinese localization |
| --- | --- |
| [`../README.md`](../README.md) | [`../README_ZH.md`](../README_ZH.md) |
| [`AGENT.md`](../AGENT.md) | [`AGENT_ZH.md`](../AGENT_ZH.md) |
| [`CONTRIBUTING.md`](../CONTRIBUTING.md) | [`CONTRIBUTING_ZH.md`](../CONTRIBUTING_ZH.md) |
| [`SECURITY.md`](../SECURITY.md) | [`SECURITY_ZH.md`](../SECURITY_ZH.md) |
| [`CHANGELOG.md`](../CHANGELOG.md) | [`CHANGELOG_ZH.md`](../CHANGELOG_ZH.md) |

## Writing rules

- English is the primary documentation language; Chinese is a maintained localization.
- User guides describe what readers can do. Reference pages describe exact signatures and defaults.
- Design pages explain why the API looks the way it does.
- Every public behavior must have a matching test or be clearly marked as not yet available.
- Numbers must include conditions and a reproducible source.
- Both languages must be updated in the same change.
