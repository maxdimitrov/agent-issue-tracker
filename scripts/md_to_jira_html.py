"""Markdown -> Jira HTML for issue bodies that contain task lists.

Stdlib-only (Python 3.10+). Shipped as a plugin asset; the Jira backend
(backends/jira.md, `create_issue` / `edit_body`) pipes a body through it
when the body has a `- [ ]` / `- [x]` line outside a code fence, then
writes the output with `contentFormat: "html"`:

    python3 "${CLAUDE_PLUGIN_ROOT}/scripts/md_to_jira_html.py" < body.md

Why: the Atlassian MCP's markdown converter stores a task list as real
checkboxes only when every item is plain text; a link or code span in any
item turns the list into bullets with literal `[x]` text (#191). Jira's
HTML input has an explicit task-list shape that always works.

Covers the Markdown the plugin's templates use. Anything it does not
recognise is escaped and kept as text, never dropped. Raw HTML in the
input is escaped; `<!-- ... -->` comments are dropped (ADF has no comment
node).

Exit codes:
  0 -- success
  2 -- usage error
"""
from __future__ import annotations

import html
import re

_TOKEN = re.compile(r"\x00(\d+)\x00")
_COMMENT = re.compile(r"<!--.*?-->", re.S)
_CODE_SPAN = re.compile(r"(`+)(.+?)(?<!`)\1(?!`)", re.S)
_BACKSLASH = re.compile(r"\\([!-/:-@\[-`{-~])")
_LINK = re.compile(r"\[([^\]]*)\]\(([^)\s]+)\)")
_AUTOLINK = re.compile(r"<(https?://[^>\s]+)>")
_BARE_URL = re.compile(r"(?<![\w\"'(=])https?://[^\s<>()\x00]+")
_HARD_BREAK = re.compile(r"(?: {2,}|\\)\n")
_EMPHASIS = (
    (re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*"), r"<strong>\1</strong>"),
    (re.compile(r"(?<!\w)__(?=\S)(.+?)(?<=\S)__(?!\w)"), r"<strong>\1</strong>"),
    (re.compile(r"~~(?=\S)(.+?)(?<=\S)~~"), r"<s>\1</s>"),
    (re.compile(r"(?<![*\w])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![*\w])"), r"<em>\1</em>"),
    (re.compile(r"(?<!\w)_(?=[^\s_])(.+?)(?<=[^\s_])_(?!\w)"), r"<em>\1</em>"),
)


def _href(url: str) -> str:
    return html.escape(url, quote=True)


def _link(url: str, text_html: str) -> str:
    return f'<a href="{_href(url)}">{text_html}</a>'


def _format(text: str) -> str:
    """Escape and apply emphasis; placeholder tokens pass through untouched."""
    out = html.escape(text, quote=False)
    for pattern, repl in _EMPHASIS:
        out = pattern.sub(repl, out)
    return _HARD_BREAK.sub("<br>\n", out)


def render_inline(text: str) -> str:
    """Render one block's inline Markdown as HTML."""
    slots: list[str] = []

    def keep(fragment: str) -> str:
        slots.append(fragment)
        return f"\x00{len(slots) - 1}\x00"

    text = _COMMENT.sub("", text)
    text = _CODE_SPAN.sub(
        lambda m: keep(f"<code>{html.escape(m[2].strip(' ') or m[2], quote=False)}</code>"),
        text,
    )
    text = _BACKSLASH.sub(lambda m: keep(html.escape(m[1], quote=False)), text)
    text = _LINK.sub(lambda m: keep(_link(m[2], _format(m[1]))), text)
    text = _AUTOLINK.sub(lambda m: keep(_link(m[1], html.escape(m[1], quote=False))), text)

    def bare(m: re.Match[str]) -> str:
        url = m[0]
        trail = ""
        while url and url[-1] in ".,;:!?":
            url, trail = url[:-1], url[-1] + trail
        return keep(_link(url, html.escape(url, quote=False))) + trail

    text = _BARE_URL.sub(bare, text)
    out = _format(text)
    while _TOKEN.search(out):
        out = _TOKEN.sub(lambda m: slots[int(m[1])], out)
    return out
