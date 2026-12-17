from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QGuiApplication, QPainter
from PySide6.QtWidgets import (
    QAbstractButton,
    QFrame,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPlainTextEdit,
    QPushButton,
    QVBoxLayout,
    QWidget,
)

from dictation_app.settings import load_settings, save_settings

BACKGROUND = "#19191D"
RAISED = "#212126"
SUNK = "#131316"
LINE = "#2E2E34"
BORDER = "#47474B"
TEXT = "#F6F4EF"
SUB = "#C4C3CA"
MUTED = "#8E8D96"
ACCENT = "#FF8066"
ACCENT_INK = "#2B130D"

STYLE = f"""
QWidget#settings {{ background: {BACKGROUND}; }}
QLabel {{ color: {TEXT}; font-family: Bahnschrift; font-size: 13px; }}
QLabel[role="title"] {{ font-size: 14px; font-weight: 600; }}
QLabel[role="hint"] {{ color: {MUTED}; font-size: 12px; }}
QLabel[role="key"] {{
    font-family: "Cascadia Mono"; font-size: 12px; background: {RAISED};
    border: 1px solid {BORDER}; border-bottom-width: 2px; border-radius: 3px; padding: 3px 8px;
}}
QLabel[role="plus"] {{ color: {MUTED}; font-size: 11px; }}
QLabel[role="capture"] {{
    color: {ACCENT}; border: 1px dashed {ACCENT}; border-radius: 6px;
    padding: 7px 10px; background: rgba(255, 128, 102, 15);
}}
QLineEdit, QPlainTextEdit {{
    background: {SUNK}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 6px;
    padding: 7px 9px; font-family: Bahnschrift; font-size: 13px;
    selection-background-color: {ACCENT}; selection-color: {ACCENT_INK};
}}
QLineEdit[echoMode="2"] {{ font-family: "Cascadia Mono"; letter-spacing: 1px; }}
QLineEdit:focus, QPlainTextEdit:focus {{ border-color: {ACCENT}; }}
QPushButton {{
    background: {RAISED}; color: {TEXT}; border: 1px solid {BORDER}; border-radius: 6px;
    padding: 7px 14px; font-family: Bahnschrift; font-size: 13px;
}}
QPushButton:hover {{ border-color: {MUTED}; }}
QPushButton#primary {{ background: {ACCENT}; border-color: {ACCENT}; color: {ACCENT_INK}; font-weight: 600; }}
QPushButton#primary:hover {{ background: #FF9580; }}
QFrame#line {{ background: {LINE}; }}
"""

MODIFIERS = [
    (Qt.ControlModifier, "<ctrl>"),
    (Qt.AltModifier, "<alt>"),
    (Qt.ShiftModifier, "<shift>"),
    (Qt.MetaModifier, "<cmd>"),
]
KEY_NAMES = {"<ctrl>": "Ctrl", "<alt>": "Alt", "<shift>": "Shift", "<cmd>": "Win", "<space>": "Space"}


def shortcut_from_key(key: int, modifiers) -> str | None:
    if Qt.Key_A <= key <= Qt.Key_Z or Qt.Key_0 <= key <= Qt.Key_9:
        name = chr(key).lower()
    elif key == Qt.Key_Space:
        name = "<space>"
    elif Qt.Key_F1 <= key <= Qt.Key_F12:
        name = f"<f{key - Qt.Key_F1 + 1}>"
    else:
        return None

    parts = [code for flag, code in MODIFIERS if modifiers & flag]
    if not {"<ctrl>", "<alt>", "<cmd>"} & set(parts):
        return None
    return "+".join(parts + [name])


def shortcut_labels(shortcut: str) -> list[str]:
    return [KEY_NAMES.get(part, part.strip("<>").upper()) for part in shortcut.split("+")]


def label(text: str, role: str) -> QLabel:
    widget = QLabel(text)
    widget.setProperty("role", role)
    return widget


