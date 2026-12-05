import os
from .settings import get_settings, SettingsJson


def get_qss_styles(filepath: str) -> dict[str, str]:
    """
    Gets all qss files from a certain directory and puts them into a dict to be used.
    The keys are the filenames without the extension and the values are the file contents.
    """
    styles: dict[str, str] = {}
    settings: SettingsJson = get_settings()
    with os.scandir(os.path.join(filepath, settings["color_theme"])) as files:
        for file in files:
            if file.is_file() and file.name.endswith(".qss"):
                with open(file.path, "r") as f:
                    styles[file.name.removesuffix(".qss")] = f.read().strip()

    return styles
