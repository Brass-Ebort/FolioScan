"""Interactive spotlight tutorial overlay for FolioScan desktop."""
from PySide6.QtCore import Qt, QEvent, QRect, QRectF
from PySide6.QtGui import QColor, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QVBoxLayout, QWidget
import i18n


class TutorialOverlay(QWidget):
    """Non-intrusive step-by-step coach-mark overlay highlighting key controls."""

    def __init__(self, parent, steps, dark=False, on_finish=None):
        super().__init__(parent)
        self._steps = [step for step in steps if step[0] is not None]
        self._index = 0
        self._dark = dark
        self._on_finish = on_finish
        self.setAttribute(Qt.WA_NoSystemBackground, True)
        self.setFocusPolicy(Qt.StrongFocus)
        parent.installEventFilter(self)

        surface, ink, muted, accent, tonal, border = (
            ("#1B2D44", "#F1F6FC", "#BACCE0", "#8EC5FF", "#365678", "#456584")
            if dark
            else ("#FFFFFF", "#17334F", "#506782", "#2167B1", "#DFEBF8", "#B8CBE0")
        )
        self._accent = QColor(accent)

        self.card = QFrame(self)
        self.card.setObjectName("tutorialCard")
        self.card.setStyleSheet(
            f"QFrame#tutorialCard {{background:{surface};border:1px solid {border};border-radius:16px;}}"
            f"QLabel#tutStep {{color:{muted};font-size:12px;font-weight:600;}}"
            f"QLabel#tutTitle {{color:{ink};font-size:15px;font-weight:700;}}"
            f"QLabel#tutBody {{color:{ink};font-size:13px;}}"
        )
        layout = QVBoxLayout(self.card)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)
        self.step_label = QLabel()
        self.step_label.setObjectName("tutStep")
        self.title_label = QLabel()
        self.title_label.setObjectName("tutTitle")
        self.title_label.setWordWrap(True)
        self.body_label = QLabel()
        self.body_label.setObjectName("tutBody")
        self.body_label.setWordWrap(True)
        layout.addWidget(self.step_label)
        layout.addWidget(self.title_label)
        layout.addWidget(self.body_label)

        buttons = QHBoxLayout()
        buttons.setSpacing(8)
        self.skip_btn = QPushButton(i18n.tr("Saltar"))
        self.skip_btn.clicked.connect(self.finish)
        self.prev_btn = QPushButton(i18n.tr("Anterior"))
        self.prev_btn.clicked.connect(self.previous_step)
        self.next_btn = QPushButton(i18n.tr("Siguiente"))
        self.next_btn.setObjectName("primary")
        self.next_btn.clicked.connect(self.next_step)
        buttons.addWidget(self.skip_btn)
        buttons.addStretch()
        buttons.addWidget(self.prev_btn)
        buttons.addWidget(self.next_btn)
        layout.addLayout(buttons)

        self.setGeometry(parent.rect())
        self._refresh()
        self.show()
        self.raise_()
        self.setFocus()

    def _target_rect(self):
        if not self._steps:
            return QRect()
        widget = self._steps[self._index][0]
        if widget is None or not widget.isVisible():
            return QRect()
        top_left = widget.mapTo(self.parentWidget(), widget.rect().topLeft())
        return QRect(top_left, widget.size()).adjusted(-4, -4, 4, 4)

    def _refresh(self):
        if not self._steps:
            self.finish()
            return
        _, title, body = self._steps[self._index]
        total = len(self._steps)
        self.step_label.setText(f"{self._index + 1} / {total}")
        self.title_label.setText(i18n.tr(title))
        self.body_label.setText(i18n.tr(body))
        self.prev_btn.setVisible(self._index > 0)
        self.next_btn.setText(
            i18n.tr("Finalizar") if self._index == total - 1 else i18n.tr("Siguiente")
        )
        self._position_card()
        self.update()

    def _position_card(self):
        max_w = min(380, max(260, self.width() - 32))
        self.card.setFixedWidth(max_w)
        self.card.adjustSize()
        ch = self.card.sizeHint().height()
        target = self._target_rect()
        if target.isNull():
            x = (self.width() - max_w) // 2
            y = (self.height() - ch) // 2
        else:
            x = max(16, min(target.left(), self.width() - max_w - 16))
            below = target.bottom() + 14
            above = target.top() - ch - 14
            if below + ch <= self.height() - 16:
                y = below
            elif above >= 16:
                y = above
            else:
                y = max(16, min(self.height() - ch - 16, below))
        self.card.setGeometry(x, y, max_w, ch)

    def next_step(self):
        if self._index + 1 < len(self._steps):
            self._index += 1
            self._refresh()
        else:
            self.finish()

    def previous_step(self):
        if self._index > 0:
            self._index -= 1
            self._refresh()

    def finish(self):
        if self.parentWidget() is not None:
            self.parentWidget().removeEventFilter(self)
        callback = self._on_finish
        self._on_finish = None
        self.hide()
        self.deleteLater()
        if callback:
            callback()

    def keyPressEvent(self, event):
        if event.key() == Qt.Key_Escape:
            self.finish()
            event.accept()
            return
        super().keyPressEvent(event)

    def eventFilter(self, obj, event):
        if obj is self.parentWidget() and event.type() == QEvent.Resize:
            self.setGeometry(obj.rect())
            self._position_card()
            self.update()
        return super().eventFilter(obj, event)

    def paintEvent(self, _):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing, True)
        path = QPainterPath()
        path.setFillRule(Qt.OddEvenFill)
        path.addRect(QRectF(self.rect()))
        target = self._target_rect()
        if not target.isNull():
            path.addRoundedRect(QRectF(target), 12, 12)
        painter.fillPath(path, QColor(10, 18, 30, 165))
        if not target.isNull():
            painter.setPen(QPen(self._accent, 2))
            painter.drawRoundedRect(QRectF(target), 12, 12)
        painter.end()
