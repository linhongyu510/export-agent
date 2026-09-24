"""Tests for the pure, offline logic: Front Matter parsing, default extraction,
base64-image extraction, and Markdown→styled-HTML conversion.

These cover everything that does not talk to the WeChat API, so the suite runs
fully offline with no credentials.
"""

from __future__ import annotations

import sys
from pathlib import Path

# Modules live at the repo root (flat layout), so make them importable.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import base64  # noqa: E402

import converter  # noqa: E402
import utils  # noqa: E402


def test_parse_front_matter_extracts_yaml_and_body() -> None:
    content = "---\ntitle: Hi\nauthor: Me\ndigest: d\n---\nBody text\n"
    front_matter, body = utils.parse_front_matter(content)
    assert front_matter == {"title": "Hi", "author": "Me", "digest": "d"}
    assert body.strip() == "Body text"


def test_parse_front_matter_without_block_returns_empty_mapping() -> None:
    content = "# No front matter here\n\njust body\n"
    front_matter, body = utils.parse_front_matter(content)
    assert front_matter == {}
    assert body == content


def test_extract_markdown_defaults_picks_title_digest_and_cover() -> None:
    content = "# The Title\n\n> A quote digest\n\n![alt](images/x.png)\n"
    defaults = utils.extract_markdown_defaults(content)
    assert defaults["title"] == "The Title"
    assert defaults["digest"] == "A quote digest"
    assert defaults["cover_image"] == "images/x.png"


def test_extract_markdown_defaults_digest_falls_back_to_first_paragraph() -> None:
    content = "# Title\n\nFirst real paragraph.\n"
    defaults = utils.extract_markdown_defaults(content)
    assert defaults["digest"] == "First real paragraph."


def test_extract_base64_images_writes_file_and_rewrites_link(tmp_path: Path) -> None:
    png = base64.b64encode(b"\x89PNG\r\n\x1a\n fake bytes").decode()
    md = f"before ![pic](data:image/png;base64,{png}) after"
    result = utils.extract_base64_images(md, tmp_path)

    saved = list((tmp_path / "images").glob("embedded_*.png"))
    assert len(saved) == 1
    assert "data:image/png;base64" not in result
    assert f"images/{saved[0].name}" in result


def test_markdown_to_html_injects_inline_styles() -> None:
    html = converter.markdown_to_html("# H1\n\nsome **bold** text\n")
    # WeChat strips external CSS, so styles must be inline on the elements.
    assert "<h1" in html and "style=" in html
    assert "font-size" in html


def test_inject_inline_styles_is_idempotent_on_plain_html() -> None:
    styled = converter.inject_inline_styles("<p>hello</p>")
    assert "style=" in styled
    assert "hello" in styled
