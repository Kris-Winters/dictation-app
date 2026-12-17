import sys
from dictation_app.recorder import record
from dictation_app import config
import threading
from pynput import keyboard
from dictation_app.transcriber import transcribe
from dictation_app.overlay import Overlay
from dictation_app.tray import Tray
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
    if isinstance(error, KeyError) and error.args == ("MISTRAL_API_KEY",):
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
        old_clipboard = pyperclip.paste()
        record(overlay)
        transcribe(overlay)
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

hotkey = keyboard.HotKey(keyboard.HotKey.parse('<ctrl>+<cmd>+<space>'),on_press)
def for_canonical(f):
    return lambda k: f(l.canonical(k))
with keyboard.Listener(
        on_press=for_canonical(hotkey.press),
        on_release=for_canonical(hotkey.release)) as l: app.exec()




