"""Public, verified version lookup without blocking the firmware page."""
from threading import Thread
from PySide6.QtCore import QObject, Signal
from goats_firmware_usb import available_releases
from goats_firmware_changelogs import refresh_notes


class ReleaseLoader(QObject):
    loaded = Signal(object, object, str)

    def start(self, token, model, channel):
        def worker():
            refresh_notes()
            try:
                rows, warning = available_releases(model, channel)
            except Exception:
                rows, warning = [], 'Elenco versioni non disponibile. Riprova o scegli un pacchetto locale verificato.'
            try:
                self.loaded.emit(token, rows, warning)
            except RuntimeError:
                pass
        Thread(target=worker, daemon=True).start()
