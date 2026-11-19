"""The Markdown extension that restores the linked filename above a code block."""

from __future__ import annotations

import markdown

from ovweb.mdext import restore_filename_links

LINK = "https://github.com/OpenVidu/x/blob/main/app.js#L1-L9"


def test_a_top_level_fence_title_link_is_restored():
    escaped = f"class=\"filename\">&lt;a href='{LINK}' target='_blank'&gt;app.js&lt;/a&gt;"
    assert restore_filename_links(escaped) == (
        f'class="filename"><a href="{LINK}" target="_blank" rel="noopener">app.js</a>'
    )


def test_a_fence_nested_in_a_tab_is_restored_too():
    escaped = (
        f'class="filename">&lt;a href=&#x27;{LINK}&#x27; target=&#x27;_blank&#x27;&gt;'
        "app.js&lt;/a&gt;"
    )
    assert restore_filename_links(escaped) == (
        f'class="filename"><a href="{LINK}" target="_blank" rel="noopener">app.js</a>'
    )


def test_any_other_escaped_title_stays_escaped():
    text = 'class="filename">&lt;script&gt;x&lt;/script&gt;'
    assert restore_filename_links(text) == text


def test_the_extension_runs_on_a_real_fence():
    source = f"```js title=\"<a href='{LINK}' target='_blank'>app.js</a>\"\nlet a = 1;\n```\n"
    html = markdown.markdown(
        source, extensions=["pymdownx.highlight", "pymdownx.superfences", "ovweb.mdext"]
    )
    assert f'<a href="{LINK}" target="_blank" rel="noopener">app.js</a>' in html
