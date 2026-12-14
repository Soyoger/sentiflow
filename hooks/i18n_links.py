"""Fix markdown links that MkDocs cannot resolve on the built site.

mkdocs-static-i18n builds each language as a separate site but leaves manual
cross-language links (the ``English | 简体中文`` switch lines) untouched. It also
cannot resolve links to files outside ``docs/`` (root community documents such
as CHANGELOG.md). This hook rewrites both kinds so the site has no dead links,
while the sources keep GitHub-friendly relative links.
"""

import os
import posixpath
import re
from pathlib import PurePosixPath

from mkdocs.config.defaults import MkDocsConfig
from mkdocs.structure.files import File
from mkdocs.structure.pages import Page

_DEFAULT_REPO = "https://github.com/Soyoger/sentiflow"
_LOCALE_LINK = re.compile(r"(?:\.\./)*(en|zh)/([A-Za-z0-9_./-]+\.md)")
_OUTSIDE_LINK = re.compile(r"\]\(((?:\.\./)+)([A-Za-z0-9_./-]+\.[A-Za-z0-9]+)(#[^)\s]*)?\)")


def _blob_base(config: MkDocsConfig) -> str:
    """Return the GitHub blob base URL for links to repository files."""
    repo = (config.repo_url or _DEFAULT_REPO).rstrip("/")
    if repo.endswith(".git"):
        repo = repo[: -len(".git")]
    branch = "main"
    parts = (config.edit_uri or "").split("/")
    if len(parts) > 1 and parts[0] == "edit":
        branch = parts[1]
    return f"{repo}/blob/{branch}/"


def _rewrite_outside_links(markdown: str, page: Page, config: MkDocsConfig) -> str:
    """Point links that escape ``docs/`` at their GitHub blob URL."""
    src_dir = PurePosixPath(page.file.src_uri).parent.as_posix()
    docs_name = os.path.basename(config.docs_dir)
    base = _blob_base(config)

    def replace(match: re.Match) -> str:
        ups, target, anchor = match.group(1), match.group(2), match.group(3) or ""
        resolved = posixpath.normpath(f"{src_dir}/{ups}{target}")
        if not resolved.startswith("../"):
            return match.group(0)
        repo_path = posixpath.normpath(f"{docs_name}/{resolved}")
        return f"]({base}{repo_path}{anchor})"

    return _OUTSIDE_LINK.sub(replace, markdown)


def _rewrite_locale_links(markdown: str, page: Page, config: MkDocsConfig, plugin) -> str:
    """Resolve cross-language links to the matching page of the other site."""
    current = plugin.current_language
    default = plugin.default_language

    def replace(match: re.Match) -> str:
        locale, rel = match.group(1), match.group(2)
        if locale == current:
            # Same-language links are resolved by MkDocs itself.
            return match.group(0)
        src = PurePosixPath(locale) / rel
        dest = PurePosixPath(rel)
        if locale != default:
            dest = PurePosixPath(locale) / dest
        if dest.name == "README.md":
            dest = dest.with_name("index.md")
        parent, name = dest.parent.as_posix(), dest.stem
        if config.use_directory_urls and name != "index":
            dest_uri = f"{parent}/{name}/index.html" if parent != "." else f"{name}/index.html"
        else:
            dest_uri = f"{parent}/{name}.html" if parent != "." else f"{name}.html"
        file = File(
            src.as_posix(),
            config.docs_dir,
            config.site_dir,
            config.use_directory_urls,
            dest_uri=dest_uri,
        )
        # Relative to the current page so the link works under any base path.
        return file.url_relative_to(page.file.url)

    return _LOCALE_LINK.sub(replace, markdown)


def on_page_markdown(markdown: str, page: Page, config: MkDocsConfig, **kwargs) -> str:
    plugin = config.plugins.get("i18n")
    if plugin is None:
        return markdown
    markdown = _rewrite_outside_links(markdown, page, config)
    return _rewrite_locale_links(markdown, page, config, plugin)