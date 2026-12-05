# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicola Palmieri (n1c0p)
"""Build the manual page of the site from the manuals shipped in the package:

    python site/build_manual.py OUT_DIR

writes OUT_DIR/manual.html, every language in its own block, and copies the screenshots to
OUT_DIR/manual/<lang>/. Style, header and language switch are taken from site/index.html, so
the two pages cannot drift apart. Needs markdown-it-py (installed with the ``tui`` extra).
"""

from __future__ import annotations

import html
import re
import shutil
import sys
from pathlib import Path

from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parent.parent
MANUAL = ROOT / "src" / "unitdeck" / "manual"
DESCRIPTION = (
    "How to use UnitDeck: the service list, actions, editing with drop-ins, new services, "
    "logs, the terminal interface."
)
EXTRA_STYLE = """
.manual { grid-template-columns: 230px minmax(0, 1fr); gap: 32px; align-items: start; }
.manual nav { position: sticky; top: 16px; font-size: 15px; }
.manual nav a { display: block; padding: 4px 0; color: var(--muted); text-decoration: none; }
.manual nav a:hover { color: var(--accent); }
.manual article h1 { margin-top: 0; }
.manual article h2 { padding-top: 16px; border-top: 1px solid var(--line); }
.manual article img { display: block; max-width: 100%; height: auto; margin: 16px 0;
  border: 1px solid var(--line); border-radius: 10px; }
.manual table { border-collapse: collapse; margin: 12px 0; font-size: 15px; }
.manual th, .manual td { border: 1px solid var(--line); padding: 6px 10px; text-align: left;
  vertical-align: top; }
.manual th { background: var(--card); }
.manual li { margin: 4px 0; }
.manual code { background: var(--code-bg); padding: 1px 5px; border-radius: 4px; font-size: 90%; }
.manual pre code { background: none; padding: 0; }
.back { color: var(--muted); font-size: 15px; }
@media (max-width: 760px) {
  .manual { grid-template-columns: 1fr; }
  .manual nav { position: static; }
}
"""


def render(language: str, text: str) -> tuple[str, str]:
    """``(table of contents, article)`` as HTML, headings numbered ``<language>-<n>``."""
    md = MarkdownIt("commonmark").enable("table")
    tokens = md.parse(text)
    contents = []
    for i, token in enumerate(tokens):
        if token.type == "heading_open" and token.tag == "h2":
            anchor = f"{language}-{len(contents) + 1}"
            token.attrSet("id", anchor)
            contents.append(f'<a href="#{anchor}">{html.escape(tokens[i + 1].content)}</a>')
        for child in token.children or []:
            if child.type == "image":
                child.attrSet("src", f"manual/{language}/{child.attrGet('src')}")
                child.attrSet("loading", "lazy")
    return "\n".join(contents), md.renderer.render(tokens, md.options, {})


def build(out: Path) -> Path:
    index = (ROOT / "site" / "index.html").read_text(encoding="utf-8")
    style = re.search(r"<style>(.*?)</style>", index, re.S).group(1)
    header = re.search(r"<header>.*?</header>", index, re.S).group(0)
    link = '<a class="brand" href="./" style="color: inherit; text-decoration: none">'
    header = header.replace('<div class="brand">', link, 1)
    header = header.replace("UnitDeck</div>", "UnitDeck</a>", 1)
    script = re.findall(r"<script>.*?</script>", index, re.S)[-1]
    blocks, languages = [], []
    for path in sorted(MANUAL.glob("manual.*.md")):
        language = path.name.split(".")[1]
        languages.append(language)
        contents, article = render(language, path.read_text(encoding="utf-8"))
        blocks.append(
            f'<div class="manual" lang-block="{language}">\n<nav>{contents}</nav>\n'
            f"<article>{article}</article>\n</div>"
        )
        images = out / "manual" / language
        images.mkdir(parents=True, exist_ok=True)
        for image in (MANUAL / "img" / language).glob("*.png"):
            shutil.copy2(image, images / image.name)
    shown = "".join(  # the index shows a language block as "block": the manual's is a grid
        f'html[data-lang="{language}"] div.manual[lang-block="{language}"] {{ display: grid; }}\n'
        for language in languages
    )
    page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>UnitDeck manual</title>
<meta name="description" content="{DESCRIPTION}">
<link rel="icon" href="icon.svg" type="image/svg+xml">
<style>{style}{EXTRA_STYLE}{shown}</style>
</head>
<body>
<main>
{header}
{chr(10).join(blocks)}
<footer><a class="back" href="./">UnitDeck</a></footer>
</main>
{script}
</body>
</html>
"""
    target = out / "manual.html"
    target.write_text(page, encoding="utf-8")
    return target


if __name__ == "__main__":
    print(build(Path(sys.argv[1])))
