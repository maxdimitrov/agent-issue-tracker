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
from dataclasses import dataclass, field
from itertools import groupby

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


# --- blocks ---------------------------------------------------------------

_LIST_ITEM = re.compile(r"^( *)([*+-]|\d{1,9}[.)])( +|$)(.*)$")
_TASK = re.compile(r"^\\?\[([ xX])\\?\](?: +|$)(.*)$", re.S)


def _indent(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _interrupts(line: str) -> bool:
    """True when `line` starts a new block (ends a paragraph or lazy text)."""
    return bool(_LIST_ITEM.match(line))


def _next_nonblank(lines: list[str], i: int) -> int | None:
    while i < len(lines):
        if lines[i].strip():
            return i
        i += 1
    return None


@dataclass
class _Item:
    kind: str  # "task" | "bullet" | "ordered"
    number: int
    checked: bool
    text: list[str]
    children: list[str] = field(default_factory=list)


def _split_item_body(first: str, body: list[str]) -> tuple[list[str], list[str]]:
    """Leading text lines stay inline; the rest (nested blocks) render as blocks."""
    text = [first] if first else []
    k = 0
    while k < len(body) and body[k].strip() and not _interrupts(body[k]):
        text.append(body[k].strip())
        k += 1
    return text, body[k:]


def _parse_list(lines: list[str], i: int) -> tuple[str, int]:
    base = _indent(lines[i])
    items: list[_Item] = []
    while i < len(lines):
        m = _LIST_ITEM.match(lines[i])
        if not m or not base <= _indent(lines[i]) <= base + 1:
            break
        indent, marker, gap, rest = m.groups()
        offset = len(indent) + len(marker) + (len(gap) if 0 < len(gap) <= 4 else 1)
        body: list[str] = []
        saw_blank = False
        i += 1
        while i < len(lines):
            line = lines[i]
            if not line.strip():
                j = _next_nonblank(lines, i)
                if j is None or _indent(lines[j]) < offset:
                    break
                body.append("")
                saw_blank = True
                i += 1
            elif _indent(line) >= offset:
                body.append(line[offset:])
                i += 1
            elif not saw_blank and not _interrupts(line):
                body.append(line.strip())  # lazy continuation
                i += 1
            else:
                break
        task = _TASK.match(rest) if marker in "*+-" else None
        if task:
            text, nested = _split_item_body(task[2].strip(), body)
            item = _Item("task", 0, task[1] != " ", text)
        elif marker in "*+-":
            text, nested = _split_item_body(rest.strip(), body)
            item = _Item("bullet", 0, False, text)
        else:
            text, nested = _split_item_body(rest.strip(), body)
            item = _Item("ordered", int(marker[:-1]), False, text)
        item.children = _render_blocks(nested)
        items.append(item)
        j = _next_nonblank(lines, i)
        if j is None or not _LIST_ITEM.match(lines[j]) or not base <= _indent(lines[j]) <= base + 1:
            break
        i = j
    return _render_items(items), i


def _render_items(items: list[_Item]) -> str:
    out: list[str] = []
    for kind, run in groupby(items, key=lambda it: it.kind):
        run = list(run)
        if kind == "task":
            out.append('<ul data-type="task-list">')
            for it in run:
                box = '<input type="checkbox" checked>' if it.checked else '<input type="checkbox">'
                out.append(f'<li data-type="task-item">{box} {render_inline(chr(10).join(it.text))}</li>')
                out.extend(it.children)  # task items hold inline content only
            out.append("</ul>")
        else:
            if kind == "ordered":
                start = run[0].number
                out.append(f'<ol start="{start}">' if start != 1 else "<ol>")
            else:
                out.append("<ul>")
            for it in run:
                out.append(f"<li>{render_inline(chr(10).join(it.text))}{''.join(it.children)}</li>")
            out.append("</ol>" if kind == "ordered" else "</ul>")
    return "".join(out)


def _render_blocks(lines: list[str]) -> list[str]:
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        if not line.strip():
            i += 1
        elif _LIST_ITEM.match(line):
            block, i = _parse_list(lines, i)
            out.append(block)
        else:
            para = [line.lstrip()]
            i += 1
            while i < len(lines) and lines[i].strip() and not _interrupts(lines[i]):
                para.append(lines[i].lstrip())
                i += 1
            out.append(f"<p>{render_inline(chr(10).join(para).rstrip())}</p>")
    return out


def convert(markdown: str) -> str:
    """Convert a whole Markdown body to a Jira HTML fragment."""
    return "".join(_render_blocks(markdown.split("\n")))
