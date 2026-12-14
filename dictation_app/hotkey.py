import sys
from dictation_app.recorder import record
from dictation_app import config
import threading
from pynput import keyboard
from dictation_app.transcriber import transcribe
from dictation_app.overlay import Overlay
from PySide6.QtWidgets import QApplication, QLabel
import pyperclip


app = QApplication(sys.argv)
overlay = Overlay()

def on_press():
    if config.press:
        config.press = False
        
    else:
        if config.x is not None and config.x.is_alive():
            return
        overlay.state_changed.emit("recording")
        config.press = True
        config.x  = threading.Thread(target=record_transcribe,args=(overlay,))
        config.x.start()
    
def record_transcribe(overlay:Overlay):
    try:
        swap = pyperclip.paste()
        record(overlay)
        transcribe(overlay)  
    except Exception as e:
        print(e)
    finally:
        pyperclip.copy(swap)
        config.press = False
        overlay.state_changed.emit("idle")
        

      

def on_release():
    None

hotkey = keyboard.HotKey(keyboard.HotKey.parse('<ctrl>+<alt>+h'),on_press)
def for_canonical(f):
    return lambda k: f(l.canonical(k))
with keyboard.Listener(
        on_press=for_canonical(hotkey.press),
        on_release=for_canonical(hotkey.release)) as l: app.exec()




