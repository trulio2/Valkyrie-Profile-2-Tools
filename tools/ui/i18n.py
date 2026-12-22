# SPDX-FileCopyrightText: 2026 Valkyrie Profile 2 Translation Tools contributors
# SPDX-License-Identifier: GPL-3.0-only
"""The language of the windows. The English text is the key."""

from __future__ import annotations

import json
import locale as system_locale
import os
import re
import sys
from functools import lru_cache

from ..scripts.paths import BUILD_DIR
from .languages import CATALOGS

DEFAULT = "en-US"
LANGUAGES = {"en-US": "English", "pt-BR": "Português", "sv-SE": "Svenska"}
SEPARATORS = {"en-US": (",", "."), "pt-BR": (".", ","),
              "sv-SE": ("\u00a0", ",")}
SETTINGS = BUILD_DIR / "settings.json"
SETTING = "language"

_current = DEFAULT


def current() -> str:
    return _current


def use(language: str) -> None:
    global _current
    _current = language if language in LANGUAGES else DEFAULT


# -- choosing one -------------------------------------------------------------

def system_languages() -> list:
    """The languages the system is set to, preferred first."""
    if sys.platform == "win32":
        import ctypes

        code = ctypes.windll.kernel32.GetUserDefaultUILanguage()
        return [system_locale.windows_locale.get(code, "")]
    names = [name for key in ("LANGUAGE", "LC_ALL", "LC_MESSAGES", "LANG")
             for name in os.environ.get(key, "").split(":")]
    return names or [system_locale.getlocale()[0] or ""]


def detect(names=None) -> str:
    """The first supported language among *names*, or English."""
    for name in system_languages() if names is None else names:
        base = re.split(r"[-_.@]", name)[0].lower()
        for language in LANGUAGES:
            if base and language.split("-")[0] == base:
                return language
    return DEFAULT


def _settings(path) -> dict:
    try:
        with open(path, encoding="utf-8") as handle:
            settings = json.load(handle)
    except (OSError, ValueError):
        return {}
    return settings if isinstance(settings, dict) else {}


def start(path=None) -> str:
    """Use the remembered language, or the system's."""
    saved = _settings(path or SETTINGS).get(SETTING)
    use(saved if isinstance(saved, str) and saved in LANGUAGES else detect())
    return _current


def choose(language: str, path=None) -> None:
    """Use *language* and remember it."""
    use(language)
    path = path or SETTINGS
    settings = {**_settings(path), SETTING: _current}
    temporary = path.with_name(path.name + ".partial")
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        with open(temporary, "w", encoding="utf-8") as handle:
            json.dump(settings, handle, indent=1)
        os.replace(temporary, path)
    except OSError:
        pass


# -- the text -----------------------------------------------------------------

def mark(text: str) -> str:
    """Name a text that is translated where it is shown."""
    return text


def tr(text: str, **values) -> str:
    catalog = CATALOGS.get(_current)
    if catalog is not None:
        text = catalog.TEXT.get(text, text)
    return text.format(**values) if values else text


@lru_cache(maxsize=None)
def _patterns(language: str) -> list:
    patterns = []
    for template, translated in CATALOGS[language].MESSAGES.items():
        pieces = re.split(r"\{(\w+)\}", template)
        pattern = "".join(
            f"(?P<{piece}>.+?)" if index % 2 else re.escape(piece)
            for index, piece in enumerate(pieces))
        patterns.append((re.compile(pattern, re.DOTALL), translated))
    return patterns


def message(text) -> str:
    """Translate a finished message that a tool reported in English."""
    text = str(text)
    if _current in CATALOGS:
        for pattern, translated in _patterns(_current):
            found = pattern.fullmatch(text)
            if found:
                return translated.format(**{
                    name: message(value)
                    for name, value in found.groupdict().items()})
    return text


def number(value, places: int = 0) -> str:
    group, point = SEPARATORS[_current]
    return "".join({",": group, ".": point}.get(character, character)
                   for character in f"{value:,.{places}f}")


def gigabytes(size) -> str:
    return number(size / (1 << 30), 2) + " GB"


def cheat_text(cheat) -> tuple:
    """``(title, summary)`` of one catalog cheat."""
    catalog = CATALOGS.get(_current)
    found = catalog.CHEATS.get(cheat.name) if catalog is not None else None
    return found or (cheat.title, cheat.summary)


def cheat_translations() -> dict:
    """Every translated cheat, for the project page."""
    return {language: {name: {"title": title, "summary": summary}
                       for name, (title, summary) in catalog.CHEATS.items()}
            for language, catalog in CATALOGS.items()}
