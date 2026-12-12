from dictation_app.recorder import record
from dictation_app import config
import threading
from pynput import keyboard
from dictation_app.transcriber import transcribe

def on_press():
    if config.press:
        config.press = False
        
        
    else:
        
        config.press = True
        x  = threading.Thread(target=record_transcribe)
        x.start()
    
def record_transcribe():
    record()
    transcribe()    

def on_release():
    None

hotkey = keyboard.HotKey(keyboard.HotKey.parse('<ctrl>+<alt>+h'),on_press)
def for_canonical(f):
    return lambda k: f(l.canonical(k))
with keyboard.Listener(
        on_press=for_canonical(hotkey.press),
        on_release=for_canonical(hotkey.release)) as l: l.join()




