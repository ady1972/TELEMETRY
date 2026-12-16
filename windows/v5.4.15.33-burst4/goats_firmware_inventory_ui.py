"""Read-only firmware list opened explicitly from Account GOATS."""
from datetime import datetime
import json
import re
from pathlib import Path
from threading import Event, Thread

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtWidgets import (QAbstractItemView, QDialog, QDialogButtonBox, QHeaderView,
                              QLabel, QTableWidget, QTableWidgetItem, QVBoxLayout)

from goats_firmware_inventory import MODELS, VERSION, fetch_inventory, order, valid_date


def snapshot(settings):
    sources = [settings.value('snapshot', '')]
    try:
        sources.append(Path(__file__).with_name('firmware_inventory.json').read_text(encoding='utf-8'))
    except OSError:
        pass
    for value in sources:
        try:
            data = json.loads(value)
            if isinstance(data, list) and all(isinstance(r, dict) and r.get('model') in MODELS
                    and all(isinstance(r.get(k), str) for k in ('version','channel','branch','path','blob'))
                    and re.fullmatch(VERSION, r['version']) and r['channel'] in ('standard','pitwall') for r in data):
                return data
        except (ValueError, TypeError):
            pass
    return []


class FirmwareListDialog(QDialog):
    loaded = Signal(object, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle('Firmware disponibili per modello')
        self.setAttribute(Qt.WA_DeleteOnClose)
        self.resize(960, 520)
        self.cancelled = Event()
        self.finished.connect(lambda _: self.cancelled.set())
        self.settings = QSettings('GOATS', 'FirmwareInventory')
        self.cached = snapshot(self.settings)
        layout = QVBoxLayout(self)
        explanation = QLabel('Versioni pubblicate, comprese quelle archiviate. '
            'La data indica l’ultima pubblicazione del binario nel repository (UTC). '
            'La presenza in elenco non indica che la versione sia installabile dal Manager corrente.')
        explanation.setWordWrap(True)
        explanation.setTextFormat(Qt.PlainText)
        layout.addWidget(explanation)
        self.status = QLabel('Aggiornamento elenco da GitHub…')
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(['Modello LapTimer', 'Versione', 'Variante', 'Data rilascio (UTC)', 'Pacchetto'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table)
        buttons = QDialogButtonBox(QDialogButtonBox.Close)
        buttons.rejected.connect(self.reject)
        layout.addWidget(buttons)
        self.render(self.cached)
        self.loaded.connect(self.received)
        def worker():
            try:
                rows, warning = fetch_inventory(self.cached, self.cancelled.is_set)
            except Exception:
                rows, warning = None, 'Elenco online non disponibile. Riprova più tardi.'
            if not self.cancelled.is_set():
                try:
                    self.loaded.emit(rows, warning)
                except RuntimeError:
                    pass  # The dialog was closed during a network request.
        Thread(target=worker, daemon=True).start()

    def render(self, rows):
        self.table.setSortingEnabled(False)
        self.table.setRowCount(len(rows))
        for i, row in enumerate(sorted(rows, key=order)):
            date = row.get('published_at')
            display_date = (datetime.fromisoformat(date[:-1] + '+00:00').strftime('%Y-%m-%d %H:%M')
                            if valid_date(date) else 'Non disponibile')
            package = 'Immagine completa' if row['path'].endswith('.factory.bin') else 'Binario applicativo'
            if row['path'].startswith('windows/'):
                package = 'Incluso nel Manager'
            for j, text in enumerate((MODELS[row['model']], row['version'],
                    'PitWall' if row['channel'] == 'pitwall' else 'Standard', display_date, package)):
                self.table.setItem(i, j, QTableWidgetItem(text))
        self.table.setSortingEnabled(True)

    def received(self, rows, warning):
        if self.cancelled.is_set():
            return
        if rows is None:
            self.status.setText(('Elenco salvato · ' if self.cached else '') + warning)
            return
        self.cached = rows
        self.render(rows)
        self.settings.setValue('snapshot', json.dumps(rows, ensure_ascii=False))
        self.settings.sync()
        self.status.setText(f'{len(rows)} firmware pubblicati · ' + (warning or 'Elenco aggiornato da GitHub.'))
