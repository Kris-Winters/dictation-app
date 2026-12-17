import os
import time
from dotenv import load_dotenv
import pyperclip
from pynput.keyboard import Key, Controller
from dictation_app.rewriter import rewrite
from dictation_app.overlay import Overlay
from dictation_app import config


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
    if transcriptiontext.strip() != "":

        
        pyperclip.copy(rewrite(transcriptiontext))
        keyboard = Controller()

        with keyboard.pressed(Key.ctrl):
            keyboard.press('v')
            keyboard.release('v')
        time.sleep(0.5)  # give the app time to read the clipboard before we put the old text back

    
    