import os
from dotenv import load_dotenv

load_dotenv()

from mistralai.client import Mistral

client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])

with open("recordings/recording.wav", "rb") as audio:
    transcription = client.audio.transcriptions.complete(
        model="voxtral-mini-transcribe-3-0",
        file={"file_name": "recording.wav", "content": audio},
    )

print(transcription.text)