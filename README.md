<div align="center">

<img src="docs/images/banner.svg" width="100%" alt="Microphone with an audio waveform">

# Dictation App

**A Windows app that lets you type with your voice.**

Press `Ctrl+Win+Space` to record. Press it again to stop. The app cleans up what you said and pastes it where you're typing.

[Kris Winters](https://github.com/Kris-Winters)

<p>
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?logo=python&amp;logoColor=white" alt="Python 3.13">
  <img src="https://img.shields.io/badge/UI-PySide6-24734B?logo=qt&amp;logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/Mistral-Voxtral%20%2B%20Small-E65F38" alt="Mistral Voxtral and Small">
</p>

[Getting Started](#getting-started) · [How It Works](#how-it-works) · [Evaluations](#evaluations) · [Report a Bug](https://github.com/Kris-Winters/dictation-app/issues/new)

</div>

## Project Status

**Version 0.1.0 is finished.** The app records your voice, transcribes what you say, cleans up the text and pastes it where you're typing.

It runs from a terminal.

## Preview

<table>
  <tr>
    <th width="50%">Recording</th>
    <th width="50%">Processing</th>
  </tr>
  <tr>
    <td align="center"><img src="docs/images/recording.png" width="294" alt="Microphone level and recording time"></td>
    <td align="center"><img src="docs/images/processing.png" width="294" alt="Spinner and processing time"></td>
  </tr>
</table>

| What you say | What gets pasted |
| --- | --- |
| I want to meet on Monday uh sorry Tuesday | I want to meet on Tuesday. |

## Features

| Feature | What it does |
| --- | --- |
| **Global shortcut** | Start and stop recording without switching apps. |
| **Live overlay** | See how long you've been speaking and how loud you are. |
| **Text cleanup** | Remove filler words, fix grammar and keep the correction when you change your mind mid-sentence. |
| **Automatic paste** | Paste the result into the active text field. If the transcript is empty, the app skips this step. |
| **Clipboard restore** | Put back the text you had copied before you started recording. |

## How It Works

```mermaid
flowchart LR
    A[Microphone] --> B[WAV file]
    B --> C[Voxtral]
    C --> D{Any text?}
    D -->|Yes| E[Mistral Small]
    E --> F[Paste with Ctrl+V]
    D -->|No| G[Return to idle]
    F --> G
```

The app saves the latest recording as `dictation_recording.wav` in your temp folder and sends it to Mistral's Voxtral for transcription. Mistral Small then returns the cleaned text in a JSON field called `updated_text`. The app copies that text to your clipboard and presses `Ctrl+V`. Then it puts back the text that was on your clipboard before the recording.

### Architecture

The keyboard listener handles the shortcut. A worker thread records and processes the audio. Both send Qt signals to the main thread so the overlay can keep updating while they work.

| File | Responsibility |
| --- | --- |
| [hotkey.py](dictation_app/hotkey.py) | Listen for the shortcut, start the worker, then restore the clipboard and reset the overlay after success or failure. |
| [recorder.py](dictation_app/recorder.py) | Record 16-bit mono audio at 16 kHz and calculate the microphone level for the bars. |
| [transcriber.py](dictation_app/transcriber.py) | Send audio to Voxtral, skip blank transcripts and paste the result. |
| [rewriter.py](dictation_app/rewriter.py) | Ask Mistral Small to clean up the transcript. |
| [tray.py](dictation_app/tray.py) | Show the tray icon with the Settings, Start with Windows and Quit options. |
| [settings.py](dictation_app/settings.py) | Load and save the settings, with the `.env` key as a fallback. |
| [settings_window.py](dictation_app/settings_window.py) | Show the settings window and record a new shortcut. |
| [overlay.py](dictation_app/overlay.py) | Draw the microphone bars, timer and loading animation. |

## Tech Stack

| Purpose | Technology |
| --- | --- |
| Desktop app | Python and PySide6 |
| Microphone input | PyAudio |
| Transcription and text cleanup | Mistral API (Voxtral and Mistral Small) |
| Keyboard and clipboard | pynput and pyperclip |

## Getting Started

You'll need Windows, Python 3.13, a microphone and a Mistral API key.

### Install

Run these commands in PowerShell.

```powershell
git clone https://github.com/Kris-Winters/dictation-app.git
cd dictation-app
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -e .
Copy-Item .env.example .env
```

Open `.env` and set `MISTRAL_API_KEY` to your key. You can also leave it empty and enter the key in the settings window after you start the app.

### Run

From the project folder, run the app. You can close PowerShell afterwards: the app keeps running in the system tray.

```powershell
.\.venv\Scripts\pythonw.exe .\dictation_app\hotkey.py
```

Click the microphone icon in the tray to open the settings. There you can set your API key, change the shortcut, turn the text cleanup off and add extra instructions for the cleanup. The settings are saved in `%APPDATA%\DictationApp\settings.json`.

Right-click the icon to quit the app or to make it start with Windows.

1. Click in a text field, for example in Notepad.
2. Press `Ctrl+Win+Space` and start speaking.
3. Press `Ctrl+Win+Space` again and keep the text field focused until the text appears.

The app ignores the shortcut while it processes a recording. Wait for the overlay to disappear before starting another one.

## Evaluations

I use [10 test cases](evals/test_cases.json) to check how well the rewrite step handles self-corrections, filler words, grammar mistakes, repeated words and sentences that are already correct.

Run the evaluation from the project folder. It makes one Mistral API call per example.

```powershell
.\.venv\Scripts\python.exe .\evals\run.py
```

The score is the percentage of outputs that match the expected text exactly. Even a punctuation difference counts as a miss.

### Results

I ran the evaluation three times with `mistral-small-latest` after updating the prompt. All three runs scored 10 out of 10. Before the update it scored 8 and 9 out of 10.

| Category | Passed in 3 runs |
| --- | --- |
| Self-corrections | 6 of 6 |
| Filler words | 6 of 6 |
| Grammar mistakes | 6 of 6 |
| Repeated words | 6 of 6 |
| Already correct | 6 of 6 |

Three changes fixed the earlier misses:

| Miss | Fix |
| --- | --- |
| "What time does the last train leave?" became "depart". | The prompt now asks the model to keep the original wording. |
| "Monday uh sorry Tuesday" kept both days. | The prompt now says to keep only the correction. |
| The model sometimes wrote a curly apostrophe (’). | The app replaces it with a straight one (') after the model answers. |

## AI Use

I used GPT-6.3 Astra to design and build the [PySide6 overlay](dictation_app/overlay.py), including the audio bars, timer and loading animation.

I used Claude Opus 5.5 to design the mockups for the [settings window](dictation_app/settings_window.py) and to build it.