class Toggle(QAbstractButton):
    def __init__(self, checked: bool):
        super().__init__()
        self.setCheckable(True)
        self.setChecked(checked)
        self.setCursor(Qt.PointingHandCursor)
        self.setFixedSize(36, 20)

    def paintEvent(self, event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(Qt.NoPen)
            painter.setBrush(QColor(ACCENT if self.isChecked() else BORDER))
            painter.drawRoundedRect(QRectF(0, 0, 36, 20), 10, 10)
            painter.setBrush(QColor(ACCENT_INK if self.isChecked() else SUB))
            painter.drawEllipse(QRectF(19 if self.isChecked() else 3, 3, 14, 14))


class SettingsWindow(QWidget):
    saved = Signal(object)

    def __init__(self):
        super().__init__()
        QGuiApplication.styleHints().setColorScheme(Qt.ColorScheme.Dark)
        self.setObjectName("settings")
        self.setAttribute(Qt.WA_StyledBackground)
        self.setWindowTitle("Dictation settings")
        self.setFixedWidth(420)

        settings = load_settings()
        self._shortcut = settings["shortcut"]
        self._capturing = False

        self.api_key = QLineEdit(settings["api_key"])
        self.api_key.setEchoMode(QLineEdit.Password)
        self.show_key = QPushButton("Show")
        self.show_key.clicked.connect(self._toggle_key)
        key_row = QHBoxLayout()
        key_row.addWidget(self.api_key)
        key_row.addWidget(self.show_key)

        self.keycaps = QWidget()
        self.keycaps_layout = QHBoxLayout(self.keycaps)
        self.keycaps_layout.setContentsMargins(0, 0, 0, 0)
        self.keycaps_layout.setSpacing(5)
        self.capture = label("Press your new shortcut   (Esc cancels)", "capture")
        self.capture.hide()
        self.change = QPushButton("Change")
        self.change.clicked.connect(self._toggle_capture)
        shortcut_row = QHBoxLayout()
        shortcut_row.addWidget(self.keycaps, 1)
        shortcut_row.addWidget(self.capture, 1)
        shortcut_row.addWidget(self.change)
        self._show_keycaps()

        self.cleanup = Toggle(settings["cleanup"])
        cleanup_text = QVBoxLayout()
        cleanup_text.setSpacing(4)
        cleanup_text.addWidget(label("Clean up text", "title"))
        cleanup_hint = label("Removes filler words and fixes grammar. Off pastes exactly what you said.", "hint")
        cleanup_hint.setWordWrap(True)
        cleanup_text.addWidget(cleanup_hint)
        cleanup_row = QHBoxLayout()
        cleanup_row.addLayout(cleanup_text, 1)
        cleanup_row.addWidget(self.cleanup, 0, Qt.AlignTop)

        self.instructions = QPlainTextEdit(settings["extra_instructions"])
        self.instructions.setPlaceholderText("For example: use British spelling.")
        self.instructions.setFixedHeight(72)

        body = QVBoxLayout()
        body.setContentsMargins(18, 18, 18, 8)
        body.setSpacing(18)
        body.addLayout(self._field("Mistral API key", key_row, "Stored on this PC only."))
        body.addLayout(self._field("Shortcut", shortcut_row))
        body.addLayout(cleanup_row)
        body.addLayout(self._field("Extra instructions", self.instructions,
                                   "Added after the built-in rules. It can't switch them off."))

        line = QFrame()
        line.setObjectName("line")
        line.setFixedHeight(1)

        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.close)
        save = QPushButton("Save")
        save.setObjectName("primary")
        save.setDefault(True)
        save.clicked.connect(self._save)
        footer = QHBoxLayout()
        footer.setContentsMargins(18, 12, 18, 16)
        footer.setSpacing(8)
        footer.addStretch()
        footer.addWidget(cancel)
        footer.addWidget(save)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        layout.addLayout(body)
        layout.addWidget(line)
        layout.addLayout(footer)

        self.setStyleSheet(STYLE)

    def _field(self, title: str, content, hint: str | None = None) -> QVBoxLayout:
        field = QVBoxLayout()
        field.setSpacing(7)
        field.addWidget(label(title, "title"))
        if isinstance(content, QWidget):
            field.addWidget(content)
        else:
            field.addLayout(content)
        if hint:
            field.addWidget(label(hint, "hint"))
        return field

    def _toggle_key(self):
        hidden = self.api_key.echoMode() == QLineEdit.Password
        self.api_key.setEchoMode(QLineEdit.Normal if hidden else QLineEdit.Password)
        self.show_key.setText("Hide" if hidden else "Show")
        self.api_key.style().polish(self.api_key)

    def _show_keycaps(self):
        while self.keycaps_layout.count():
            widget = self.keycaps_layout.takeAt(0).widget()
            if widget:
                widget.deleteLater()
        for index, name in enumerate(shortcut_labels(self._shortcut)):
            if index:
                self.keycaps_layout.addWidget(label("+", "plus"))
            self.keycaps_layout.addWidget(label(name, "key"))
        self.keycaps_layout.addStretch()

    def _toggle_capture(self):
        if self._capturing:
            self._stop_capture()
        else:
            self._capturing = True
            self.keycaps.hide()
            self.capture.show()
            self.change.setText("Cancel")
            self.grabKeyboard()

    def _stop_capture(self):
        self._capturing = False
        self.releaseKeyboard()
        self.capture.hide()
        self.keycaps.show()
        self.change.setText("Change")
        self._show_keycaps()

    def keyPressEvent(self, event):
        if not self._capturing:
            super().keyPressEvent(event)
            return
        if event.key() == Qt.Key_Escape:
            self._stop_capture()
            return
        shortcut = shortcut_from_key(event.key(), event.modifiers())
        if shortcut:
            self._shortcut = shortcut
            self._stop_capture()

    def _save(self):
        settings = {
            "api_key": self.api_key.text().strip(),
            "shortcut": self._shortcut,
            "cleanup": self.cleanup.isChecked(),
            "extra_instructions": self.instructions.toPlainText().strip(),
        }
        save_settings(settings)
        self.saved.emit(settings)
        self.close()

    def closeEvent(self, event):
        if self._capturing:
            self._stop_capture()
        super().closeEvent(event)
