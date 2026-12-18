<div align="center">

<img src="docs/images/banner.svg" width="100%" alt="Microphone with an audio waveform">

# Dictation App

**Type with your voice on Windows.**

Press `Ctrl+Win+Space` to record. Press it again to stop. The app cleans up your words and pastes them where you're typing.

[Kris Winters](https://github.com/Kris-Winters)

<p>
  <img src="https://img.shields.io/badge/Python-3.13-3776AB?logo=python&amp;logoColor=white" alt="Python 3.13">
  <img src="https://img.shields.io/badge/UI-PySide6-24734B?logo=qt&amp;logoColor=white" alt="PySide6">
  <img src="https://img.shields.io/badge/Mistral-Voxtral%20%2B%20Small-E65F38" alt="Mistral Voxtral and Small">
</p>

[Getting started](#getting-started) · [Settings](#settings) · [How it works](#how-it-works) · [Troubleshooting](#troubleshooting) · [Evaluations](#evaluations) · [Report a bug](https://github.com/Kris-Winters/dictation-app/issues/new)

</div>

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

| What you say | What gets pasted with cleanup on |
| --- | --- |
| I want to meet on Monday uh sorry Tuesday | I want to meet on Tuesday. |

## Getting started

You'll need Windows, Git, Python 3.13, a microphone, an internet connection, and a Mistral API key. The app sends audio to Mistral for transcription even when text cleanup is off.

### Install

Run these commands in PowerShell.

```powershell
git clone https://github.com/Kris-Winters/dictation-app.git
Set-Location dictation-app
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt -e .
```

### Run

Start the app from the project folder.

```powershell
.\.venv\Scripts\pythonw.exe .\dictation_app\hotkey.py
```

Look for the microphone icon in the Windows system tray. You can close PowerShell once the icon appears.

1. Click the microphone icon to open **Dictation settings**.
2. Enter your **Mistral API key** and click **Save**.
3. Open Notepad and press `Ctrl+Win+Space`. The overlay shows the microphone level and elapsed time.
4. Say "I want to meet on Monday, uh, sorry, Tuesday."
5. Press the shortcut again. Keep Notepad focused until the spinner disappears.

With the default settings, you should see "I want to meet on Tuesday." The app ignores the shortcut while it processes a recording.

Right-click the tray icon and select **Start with Windows** to launch the app when you sign in. Select **Quit** to stop the app.

## Settings

Click the tray icon to change these settings. Click **Save** to apply your changes without restarting.

| Setting | How to use it |
| --- | --- |
| **Mistral API key** | Enter a key for both transcription and cleanup. |
| **Shortcut** | Click **Change** and press a new combination. Combine `Ctrl`, `Alt`, or `Win` with a letter, digit, `Space`, or `F1` through `F12`. You can add `Shift`. Press `Esc` to cancel. |
| **Clean up text** | Leave this on to remove filler words, fix grammar, and keep the last correction. Turn it off to paste the Voxtral transcript directly. |
| **Extra instructions** | Add a preference such as "Use British spelling." The app appends it to the built-in rules only when cleanup is on. |

<details>
<summary>View the settings window</summary>

<img src="docs/images/settings.png" width="420" alt="Dictation settings with Ctrl+Win+Space selected and text cleanup on">

</details>

### API key storage

The app saves your settings, including the key, in plain text in `%APPDATA%\DictationApp\settings.json`. Keep this file private.

If the saved key is blank, the app reads `MISTRAL_API_KEY` from the environment or a local `.env` file. To use a file, copy [.env.example](.env.example) to `.env` and set the key before launch. Clicking **Save** writes the displayed key to `settings.json`, even if it came from `.env`.

## How it works

```mermaid
flowchart TD
    record["Record audio"] --> transcribe["Transcribe with Voxtral"]
    transcribe -->|Blank transcript| skip["Skip paste"]
    transcribe -->|Cleanup on| rewrite["Clean up with Mistral Small"]
    transcribe -->|Cleanup off| paste["Paste with Ctrl+V"]
    rewrite --> paste
```

The app records 16-bit mono audio at 16 kHz. It leaves `dictation_recording.wav` in your temporary folder and overwrites it on the next recording.

Voxtral transcribes the audio. If the transcript is blank, the app skips the paste. With cleanup on, Mistral Small receives the transcript and any extra instructions. It returns the edited text in the `updated_text` field.

The app copies the result to the clipboard and presses `Ctrl+V` in the active window. It then restores the clipboard text it saved when recording began. **Wait until dictation finishes before copying anything else.** The app restores only plain text and can overwrite newer clipboard contents.

### Architecture

A worker thread records and processes the audio so the keyboard listener can still detect the stop shortcut. Qt signals update the overlay on the main thread.

| File | Responsibility |
| --- | --- |
| [hotkey.py](dictation_app/hotkey.py) | Listen for the shortcut with pynput, start the worker, handle errors, and restore clipboard text. |
| [recorder.py](dictation_app/recorder.py) | Capture audio with PyAudio and calculate the microphone level. |
| [transcriber.py](dictation_app/transcriber.py) | Send audio to Voxtral, check for blank text, and paste the result with pyperclip and pynput. |
| [rewriter.py](dictation_app/rewriter.py) | Build the cleanup prompt and read the structured response from Mistral Small. |
| [tray.py](dictation_app/tray.py) | Manage the tray menu and Windows startup option. |
| [settings.py](dictation_app/settings.py) | Load defaults, read the API key, and save settings. |
| [settings_window.py](dictation_app/settings_window.py) | Show the settings window and capture a new shortcut. |
| [overlay.py](dictation_app/overlay.py) | Draw the microphone level, timer, spinner, and error messages with PySide6. |

## Troubleshooting

The overlay shows errors for three seconds.

| Message | What to check |
| --- | --- |
| **No API key** | Open **Dictation settings**, enter your key, and click **Save**. |
| **API key rejected** | Check the key in **Dictation settings**. A saved key takes precedence over `.env`. |
| **Mic not found** | Check the default input device and microphone access for desktop apps in Windows. |
| **No internet** | Check your connection and whether you can reach Mistral. |
| **Something went wrong** | Quit the app from the tray. Run `.\.venv\Scripts\python.exe .\dictation_app\hotkey.py` in PowerShell and repeat the recording to see the error. |

## Evaluations

The [10 test cases](evals/test_cases.json) check the default cleanup prompt. The [evaluation script](evals/run.py) calls Mistral Small once per case, even if cleanup is off. It ignores extra instructions and skips recording, transcription, and pasting.

Run the evaluation from the project folder with your API key configured.

```powershell
.\.venv\Scripts\python.exe .\evals\run.py
```

The script prints each mismatch and the percentage of exact matches. A punctuation difference counts as a miss.

### Results

I ran the evaluation three times with `mistral-small-latest` after updating the prompt. All three runs scored 10 out of 10. Before the update it scored 8 and 9 out of 10.

| Category | Passed in 3 runs |
| --- | --- |
| Self-corrections | 6 of 6 |
| Filler words | 6 of 6 |
| Grammar mistakes | 6 of 6 |
| Repeated words | 6 of 6 |
| Already correct | 6 of 6 |

| Miss | Fix |
| --- | --- |
| The model changed "leave" to "depart" in a question about the last train. | The prompt now asks the model to keep the original wording. |
| "Monday uh sorry Tuesday" kept both days. | The prompt now says to keep only the correction. |
| The model sometimes wrote a curly apostrophe (’). | The app replaces it with a straight one (') after the model answers. |

## AI use

I used GPT-6.3 Astra to design and build the [PySide6 overlay](dictation_app/overlay.py), including the audio bars, timer, and loading animation.

I used Claude Opus 5.5 to design the mockups for the [settings window](dictation_app/settings_window.py) and to build it.
