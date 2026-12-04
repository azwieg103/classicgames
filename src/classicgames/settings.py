"""Per-game settings in the usual per-user location.

Linux: ``$XDG_CONFIG_HOME/classicgames/<game>/settings.json``
(default ``~/.config/classicgames/<game>/settings.json``).

Windows: ``%APPDATA%\\Zwiegnet\\ClassicGames\\<game>\\settings.json``.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path


def config_dir(game: str) -> Path:
    override = os.environ.get("CLASSICGAMES_CONFIG")
    if override:
        path = Path(override) / game
    elif sys.platform == "win32":
        base = os.environ.get("APPDATA") or str(Path.home() / "AppData" / "Roaming")
        path = Path(base) / "Zwiegnet" / "ClassicGames" / game
    else:
        base = os.environ.get("XDG_CONFIG_HOME") or str(Path.home() / ".config")
        path = Path(base) / "classicgames" / game
    path.mkdir(parents=True, exist_ok=True)
    return path


def settings_path(game: str) -> Path:
    return config_dir(game) / "settings.json"


def load(game: str, defaults: dict | None = None) -> dict:
    data = dict(defaults or {})
    path = settings_path(game)
    if path.is_file():
        try:
            stored = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            stored = {}
        if isinstance(stored, dict):
            data.update(stored)
    return data


def save(game: str, data: dict) -> None:
    path = settings_path(game)
    path.write_text(json.dumps(data, indent=2, sort_keys=True) + "\n", encoding="utf-8")
