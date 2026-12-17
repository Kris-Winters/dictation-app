"""Run this file to preview the overlay without recording audio."""

import math
import sys
from collections import deque

from PySide6.QtCore import QElapsedTimer, QRectF, Qt, QTimer, Slot,Signal
from PySide6.QtGui import QColor, QCursor, QFont, QPainter, QPen
from PySide6.QtWidgets import QApplication, QWidget


class Overlay(QWidget):
    state_changed = Signal(str)
    volume_changed = Signal(float)
    error_shown = Signal(str)
    def __init__(self):
        super().__init__()
        self.state_changed.connect(self.set_state)
        self.volume_changed.connect(self.set_level)
        self.error_shown.connect(self.show_error)
        self.setWindowFlags(
            Qt.Tool | Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint
            | Qt.WindowDoesNotAcceptFocus | Qt.WindowTransparentForInput
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.setAttribute(Qt.WA_ShowWithoutActivating)
        self.setFixedSize(196, 44)

        self._state = "idle"
        self._clock = QElapsedTimer()
        self._seconds = 0
        self._level = 0.0
        self._bars = deque(maxlen=19)
        self._timer = QTimer(self)
        self._timer.setInterval(33)
        self._timer.timeout.connect(self._tick)
        self._message = ""
        self._hide_timer = QTimer(self)
        self._hide_timer.setSingleShot(True)
        self._hide_timer.timeout.connect(lambda: self.set_state("idle"))

    @Slot(str)
    def show_error(self, message: str):
        """Show a short red message, then hide the overlay after 3 seconds."""
        self._message = message
        self.set_state("error")
        self._hide_timer.start(3000)
        self.update()

    @Slot(str)
    def set_state(self, state: str):
        """Use idle to hide the overlay, recording for the meter, processing for the spinner or error for a message."""
        self._hide_timer.stop()
        if state not in ("idle", "recording", "processing", "error"):
            raise ValueError(f"Unknown overlay state: {state}")
        if state == self._state:
            return

        self._state = state
        if state == "idle":
            self._timer.stop()
            self.hide()
            self._seconds = 0
            return

        if state == "recording":
            self._seconds = 0
            self._level = 0.0
            self._bars.clear()
            self._bars.extend([0.0] * self._bars.maxlen)

        if not self.isVisible():
            screen = QApplication.screenAt(QCursor.pos()) or QApplication.primaryScreen()
            area = screen.availableGeometry()
            self.move(area.center().x() - self.width() // 2, area.bottom() - self.height() - 24)

        self._clock.start()
        self._timer.start()
        self.show()
        self.update()

    @Slot(float)
    def set_level(self, level: float):
        """Receive microphone levels between 0.0 and 1.0 on the Qt thread."""
        self._level = max(0.0, min(level, 1.0))

    def _tick(self):
        if self._state == "recording":
            self._seconds = self._clock.elapsed() // 1000
            self._bars.append(self._level)
            self._level *= 0.8
        self.update()

    def paintEvent(self, event):
        with QPainter(self) as painter:
            painter.setRenderHint(QPainter.Antialiasing)
            painter.setPen(QColor("#FF5A5A" if self._state == "error" else "#47474B"))
            painter.setBrush(QColor("#19191D"))
            painter.drawRoundedRect(QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5), 16, 16)

            if self._state == "error":
                warning = QPen(QColor("#FF5A5A"), 2)
                warning.setCapStyle(Qt.RoundCap)
                painter.setPen(warning)
                painter.setBrush(Qt.NoBrush)
                painter.drawEllipse(QRectF(15, 14, 16, 16))
                painter.drawLine(23, 18, 23, 23)
                painter.drawPoint(23, 26)
                font = QFont("Bahnschrift")
                font.setPixelSize(14)
                painter.setFont(font)
                painter.setPen(QColor("#FF8A80"))
                painter.drawText(QRectF(40, 0, 146, 44), Qt.AlignVCenter | Qt.AlignLeft, self._message)
                return

            accent = QPen(QColor("#FF8066"), 2)
            accent.setCapStyle(Qt.RoundCap)
            painter.setPen(accent)
            painter.setBrush(Qt.NoBrush)
            if self._state == "recording":
                painter.drawRoundedRect(QRectF(19, 12, 8, 13), 4, 4)
                painter.drawArc(QRectF(15, 13, 16, 16), 180 * 16, 180 * 16)
                painter.drawLine(23, 29, 23, 32)
                painter.setPen(Qt.NoPen)
                painter.setBrush(QColor("#F6F4EF"))
                for i, level in enumerate(self._bars):
                    height = 3 + 21 * level
                    painter.drawRoundedRect(QRectF(40 + i * 5, 22 - height / 2, 3, height), 1.5, 1.5)
            else:
                angle = -int(self._clock.elapsed() * 0.4) % 360
                painter.drawArc(QRectF(15, 14, 16, 16), angle * 16, 250 * 16)
                font = QFont("Bahnschrift")
                font.setPixelSize(14)
                painter.setFont(font)
                painter.setPen(QColor("#F6F4EF"))
                painter.drawText(QRectF(40, 0, 93, 44), Qt.AlignCenter, "Processing")

            minutes, seconds = divmod(self._seconds, 60)
            font = QFont("Cascadia Mono")
            font.setPixelSize(12)
            painter.setFont(font)
            painter.setPen(QColor("#C4C3CA"))
            painter.drawText(QRectF(137, 0, 52, 44), Qt.AlignCenter, f"{minutes:02}:{seconds:02}")


def demo():
    app = QApplication(sys.argv)
    overlay = Overlay()
    overlay.set_state("recording")

    def simulate_speech():
        t = clock.elapsed() / 1000
        level = abs(math.sin(4 * t)) * (0.65 + 0.35 * math.sin(42 * t))
        overlay.set_level(level)

    clock = QElapsedTimer()
    clock.start()
    audio = QTimer()
    audio.timeout.connect(simulate_speech)
    audio.start(33)
    QTimer.singleShot(6000, audio.stop)
    QTimer.singleShot(6000, lambda: overlay.set_state("processing"))
    QTimer.singleShot(8500, lambda: overlay.show_error("No internet"))
    QTimer.singleShot(12500, app.quit)
    sys.exit(app.exec())


if __name__ == "__main__":
    demo()
