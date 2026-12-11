# Security Policy

[English](SECURITY.md) | [简体中文](SECURITY_ZH.md)

## Supported versions

Security fixes are provided for the following versions:

| Version | Security support |
| --- | --- |
| 1.0.x | Fixes provided |
| Earlier versions | Not supported |

## Reporting a vulnerability

Do not report security vulnerabilities, secrets, or personal sensitive information in public issues.

Use GitHub's private vulnerability reporting flow:

https://github.com/Soyoger/sentiflow/security/advisories/new

If that flow is unavailable, use the private contact method listed in the maintainer's GitHub profile. Include as much of the following as possible:

- Affected SentiFlow and Python versions.
- Reproduction steps or a minimal example.
- Input token sequence and expected versus actual behavior.
- Potential impact.
- Suggested fix direction, if available.

We will acknowledge the report within a reasonable time and coordinate a fix and disclosure timeline.

## Security boundaries

SentiFlow only handles streaming text segmentation. It does not provide:

- HTML sanitization or XSS protection.
- Moderation of LLM-generated content.
- Secure handling in downstream TTS, translation, or rendering components.

Markdown atomic blocks (fenced code, HTML blocks) buffer until closed or explicitly flushed. An unclosed block can grow without bound, so untrusted input can exhaust memory if left unchecked.

Integrators must enforce input-size limits, processing deadlines, and downstream rendering policies appropriate for their environment, and use `flush()` as an escape hatch for incomplete atomic blocks.

## Dependency policy

SentiFlow currently has no third-party runtime dependencies, and aims to keep them to a minimum. Development dependencies are used for testing, static analysis, builds, and optional live integration examples. In particular, `openai` and `python-dotenv` are development-only dependencies used by the DeepSeek example scripts; the core package does not import them. Any new runtime dependency must be justified in an issue, including its maintenance status and license.
