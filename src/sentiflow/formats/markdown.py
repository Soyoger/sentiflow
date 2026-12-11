"""Incremental parser for Markdown atomic blocks and protected spans."""

import re

from .base import FormatParser

_FENCE_OPEN = re.compile(r"^\s{0,3}(`{3,}|~{3,})")
_INLINE_CODE = re.compile(r"(`+)(.*?)\1", re.DOTALL)
# Block-level HTML tags (CommonMark type 6) plus comments. A line opening one of
# these starts an HTML block that runs until a blank line.
_HTML_BLOCK_TAGS = (
    "address|article|aside|base|basefont|blockquote|body|caption|center|col|colgroup|"
    "dd|details|dialog|dir|div|dl|dt|fieldset|figcaption|figure|footer|form|frame|"
    "frameset|h[1-6]|head|header|hr|html|iframe|legend|li|link|main|menu|menuitem|"
    "nav|noframes|ol|optgroup|option|p|param|section|source|summary|table|tbody|td|"
    "tfoot|th|thead|title|tr|track|ul"
)
_HTML_BLOCK_OPEN = re.compile(
    rf"^\s{{0,3}}<(?:{_HTML_BLOCK_TAGS})(?:\s|/?>|$)|^\s{{0,3}}<!--",
    re.IGNORECASE,
)


class MarkdownFormatParser(FormatParser):
    """Track fenced code blocks without deciding final split positions.

    The parser re-analyses the pending buffer after each feed or compaction.
    This keeps offsets correct across arbitrary token boundaries while the
    engine remains the only component that chooses emission points.
    """

    def __init__(self) -> None:
        self._text = ""
        self._atomic = False
        self._spans: tuple[tuple[int, int], ...] = ()
        self._starts_mid_line = False

    @property
    def atomic(self) -> bool:
        return self._atomic

    def feed(self, text: str) -> None:
        self._text += text
        self._analyse()

    def flush(self) -> None:
        """Keep an unclosed fence protected until the engine flushes it."""

    def reset(self) -> None:
        self._text = ""
        self._atomic = False
        self._spans = ()
        self._starts_mid_line = False

    def compact(self, consumed: int) -> None:
        if consumed <= 0:
            return
        prefix = self._text[:consumed]
        self._text = self._text[consumed:]
        # After compaction the buffer may begin mid-line. A fence can only open
        # at a true line start, so remember whether the fragment is a continuation.
        self._starts_mid_line = bool(self._text) and not prefix.endswith("\n")
        self._analyse()

    def protected_spans(self) -> tuple[tuple[int, int], ...]:
        return self._spans

    def _analyse(self) -> None:
        fence_char = ""
        fence_length = 0
        fence_start = 0
        html_start = -1
        offset = 0
        spans: list[tuple[int, int]] = []
        for line_index, line in enumerate(self._text.splitlines(keepends=True)):
            content = line.rstrip("\r\n")
            mid_line_fragment = line_index == 0 and self._starts_mid_line
            if fence_char:
                # A closing fence must use the same marker and be at least as
                # long as the opening fence.
                closing = re.fullmatch(
                    rf"\s{{0,3}}{re.escape(fence_char)}{{{fence_length},}}\s*",
                    content,
                )
                if closing is not None:
                    spans.append((fence_start, offset + len(line)))
                    fence_char = ""
            elif html_start >= 0:
                # An HTML block runs until a blank line; the blank line itself
                # is not part of the block.
                if not content.strip():
                    spans.append((html_start, offset))
                    html_start = -1
            elif not mid_line_fragment:
                # Skip fence/HTML detection on a mid-line fragment left by
                # compaction, since neither can open mid-line.
                match = _FENCE_OPEN.match(content)
                if match is not None:
                    marker = match.group(1)
                    info = content[match.end() :]
                    # CommonMark forbids backticks in a backtick fence's info
                    # string; such a run is inline code, not an open fence.
                    if not (marker[0] == "`" and "`" in info):
                        fence_char = marker[0]
                        fence_length = len(marker)
                        fence_start = offset
                elif _HTML_BLOCK_OPEN.match(content):
                    html_start = offset
            offset += len(line)

        self._atomic = bool(fence_char) or html_start >= 0
        if fence_char:
            # The engine may wait indefinitely for a closing fence; flush()
            # remains the explicit escape hatch for incomplete input.
            spans.append((fence_start, len(self._text)))
        if html_start >= 0:
            spans.append((html_start, len(self._text)))

        for match in _INLINE_CODE.finditer(self._text):
            # Fenced code and HTML blocks are already protected as one span; do
            # not add redundant inline spans inside them.
            if not any(start <= match.start() < end for start, end in spans):
                spans.append((match.start(), match.end()))

        self._spans = tuple(sorted(spans))


__all__ = ["MarkdownFormatParser"]
