"""Optional Markdown cleanup applied only to Markdown stream output."""

import re

_CODE_PATTERN = re.compile(r"(```.*?```|~~~.*?~~~|`+[^`\n]*`+)", re.DOTALL)
_HEADING_PATTERN = re.compile(r"^\s{0,3}#{1,6}\s+", re.MULTILINE)
_LIST_PATTERN = re.compile(r"^(\s*)(?:[-+*]|\d+[.)])\s+", re.MULTILINE)
_EMPHASIS_PATTERN = re.compile(r"(\*\*|__|~~|\*|_)(.*?)\1")
_LINK_PATTERN = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
_THEMATIC_PATTERN = re.compile(r"^\s{0,3}(?:\*\s*){3,}$|^\s{0,3}(?:-\s*){3,}$", re.MULTILINE)


def strip_markdown(text: str, *, preserve_code: bool, merge_lists: bool) -> str:
    """Remove a practical Markdown subset while optionally retaining code."""

    if not preserve_code:
        text = _CODE_PATTERN.sub("", text)
        text = re.sub(r"(?:```|~~~).*\Z", "", text, flags=re.DOTALL)

    parts = _CODE_PATTERN.split(text)
    for index in range(0, len(parts), 2):
        part = parts[index]
        part = _HEADING_PATTERN.sub("", part)
        if merge_lists:
            part = _LIST_PATTERN.sub(r"\1", part)
        part = _THEMATIC_PATTERN.sub("", part)
        part = _LINK_PATTERN.sub(r"\1", part)
        part = _EMPHASIS_PATTERN.sub(r"\2", part)
        parts[index] = part
    return "".join(parts)


__all__ = ["strip_markdown"]
