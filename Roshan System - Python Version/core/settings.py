from typing import TypedDict, Literal
import json
import os.path

class SettingsJson(TypedDict):
    fullscreen: bool
    background: str
    messagebox_shutdown: bool
    taskbar_alignment: Literal["left", "center"]
    color_theme: str

settings: SettingsJson | None = None

def get_settings() -> SettingsJson:
    """
    Gets the settings :)
    """
    global settings
    if settings is not None:
        return settings
    if os.path.exists("settings.json") and os.path.getsize("settings.json") > 0:
        with open("settings.json") as f:
            settings = json.load(f)
    else:
        settings = {
            "background": "textures/background7.png",
            "fullscreen": True,
            "messagebox_shutdown": True,
            "taskbar_alignment": "center",
            "color_theme": "blurple"
        }

    return settings # type: ignore