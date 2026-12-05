# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicola Palmieri (n1c0p)
import importlib.util
from pathlib import Path

import pytest

from unitdeck import i18n, manual

ROOT = Path(__file__).resolve().parent.parent
ENGLISH = manual.load("en")


def test_every_interface_language_has_a_manual():
    assert set(manual.languages()) == {"en", *i18n.CATALOGUES}


@pytest.mark.parametrize("language", manual.languages())
def test_manual_matches_the_english_one(language):
    text = manual.load(language)
    assert manual.title(text)
    assert len(manual.sections(text)) == len(manual.sections(ENGLISH))
    images = [name for _alt, name in manual.IMAGE.findall(text)]
    assert images == [name for _alt, name in manual.IMAGE.findall(ENGLISH)]
    for name in images:
        assert (manual.image_dir(language) / name).is_file(), name


def test_unknown_language_falls_back_to_english():
    assert manual.load("xx") == ENGLISH
    assert manual.image_dir("xx") == manual.image_dir("en")


def test_sections_and_text_only_version():
    headings = [heading for heading, _body in manual.sections(ENGLISH)]
    assert headings[0] == "UnitDeck manual"
    assert "Terminal interface" in headings
    assert all(body for _heading, body in manual.sections(ENGLISH))
    plain = manual.without_images(ENGLISH)
    assert "![" not in plain and "## The service list" in plain


def test_site_page_has_every_language_and_image(tmp_path):
    spec = importlib.util.spec_from_file_location("build_manual", ROOT / "site/build_manual.py")
    build_manual = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(build_manual)
    page = build_manual.build(tmp_path).read_text()
    for language in manual.languages():
        assert f'<div class="manual" lang-block="{language}">' in page
        assert f'id="{language}-1"' in page and f'href="#{language}-1"' in page
        for _alt, name in manual.IMAGE.findall(manual.load(language)):
            assert f'src="manual/{language}/{name}"' in page
            assert (tmp_path / "manual" / language / name).is_file()
    assert "<table>" in page and 'href="./"' in page
