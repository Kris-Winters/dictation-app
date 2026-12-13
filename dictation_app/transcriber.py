import os
from dotenv import load_dotenv
import pyperclip
from pynput.keyboard import Key, Controller
from rewriter import rewrite
from overlay import Overlay



load_dotenv()

from mistralai.client import Mistral

def transcribe(overlay:Overlay):
    overlay.state_changed.emit("processing")
    client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])

    with open("recordings/recording.wav", "rb") as audio:
        transcription = client.audio.transcriptions.complete(
            model="voxtral-mini-transcribe-3-0",
            file={"file_name": "recording.wav", "content": audio},
        )
    transcriptiontext = transcription.text
    if transcriptiontext != "":

        pyperclip.copy(rewrite(transcriptiontext))
        keyboard = Controller()

        with keyboard.pressed(Key.ctrl):
            keyboard.press('v')
            keyboard.release('v')
    overlay.state_changed.emit("idle")
    
    