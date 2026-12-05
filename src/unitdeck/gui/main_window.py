# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicola Palmieri (n1c0p)

from __future__ import annotations

from PyQt6.QtCore import QCoreApplication, QLibraryInfo, QSettings, QTimer, QTranslator
from PyQt6.QtGui import QActionGroup
from PyQt6.QtWidgets import QMainWindow, QMenuBar, QMessageBox, QTabWidget

from unitdeck.backend.qt_runtime import QtRuntime
from unitdeck.backend.systemd import SystemBackend, UserBackend
from unitdeck.gui.manual_dialog import ManualDialog
from unitdeck.gui.unit_tab import UnitTab
from unitdeck.gui.update_dialog import UpdateDialog
from unitdeck.i18n import language, set_language, tr
from unitdeck.updater import REPOSITORY, Release, Updater, is_dev_version

STARTUP_CHECK_DELAY_MS = 3000


def apply_qt_translation(translator: QTranslator) -> None:
    """Qt's own strings (wizard and message box buttons) follow the language of the catalogue."""
    app = QCoreApplication.instance()
    app.removeTranslator(translator)
    folder = QLibraryInfo.path(QLibraryInfo.LibraryPath.TranslationsPath)
    if language() != "en" and translator.load(f"qtbase_{language()}", folder):
        app.installTranslator(translator)


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("UnitDeck")
        self.resize(1150, 650)
        self._settings = QSettings()
        set_language(self._settings.value("language", "system"))
        self._qt_translator = QTranslator(self)
        apply_qt_translation(self._qt_translator)
        self._runtime = QtRuntime(self)
        self._backends: list[SystemBackend | UserBackend] = []
        self._updater = Updater(self)
        self._updater.available.connect(self._on_update_available)
        self._updater.up_to_date.connect(self._on_up_to_date)
        self._updater.check_failed.connect(self._on_check_failed)
        self._manual_check = False
        self._build()
        geometry = self._settings.value("geometry")
        if geometry is not None:
            self.restoreGeometry(geometry)
        if self.check_at_startup() and not is_dev_version(self._updater.installed):
            QTimer.singleShot(STARTUP_CHECK_DELAY_MS, self._updater.check)

    def check_at_startup(self) -> bool:
        return self._settings.value("check_updates", True, type=bool)

    # ---- construction (repeated after a language change) ----------------------------------

    def _build(self) -> None:
        for backend in self._backends:  # the previous content goes away with its listeners
            backend.close()
        self._backends = []
        tabs = QTabWidget()
        for backend_class, title in (
            (SystemBackend, "System services"),
            (UserBackend, "User services"),
        ):
            backend = backend_class(self._runtime)
            self._backends.append(backend)
            tab = UnitTab(backend, tabs)
            tabs.addTab(tab, tr(title))
            tab.message.connect(self.statusBar().showMessage)
        self.setCentralWidget(tabs)  # deletes the previous content
        self.setMenuBar(self._menu_bar())
        self.statusBar().showMessage(tr("Ready"))

    def _menu_bar(self) -> QMenuBar:
        bar = QMenuBar()
        settings = bar.addMenu(tr("Settings"))
        language = settings.addMenu(tr("Language"))
        group = QActionGroup(language)
        current = self._settings.value("language", "system")
        for label, code in ((tr("System"), "system"), ("English", "en"), ("Italiano", "it")):
            action = language.addAction(label)
            action.setCheckable(True)
            action.setChecked(code == current)
            action.setData(code)
            group.addAction(action)
        group.triggered.connect(lambda action: self._change_language(action.data()))
        updates = settings.addAction(tr("Check for updates at startup"))
        updates.setCheckable(True)
        updates.setChecked(self.check_at_startup())
        updates.toggled.connect(lambda on: self._settings.setValue("check_updates", on))

        info = bar.addMenu(tr("Info"))
        info.addAction(tr("Manual"), "F1", self._manual)
        info.addSeparator()
        info.addAction(tr("Check for updates…"), self._check_updates)
        info.addSeparator()
        info.addAction(tr("About UnitDeck…"), self._about)
        info.addAction(tr("About Qt…"), lambda: QMessageBox.aboutQt(self))
        return bar

    def _change_language(self, code: str) -> None:
        self._settings.setValue("language", code)
        set_language(code)
        apply_qt_translation(self._qt_translator)
        QTimer.singleShot(0, self._build)  # not from inside the menu's own signal

    def closeEvent(self, event) -> None:
        self._settings.setValue("geometry", self.saveGeometry())
        super().closeEvent(event)

    # ---- info menu --------------------------------------------------------------------------

    def _manual(self) -> None:
        ManualDialog(self).show()  # not modal: it stays open next to the list

    def _about(self) -> None:
        url = f"https://github.com/{REPOSITORY}"
        QMessageBox.about(
            self,
            tr("About UnitDeck"),
            f"<h3>UnitDeck</h3>"
            f"<p>{tr('Version {version}').format(version=self._updater.installed)}</p>"
            f"<p>{tr('A desktop application to manage systemd system and user services.')}</p>"
            f"<p>{tr('Licensed under the GNU GPL, version 3 or later.')}</p>"
            f'<p><a href="{url}">{url}</a></p>'
            "<p>Copyright © 2026 Nicola Palmieri (n1c0p)</p>",
        )

    def _check_updates(self) -> None:
        self._manual_check = True
        self.statusBar().showMessage(tr("Checking for updates…"))
        self._updater.check()

    def _on_update_available(self, release: Release) -> None:
        self._manual_check = False
        self.statusBar().showMessage(tr("Update available"))
        UpdateDialog(self._updater, release, self).show()

    def _on_up_to_date(self, _latest: str) -> None:
        message = tr("UnitDeck is up to date ({version}).").format(version=self._updater.installed)
        self.statusBar().showMessage(message)
        if self._manual_check:
            QMessageBox.information(self, "UnitDeck", message)
        self._manual_check = False

    def _on_check_failed(self, error: str) -> None:
        message = tr("Update check failed: {error}").format(error=error)
        self.statusBar().showMessage(message)
        if self._manual_check:
            QMessageBox.warning(self, "UnitDeck", message)
        self._manual_check = False
