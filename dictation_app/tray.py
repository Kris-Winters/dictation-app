import sys
import winreg
from pathlib import Path

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon

from dictation_app.settings_window import SettingsWindow

RUN_KEY = r"Software\Microsoft\Windows\CurrentVersion\Run"
APP_NAME = "DictationApp"


def startup_command() -> str:
    pythonw = Path(sys.executable).with_name("pythonw.exe")
    script = Path(__file__).with_name("hotkey.py")
    return f'"{pythonw}" "{script}"'


def starts_with_windows() -> bool:
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY) as key:
        try:
            winreg.QueryValueEx(key, APP_NAME)
            return True
        except FileNotFoundError:
            return False


def set_start_with_windows(enabled: bool):
    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, RUN_KEY, 0, winreg.KEY_SET_VALUE) as key:
        if enabled:
            winreg.SetValueEx(key, APP_NAME, 0, winreg.REG_SZ, startup_command())
        else:
            winreg.DeleteValue(key, APP_NAME)


def microphone_icon() -> QIcon:
    pixmap = QPixmap(32, 32)
    pixmap.fill(Qt.transparent)
    with QPainter(pixmap) as painter:
        painter.setRenderHint(QPainter.Antialiasing)
        pen = QPen(QColor("#FF8066"), 3)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)
        painter.drawRoundedRect(QRectF(11, 3, 10, 16), 5, 5)
        painter.drawArc(QRectF(6, 7, 20, 18), 180 * 16, 180 * 16)
        painter.drawLine(16, 25, 16, 29)
    return QIcon(pixmap)


class Tray(QSystemTrayIcon):
    settings_saved = Signal(object)

    def __init__(self, app: QApplication):
        super().__init__(microphone_icon(), app)
        app.setQuitOnLastWindowClosed(False)
        self.setToolTip("Dictation App")
        self.settings_window = None
        self.activated.connect(self._on_activated)

        self.menu = QMenu()
        self.menu.addAction("Settings…", self.open_settings)
        startup = self.menu.addAction("Start with Windows")
        startup.setCheckable(True)
        startup.setChecked(starts_with_windows())
        startup.toggled.connect(set_start_with_windows)
        self.menu.addSeparator()
        self.menu.addAction("Quit", app.quit)

        self.setContextMenu(self.menu)
        self.show()

    def open_settings(self):
        if self.settings_window is None or not self.settings_window.isVisible():
            self.settings_window = SettingsWindow()
            self.settings_window.setWindowIcon(self.icon())
            self.settings_window.saved.connect(self.settings_saved.emit)
        self.settings_window.show()
        self.settings_window.raise_()
        self.settings_window.activateWindow()

    def _on_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:
            self.open_settings()
