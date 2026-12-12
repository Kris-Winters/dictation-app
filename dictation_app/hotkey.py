from dictation_app.recorder import record
from dictation_app import config
import threading
from pynput import keyboard


def on_press(key):
    if config.press:
        None
    else:
        config.press = True
        x  = threading.Thread(target=record)
        x.start()
    
    

def on_release(key):
    config.press = False

with keyboard.Listener(
        on_press=on_press,
        on_release=on_release) as listener:
    listener.join()




