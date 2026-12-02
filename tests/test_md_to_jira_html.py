"""Executable spec for scripts/md_to_jira_html.py.

The Jira backend writes bodies that contain task lists as HTML (#191),
because the Atlassian MCP's markdown converter only makes a real checkbox
list when every item is plain text. These tests pin the conversion.
"""
from md_to_jira_html import render_inline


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
