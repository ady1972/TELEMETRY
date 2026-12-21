"""Public release notes. The catalog is only used for display."""

import json
from pathlib import Path

import requests

URL = "https://raw.githubusercontent.com/ady1972/TELEMETRY/main/firmware_changelogs.json"
MAX_BYTES = 256 * 1024
MISSING = ("Note di rilascio non disponibili.",)


def parse_notes(content):
    data = json.loads(content)
    if not isinstance(data, dict):
        raise ValueError("Changelog non valido.")
    result = {}
    for model, versions in data.items():
        if not isinstance(versions, dict):
            raise ValueError("Modello changelog non valido.")
        for version, entry in versions.items():
            notes = entry.get("notes") if isinstance(entry, dict) else None
            if (not isinstance(notes, list) or not notes or len(notes) > 24
                    or any(not isinstance(note, str) or not note.strip() or len(note) > 1000 for note in notes)):
                raise ValueError("Note firmware non valide.")
            result[model, version] = tuple(notes)
    return result


try:
    _bundled = parse_notes(Path(__file__).with_name("firmware_changelogs.json").read_bytes())
except (OSError, ValueError):
    _bundled = {}
_online = {}


def refresh_notes():
    """Fetch in an existing background worker. Keep the last valid notes on errors."""
    global _online
    try:
        with requests.get(URL, stream=True, timeout=(3, 5), allow_redirects=False) as response:
            if response.status_code != 200:
                return
            content = bytearray()
            for chunk in response.iter_content(chunk_size=8192):
                content.extend(chunk)
                if len(content) > MAX_BYTES:
                    return
            _online = parse_notes(content)
    except (requests.RequestException, ValueError):
        pass


def notes_for(model, version):
    key = model, version
    return _online.get(key, _bundled.get(key, MISSING))
