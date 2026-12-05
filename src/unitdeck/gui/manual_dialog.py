# SPDX-License-Identifier: GPL-3.0-or-later
# SPDX-FileCopyrightText: 2026 Nicola Palmieri (n1c0p)
"""The user manual: the sections on the left, text and screenshots on the right."""

from __future__ import annotations

from PyQt6.QtCore import Qt, QUrl
from PyQt6.QtGui import QImage, QTextDocument
from PyQt6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QListWidget,
    QSplitter,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
)

from unitdeck import manual
from unitdeck.i18n import language, tr


class _Page(QTextBrowser):
    """Markdown with the screenshots scaled down, smoothly, to the width of the view."""

    def __init__(self, image_dir: str, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._image_dir = image_dir
        self._markdown = ""
        self._width = 0
        self._rendering = False
        self.setOpenExternalLinks(True)

    def show_markdown(self, text: str) -> None:
        self._markdown = text
        self._render()

    def resizeEvent(self, event) -> None:
        super().resizeEvent(event)
        if self.viewport().width() != self._width:
            self._render()

    def loadResource(self, kind: int, url: QUrl):
        if kind != QTextDocument.ResourceType.ImageResource:
            return super().loadResource(kind, url)
        image = QImage(f"{self._image_dir}/{url.fileName()}")
        room = max(200, self._width - 2 * int(self.document().documentMargin()) - 24)
        ratio = self.devicePixelRatioF()
        if image.width() > room * ratio:
            image = image.scaledToWidth(
                int(room * ratio), Qt.TransformationMode.SmoothTransformation
            )
        image.setDevicePixelRatio(ratio)
        return image

    def _render(self) -> None:
        if self._rendering:  # a scroll bar appearing resizes the view while the text is set
            return
        self._rendering = True
        try:
            self._width = self.viewport().width()
            position = self.verticalScrollBar().value()
            self.document().clear()  # drops the images cached at the previous width
            self.document().setMarkdown(self._markdown)
            self.verticalScrollBar().setValue(position)
        finally:
            self._rendering = False


class ManualDialog(QDialog):
    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        text = manual.load(language())
        self._sections = manual.sections(text)
        self.setWindowTitle(manual.title(text))
        self.resize(1050, 700)

        self._list = QListWidget()
        self._list.addItems([heading for heading, _body in self._sections])
        self._page = _Page(str(manual.image_dir(language())))
        splitter = QSplitter(Qt.Orientation.Horizontal)
        splitter.addWidget(self._list)
        splitter.addWidget(self._page)
        splitter.setStretchFactor(1, 1)
        splitter.setSizes([240, 810])
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Close)
        buttons.button(QDialogButtonBox.StandardButton.Close).setText(tr("Close"))
        buttons.rejected.connect(self.close)

        layout = QVBoxLayout(self)
        layout.addWidget(splitter, 1)
        layout.addWidget(buttons)
        self._list.currentRowChanged.connect(self._show)
        self._list.setCurrentRow(0)

    def _show(self, row: int) -> None:
        heading, body = self._sections[row]
        self._page.show_markdown(f"## {heading}\n\n{body}\n")
        self._page.verticalScrollBar().setValue(0)
