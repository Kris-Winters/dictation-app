import sys
from dictation_app.recorder import record
from dictation_app import config
import threading
from pynput import keyboard
from dictation_app.transcriber import transcribe
from dictation_app.overlay import Overlay
from dictation_app.tray import Tray
from dictation_app.settings import DEFAULT_SETTINGS, MissingApiKeyError, load_settings
from PySide6.QtWidgets import QApplication, QLabel
import pyperclip
import httpx2
from mistralai.client.errors import MistralError


app = QApplication(sys.argv)
overlay = Overlay()
tray = Tray(app)

def on_press():
    if config.press:
        config.press = False
        
    else:
        if config.x is not None and config.x.is_alive():
            return
        overlay.state_changed.emit("recording")
        config.press = True
        config.x  = threading.Thread(target=record_transcribe,args=(overlay,), daemon=True)
        config.x.start()
    
def error_message(error: Exception) -> str:
    if isinstance(error, MissingApiKeyError):
        return "No API key"
    if isinstance(error, MistralError) and error.status_code == 401:
        return "API key rejected"
    if isinstance(error, httpx2.TransportError):
        return "No internet"
    if isinstance(error, OSError):
        return "Mic not found"
    return "Something went wrong"

def record_transcribe(overlay:Overlay):
    old_clipboard = None
    try:
        settings = load_settings()
        if settings["api_key"] == "":
            raise MissingApiKeyError()
        old_clipboard = pyperclip.paste()
        record(overlay)
        transcribe(overlay, settings)
        overlay.state_changed.emit("idle")
    except Exception as e:
        print(e)
        overlay.error_shown.emit(error_message(e))
    finally:
        if old_clipboard is not None:
            pyperclip.copy(old_clipboard)
        config.press = False
        

      

def on_release():
    None

def make_hotkey(shortcut: str) -> keyboard.HotKey:
    try:
        return keyboard.HotKey(keyboard.HotKey.parse(shortcut), on_press)
    except ValueError:
        return keyboard.HotKey(keyboard.HotKey.parse(DEFAULT_SETTINGS["shortcut"]), on_press)

def change_shortcut(settings:dict):
    global hotkey
    hotkey = make_hotkey(settings["shortcut"])

hotkey = make_hotkey(load_settings()["shortcut"])
tray.settings_saved.connect(change_shortcut)

def for_canonical(f):
    return lambda k: f(l.canonical(k))
with keyboard.Listener(
        on_press=for_canonical(lambda key: hotkey.press(key)),
        on_release=for_canonical(lambda key: hotkey.release(key))) as l: app.exec()




