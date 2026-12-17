import pyaudio
import wave
from dictation_app import config
from array import array
import math
from dictation_app.overlay import Overlay
import os
import tempfile

RECORDING_PATH = os.path.join(tempfile.gettempdir(), "dictation_recording.wav")
RATE = 16000
FORMAT = pyaudio.paInt16
CHANNELS = 1
CHUNK = 1024

bob: list[bytes] = []

def record(overlay:Overlay):
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True)

    with wave.open(RECORDING_PATH, "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        while config.press:
            data = stream.read(CHUNK)
            wf.writeframes(data)
            readings = array('h',data)
            sum = 0
            for reading in readings:
                sum+=reading**2
            calculation = math.sqrt((1/1024)*(sum))/4500 
            if calculation<1:
                overlay.volume_changed.emit(calculation)
            else:
                overlay.volume_changed.emit(1)
                
            

    stream.close()
    p.terminate()   