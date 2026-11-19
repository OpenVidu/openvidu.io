"""Python-Markdown extension that restores the linked filename above a code block.

Listed under `markdown_extensions` in mkdocs.yml as `ovweb.mdext`. It replaces
`pygments_fence_title_hook.py`, which Zensical cannot run (it runs no MkDocs hooks).

Pygments 2.20.0 (the CVE-2026-73295 / ReDoS hardening) started HTML-escaping the superfences
`title=` option, which this repository's tutorials use to link a code block's filename to its
GitHub source: `title="<a href='…' target='_blank'>app.js</a>"`. Escaping an arbitrary title is
the right fix, so it stays on; this restores just the one first-party shape our own fences emit.

It runs as a postprocessor, on the page's HTML before Zensical exports the page to Markdown, so
the export gets the link too (`llmstxt_preprocess.py` keeps its own copy of the rule for the
MkDocs-built version branches).

Importable without the rest of the package's dependencies: Zensical imports it by module path,
and the dev image puts `publish-tool/src` on PYTHONPATH rather than installing anything.
"""

from __future__ import annotations

import re

from markdown import Extension
from markdown.postprocessors import Postprocessor

#: The quote is a literal `'` for a top-level fence but `&#x27;` for one nested in a content tab
#: (`pymdownx.tabbed` re-escapes it first), so both are matched.
ESCAPED_FILENAME_LINK = re.compile(
    r"""class="filename">&lt;a href=(?:'|&\#x27;)([^'&]+)(?:'|&\#x27;) """
    r"""target=(?:'|&\#x27;)_blank(?:'|&\#x27;)&gt;([^<]+)&lt;/a&gt;"""
)


def restore_filename_links(html: str) -> str:
    return ESCAPED_FILENAME_LINK.sub(
        r'class="filename"><a href="\1" target="_blank" rel="noopener">\2</a>', html
    )


class _FenceTitles(Postprocessor):
    def run(self, text: str) -> str:
        return restore_filename_links(text)


class FenceTitleExtension(Extension):
    def extendMarkdown(self, md) -> None:
        # Low priority: after raw HTML is put back, so the code blocks are in the text.
        md.postprocessors.register(_FenceTitles(md), "ovweb_fence_titles", 5)


def makeExtension(**kwargs) -> FenceTitleExtension:
    return FenceTitleExtension(**kwargs)
