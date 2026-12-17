"""Read-only firmware panel embedded in Account GOATS."""
from datetime import datetime
import json
import re
from pathlib import Path
from threading import Event, Thread

from PySide6.QtCore import QSettings, Qt, Signal
from PySide6.QtWidgets import (QAbstractItemView, QComboBox, QHeaderView, QHBoxLayout,
                              QLabel, QPushButton, QTableWidget, QTableWidgetItem, QVBoxLayout, QWidget)

from goats_firmware_inventory import MODELS, VERSION, fetch_inventory, order, valid_date


def snapshot(settings):
    sources = [settings.value('snapshot_visible_v34', '')]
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


def changelog(row):
    try:
        data = json.loads(Path(__file__).with_name('firmware_changelogs.json').read_text(encoding='utf-8'))
        notes = data.get(row['model'], {}).get(row['version'], {}).get('notes', [])
        if isinstance(notes, list) and notes and all(isinstance(n, str) for n in notes):
            return ' '.join(notes)
    except (OSError, ValueError, TypeError, AttributeError):
        pass
    return 'Note di rilascio non disponibili.'


class FirmwareInventoryPanel(QWidget):
    loaded = Signal(object, str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName('accountFirmwareInventory')
        self.cancelled = Event()
        cancelled = self.cancelled
        self.destroyed.connect(lambda *_: cancelled.set())
        self.settings = QSettings('GOATS', 'FirmwareInventory')
        self.cached = snapshot(self.settings)
        self.started = False
        self.loading = False
        self.message = 'Elenco salvato.'
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(QLabel('Firmware disponibili'))
        controls = QHBoxLayout()
        controls.addWidget(QLabel('Modello LapTimer'))
        self.model = QComboBox()
        self.model.setObjectName('firmwareModelFilter')
        self.model.setAccessibleName('Filtra firmware per modello LapTimer')
        self.model.addItem('Tutti i modelli', None)
        for code, name in MODELS.items():
            self.model.addItem(name, code)
        controls.addWidget(self.model, 1)
        self.refresh_button = QPushButton('Aggiorna elenco firmware')
        self.refresh_button.clicked.connect(self.refresh)
        controls.addWidget(self.refresh_button)
        layout.addLayout(controls)
        self.status = QLabel()
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(['Modello LapTimer', 'Versione', 'Variante', 'Data rilascio (UTC)', 'Pacchetto', 'Novità'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setMinimumHeight(140)
        layout.addWidget(self.table, 1)
        self.details = QLabel('Seleziona un firmware per leggere il changelog.')
        self.details.setTextFormat(Qt.PlainText)
        self.details.setWordWrap(True)
        layout.addWidget(self.details)
        explanation = QLabel('Versioni selezionate e nuovi firmware firmati. '
            'La data indica l’ultima pubblicazione del binario nel repository (UTC). '
            'Compatibilità e disponibilità USB sono verificate prima di aggiornare.')
        explanation.setWordWrap(True)
        explanation.setTextFormat(Qt.PlainText)
        layout.addWidget(explanation)
        self.model.currentIndexChanged.connect(self.render)
        self.table.itemSelectionChanged.connect(self.show_changelog)
        self.loaded.connect(self.received)
        self.render()

    def showEvent(self, event):
        super().showEvent(event)
        if not self.started:
            self.refresh()

    def refresh(self):
        if self.loading or self.cancelled.is_set():
            return
        self.started = self.loading = True
        self.refresh_button.setEnabled(False)
        self.message = 'Aggiornamento elenco da GitHub…'
        self.render()
        cached = list(self.cached)
        def worker():
            try:
                rows, warning = fetch_inventory(cached, self.cancelled.is_set)
            except Exception:
                rows, warning = None, 'Elenco online non disponibile. Riprova più tardi.'
            if not self.cancelled.is_set():
                try:
                    self.loaded.emit(rows, warning)
                except RuntimeError:
                    pass  # The Account page was destroyed during a request.
        Thread(target=worker, daemon=True).start()

    def render(self, *_):
        selected = self.model.currentData()
        rows = [r for r in self.cached if selected is None or r['model'] == selected]
        self.table.setSortingEnabled(False)
        self.table.clearContents()
        self.table.setRowCount(len(rows))
        self.table.setColumnHidden(0, selected is not None)
        for i, row in enumerate(sorted(rows, key=order)):
            date = row.get('published_at')
            display_date = (datetime.fromisoformat(date[:-1] + '+00:00').strftime('%Y-%m-%d %H:%M')
                            if valid_date(date) else 'Non disponibile')
            package = 'Immagine completa' if row['path'].endswith('.factory.bin') else 'Binario applicativo'
            if row['path'].startswith('windows/'):
                package = 'Incluso nel Manager'
            changes = changelog(row)
            for j, text in enumerate((MODELS[row['model']], row['version'],
                    'PitWall' if row['channel'] == 'pitwall' else 'Standard', display_date, package, changes)):
                item = QTableWidgetItem(text)
                item.setToolTip(text)
                self.table.setItem(i, j, item)
        self.table.setSortingEnabled(True)
        self.details.setText('Seleziona un firmware per leggere il changelog.')
        self.status.setText(f'{len(rows)} di {len(self.cached)} firmware · ' + self.message)

    def show_changelog(self):
        row = self.table.currentRow()
        item = self.table.item(row, 5) if row >= 0 else None
        if item:
            self.details.setText(self.table.item(row, 1).text() + ' · ' + item.text())

    def received(self, rows, warning):
        if self.cancelled.is_set():
            return
        self.loading = False
        self.refresh_button.setEnabled(True)
        if rows is None:
            self.message = ('Elenco salvato · ' if self.cached else '') + warning
        else:
            self.cached = rows
            self.settings.setValue('snapshot_visible_v34', json.dumps(rows, ensure_ascii=False))
            self.settings.sync()
            self.message = warning or 'Elenco aggiornato da GitHub.'
        self.render()
