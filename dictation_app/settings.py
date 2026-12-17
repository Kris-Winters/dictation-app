import json
import os
from dotenv import load_dotenv

load_dotenv()

SETTINGS_FOLDER = os.path.join(os.environ["APPDATA"], "DictationApp")
SETTINGS_PATH = os.path.join(SETTINGS_FOLDER, "settings.json")

DEFAULT_SETTINGS = {
    "api_key": "",
    "shortcut": "<ctrl>+<cmd>+<space>",
    "cleanup": True,
    "extra_instructions": "",
}


class MissingApiKeyError(Exception):
    pass


def load_settings()->dict:
    settings = DEFAULT_SETTINGS.copy()
    try:
        with open(SETTINGS_PATH, "r", encoding="utf-8") as file:
            settings.update(json.load(file))
    except (OSError, ValueError, TypeError):
        pass

    if settings["api_key"] == "":
        settings["api_key"] = os.environ.get("MISTRAL_API_KEY", "")
    return settings


def save_settings(settings:dict):
    os.makedirs(SETTINGS_FOLDER, exist_ok=True)
    with open(SETTINGS_PATH, "w", encoding="utf-8") as file:
        json.dump(settings, file, indent=2)
