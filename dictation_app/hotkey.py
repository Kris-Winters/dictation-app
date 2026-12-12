from dictation_app.recorder import record
from dictation_app import config
import threading
from pynput import keyboard
from dictation_app.transcriber import transcribe

def on_press(key):
    if config.press:
        None
    else:
        config.press = True
        x  = threading.Thread(target=record_transcribe)
        x.start()
    
def record_transcribe():
    record()
    transcribe()    

def on_release(key):
    config.press = False
with keyboard.Listener(
        on_press=on_press,
        on_release=on_release) as listener:
    listener.join()




