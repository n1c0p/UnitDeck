# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicola Palmieri (n1c0p)
import ast
import re
from pathlib import Path

import pytest

from unitdeck import i18n
from unitdeck.backend.directives import CATALOG
from unitdeck.gui.actions_delegate import BUTTONS
from unitdeck.messages import ACTION_LABELS, ERROR_LABELS, JOB_RESULTS, SERVICE_RESULTS, readable
from unitdeck.model import COLUMNS, FILTER_LABELS
from unitdeck.newservice import LABELS
from unitdeck.templates import load_templates

SRC = Path(i18n.__file__).parent


@pytest.fixture(autouse=True)
def english():
    i18n.set_language("en")
    yield
    i18n.set_language("en")


def source_strings() -> set[str]:
    """Every literal passed to tr(...) plus the label tables translated at use time."""
    found = set()
    for path in SRC.rglob("*.py"):
        if path.name == "i18n.py":
            continue
        for match in re.finditer(
            r"\btr\(\s*('(?:[^'\\]|\\.)*'|\"(?:[^\"\\]|\\.)*\")", path.read_text()
        ):
            found.add(ast.literal_eval(match.group(1)))
    found.update(COLUMNS)
    found.update(("System services", "User services"))  # tab titles, translated in a loop
    found.update(FILTER_LABELS.values())
    found.update(ACTION_LABELS.values())
    found.update(JOB_RESULTS.values())
    found.update(ERROR_LABELS.values())
    found.update(SERVICE_RESULTS.values())
    found.update(button[3] for button in BUTTONS)
    found.update(LABELS.values())
    found.update(t.name for t in load_templates())
    found.update(d.info for d in CATALOG)
    return found


def test_italian_catalogue_is_complete():
    missing = source_strings() - i18n.IT.keys()
    assert not missing, f"add to IT: {sorted(missing)}"


def test_catalogue_has_no_stale_entries():
    stale = i18n.IT.keys() - source_strings()
    assert not stale, f"unused in IT: {sorted(stale)}"


def test_readable_reasons():
    assert readable("failed") == "the service failed, check its logs"
    assert readable(
        "org.freedesktop.DBus.Error.AccessDenied: Interactive authentication required."
    ) == ("authorization denied")
    assert readable("org.example.Unknown: something odd") == "something odd"
    assert readable("failed (start-limit-hit)").startswith("start requests repeated too quickly")
    assert readable("failed (weird)") == "the service failed, check its logs (weird)"
    i18n.set_language("it")
    assert readable("timeout") == "tempo scaduto"


def test_tr_and_language_switch():
    assert i18n.tr("Start") == "Start"
    i18n.set_language("it")
    assert i18n.language() == "it"
    assert i18n.tr("Start") == "Avvia"
    assert i18n.tr("not in catalogue") == "not in catalogue"
    assert i18n.resolve("en") == "en" and i18n.resolve("system") in ("en", "it")


def test_qt_standard_buttons_follow_the_language():
    from PyQt6.QtCore import QCoreApplication, QTranslator

    from unitdeck.gui.main_window import apply_qt_translation
    from unitdeck.i18n import set_language

    translator = QTranslator()
    set_language("it")
    apply_qt_translation(translator)
    assert QCoreApplication.translate("QWizard", "< &Back") == "< &Precedente"
    set_language("en")
    apply_qt_translation(translator)
    assert QCoreApplication.translate("QWizard", "< &Back") == "< &Back"
