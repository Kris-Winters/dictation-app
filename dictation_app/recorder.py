import pyaudio
import wave
from dictation_app import config

RATE = 16000
FORMAT = pyaudio.paInt16
CHANNELS = 1
CHUNK = 1024
DURATION = 3



def record():
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=CHANNELS, rate=RATE, input=True)


    with wave.open("recordings/recording.wav", "wb") as wf:
        wf.setnchannels(CHANNELS)
        wf.setsampwidth(p.get_sample_size(FORMAT))
        wf.setframerate(RATE)
        while config.press:
            wf.writeframes(stream.read(CHUNK))

    stream.close()
    p.terminate()   