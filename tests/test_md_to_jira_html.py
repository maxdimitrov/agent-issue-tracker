"""Executable spec for scripts/md_to_jira_html.py.

The Jira backend writes bodies that contain task lists as HTML (#191),
because the Atlassian MCP's markdown converter only makes a real checkbox
list when every item is plain text. These tests pin the conversion.
"""
import re
import subprocess
import sys

import pytest
from md_to_jira_html import convert, render_inline
from shell_helpers import REPO_ROOT


def test_code_span_is_escaped_and_unmarked():
    assert render_inline("use `a<b> **x**`") == "use <code>a&lt;b&gt; **x**</code>"


def test_link_and_autolink():
    assert (
        render_inline("[#2901](https://github.com/o/r/pull/2901)")
        == '<a href="https://github.com/o/r/pull/2901">#2901</a>'
    )
    assert render_inline("<https://a.b/c>") == '<a href="https://a.b/c">https://a.b/c</a>'


def test_link_href_with_query_specials():
    assert (
        render_inline("[a](https://x?a=1&b_c=*d*)")
        == '<a href="https://x?a=1&amp;b_c=*d*">a</a>'
    )


def test_emphasis_and_strike():
    assert render_inline("**b** *i* ~~s~~") == "<strong>b</strong> <em>i</em> <s>s</s>"


def test_intraword_underscore_is_literal():
    text = "audit_skills.py and jira.in_progress_transition"
    assert render_inline(text) == text


def test_raw_html_escaped_and_comment_dropped():
    assert render_inline("a <b>x</b> & y<!-- hidden -->") == "a &lt;b&gt;x&lt;/b&gt; &amp; y"


TL = '<ul data-type="task-list">'


def item(checked, body):
    box = '<input type="checkbox" checked>' if checked else '<input type="checkbox">'
    return f'<li data-type="task-item">{box} {body}</li>'


def test_task_item_keeps_link_and_code():
    md = "- [x] MP-6041 — PR [#2901](https://x/2901), fix `TestApiService`\n"
    assert convert(md) == TL + item(
        True,
        'MP-6041 — PR <a href="https://x/2901">#2901</a>, fix <code>TestApiService</code>',
    ) + "</ul>"


def test_checked_follows_marker():
    assert convert("- [ ] a\n- [X] b\n") == TL + item(False, "a") + item(True, "b") + "</ul>"


def test_link_right_after_checkbox():
    assert convert("- [ ] [#12](https://x/12) t\n") == TL + item(
        False, '<a href="https://x/12">#12</a> t'
    ) + "</ul>"


def test_star_plus_and_escaped_markers_are_tasks():
    assert convert("* [x] a\n+ [ ] b\n* \\[x\\] c\n") == (
        TL + item(True, "a") + item(False, "b") + item(True, "c") + "</ul>"
    )


def test_mixed_list_splits_into_runs():
    assert convert("- [ ] a\n- plain\n- [x] b\n") == (
        TL + item(False, "a") + "</ul><ul><li>plain</li></ul>" + TL + item(True, "b") + "</ul>"
    )


def test_nested_task_list_goes_after_parent_item():
    assert convert("- [ ] parent\n  - [x] child\n") == (
        TL + item(False, "parent") + TL + item(True, "child") + "</ul></ul>"
    )


def test_bullets_ordered_and_paragraphs():
    assert convert("para one\nline two\n\n3. a\n4. b\n\n- x\n  - y\n") == (
        "<p>para one\nline two</p>"
        '<ol start="3"><li>a</li><li>b</li></ol>'
        "<ul><li>x<ul><li>y</li></ul></li></ul>"
    )


def test_headings_and_hash_ref_paragraph():
    assert convert("## Status block\n\n#191 is related\n") == (
        "<h2>Status block</h2><p>#191 is related</p>"
    )


def test_code_fence_untouched():
    md = "```bash\n- [x] not a task <b>\n```\n"
    assert convert(md) == (
        '<pre><code class="language-bash">- [x] not a task &lt;b&gt;\n</code></pre>'
    )


def test_table():
    md = "| a | b |\n|---|---|\n| `x` | [l](https://u) |\n"
    assert convert(md) == (
        "<table><tr><th>a</th><th>b</th></tr>"
        '<tr><td><code>x</code></td><td><a href="https://u">l</a></td></tr></table>'
    )


def test_blockquote_and_hr():
    assert convert("> note **x**\n\n---\n") == (
        "<blockquote><p>note <strong>x</strong></p></blockquote><hr>"
    )


def test_crlf_same_as_lf():
    md = "## H\n\n- [x] a `b`\n"
    assert convert(md.replace("\n", "\r\n")) == convert(md)


def test_block_comment_dropped():
    assert convert("<!-- marker -->\n\ntext\n") == "<p>text</p>"


def test_cli_round_trip():
    out = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "md_to_jira_html.py")],
        input="- [ ] a\n",
        capture_output=True,
        text=True,
        check=True,
    ).stdout
    assert out.strip() == convert("- [ ] a\n")


def test_cli_rejects_unknown_args():
    r = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "md_to_jira_html.py"), "--nope"],
        input="", capture_output=True, text=True,
    )
    assert r.returncode == 2


TASK_LINE = re.compile(r"^\s*[*+-] \\?\[[ xX]\\?\] ", re.M)
BODIES = sorted((REPO_ROOT / "templates").glob("*.md")) + sorted(
    (REPO_ROOT / "tests" / "fixtures" / "drift").glob("*.md")
)


@pytest.mark.parametrize("path", BODIES, ids=lambda p: p.name)
def test_smoke_real_bodies(path):
    md = path.read_text()
    out = convert(md)
    outside_fences = re.sub(r"^```.*?^```", "", md, flags=re.M | re.S)
    assert out.count('data-type="task-item"') == len(TASK_LINE.findall(outside_fences))


def test_comment_inside_code_span_is_kept():
    assert render_inline("marker `<!-- work-issue:finish -->`") == (
        "marker <code>&lt;!-- work-issue:finish --&gt;</code>"
    )


def test_emphasis_across_line_break():
    assert render_inline("**a sub-issue is\nfeature-shaped** and *c\nd*") == (
        "<strong>a sub-issue is\nfeature-shaped</strong> and <em>c\nd</em>"
    )


def test_block_under_task_item_closes_and_reopens_list():
    assert convert("- [ ] task\n\n  second para\n- [x] next\n") == (
        TL + item(False, "task") + "</ul><p>second para</p>" + TL + item(True, "next") + "</ul>"
    )


def test_plain_sublist_under_last_task_item_follows_the_list():
    assert convert("- [ ] t\n  - b\n") == TL + item(False, "t") + "</ul><ul><li>b</li></ul>"
