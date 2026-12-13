# Dictation app

I'm building a Python app that lets me type with my voice.

Press `Ctrl+Alt+H` to start recording and press it again to stop. The app pastes the text where you're typing.

## Project status

The first version works on Windows. I run it from PowerShell and use the shortcut in other apps.

The app sends the recording to Mistral's Voxtral for transcription. Mistral Small then fixes grammar and removes filler words.

I use [10 test cases](evals/test_cases.json) to check how well the cleanup works. Here's one example.

| Raw transcript | Expected text |
| --- | --- |
| I want to meet on Monday uh sorry Tuesday | I want to meet on Tuesday. |

### What's next

- Make the audio bars respond to my microphone.

## Run on Windows

Put your Mistral API key in a file called `.env`. Use [.env.example](.env.example) as a template.

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -e .
New-Item -ItemType Directory -Path recordings
.\.venv\Scripts\python.exe .\dictation_app\hotkey.py
```

After setup, you only need the last command.

## AI use

I used GPT-6.3 Astra to design and build the [PySide6 overlay](dictation_app/overlay.py), including the audio bars, timer and loading animation.
