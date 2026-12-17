import time
import pyperclip
from pynput.keyboard import Key, Controller
from dictation_app.rewriter import rewrite
from dictation_app.overlay import Overlay
from dictation_app.recorder import RECORDING_PATH

from mistralai.client import Mistral

def transcribe(overlay:Overlay, settings:dict):
    overlay.state_changed.emit("processing")
    client = Mistral(api_key=settings["api_key"])

    with open(RECORDING_PATH, "rb") as audio:
        transcription = client.audio.transcriptions.complete(
            model="voxtral-mini-transcribe-3-0",
            file={"file_name": "recording.wav", "content": audio},
        )
    transcriptiontext = transcription.text
    if transcriptiontext.strip() != "":
        if settings["cleanup"]:
            transcriptiontext = rewrite(transcriptiontext, settings["api_key"], settings["extra_instructions"])

        pyperclip.copy(transcriptiontext)
        keyboard = Controller()

        with keyboard.pressed(Key.ctrl):
            keyboard.press('v')
            keyboard.release('v')
        time.sleep(0.5)
