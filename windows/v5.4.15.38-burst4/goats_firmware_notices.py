"""Signed catalog checks after login; no USB or automatic firmware writes."""
from threading import Thread
from pathlib import Path
from hashlib import sha256

from PySide6.QtCore import QObject, QSettings, Qt, Signal
from PySide6.QtWidgets import QLabel, QMessageBox, QPushButton

from goats_firmware_history import History, owned_devices, release_number
from goats_firmware_usb import (CATALOG_ROOT, DOWNLOAD_VERSIONS, MODELS,
                                fetch_package_file, require_identity_release, load_firmware)
import goats_firmware_catalog as catalog

MODEL_NAMES = {'GUITION_43': 'Guition 4.3', 'RLCD_MONO_42': 'RLCD 4.2 monocromatico'}


def check_catalogs(devices):
    entries, errors = {}, []
    # Osptek wiring is verified over USB. The registry alone does not attest
    # a pinout and cannot be used to advertise a compatible update.
    for model in sorted({d.firmware_model for d in devices} & MODEL_NAMES.keys()):
        channel = 'pitwall' if model == 'RLCD_MONO_42' else 'standard'
        try:
            data = fetch_package_file(f'{CATALOG_ROOT}/{model}/{channel}/catalog.json', catalog.MAX_CATALOG_BYTES)
            entry = catalog.verify_catalog(data, model, MODELS[model][1], DOWNLOAD_VERSIONS[model], channel)
            require_identity_release(model, entry['version'])
            entries[model] = entry
        except Exception:
            # Never include network responses, account tokens or arbitrary remote text in the UI.
            errors.append(MODEL_NAMES[model])
        # Included official images are pinned by the USB backend's approved SHA-256.
        bundled_version = {'GUITION_43': '1.0.23', 'RLCD_MONO_42': 'RC3.9.6-PitWall'}[model]
        manifest = Path(__file__).with_name('firmware') / f'GOATS-{model}-{bundled_version}.json'
        try:
            version, image = load_firmware(model, manifest)
            if model not in entries or release_number(version) > release_number(entries[model]['version']):
                entries[model] = dict(model=model, channel=channel, version=version,
                    sha256=sha256(image).hexdigest(), source='bundled')
        except (OSError, ValueError, KeyError):
            pass
    return entries, errors


class FirmwareNotices(QObject):
    ready = Signal(int, object, object)

    def __init__(self, window, layout):
        super().__init__(window)
        self.window, self.account = window, window.goats_account
        self.history = History(QSettings('GOATS', 'FirmwareHistory'))
        self.shown = set()
        self.dialog = None
        self.banner = QLabel('Accedi ad Account GOATS per verificare i nuovi firmware.')
        self.banner.setTextFormat(Qt.PlainText)
        self.banner.setWordWrap(True)
        self.check_button = QPushButton('Verifica nuovi firmware')
        self.history_button = QPushButton('Storico download e installazioni')
        for widget in (self.banner, self.check_button, self.history_button):
            layout.addWidget(widget)
        self.check_button.clicked.connect(self.check)
        self.history_button.clicked.connect(self.show_history)
        self.account.changed.connect(self.changed)
        self.ready.connect(self.received)
        self.changed()

    def valid(self):
        return self.account.is_logged_in() and self.account.registry_valid

    def changed(self):
        if self.dialog:
            self.dialog.close()
            self.dialog = None
        valid = self.valid()
        self.check_button.setEnabled(valid)
        self.history_button.setEnabled(valid)
        if not valid:
            self.banner.setText('Accedi e aggiorna il registro per verificare i firmware.')
            if not self.account.is_logged_in():
                self.shown.clear()
            return
        self.check()

    def check(self):
        if not self.valid():
            return
        devices = owned_devices(self.account.rows, self.account.session[1])
        epoch = self.account.epoch
        self.check_button.setEnabled(False)
        self.banner.setText('Verifica dei cataloghi firmati e dei firmware ufficiali inclusi…')
        def worker():
            entries, errors = check_catalogs(devices)
            try:
                self.ready.emit(epoch, entries, errors)
            except RuntimeError:
                pass
        Thread(target=worker, daemon=True).start()

    def received(self, epoch, entries, errors):
        if epoch != self.account.epoch or not self.valid():
            return
        self.check_button.setEnabled(True)
        project, uid = self.account.active_project[0], self.account.session[1]
        lines, fresh = [], []
        try:
            for device in owned_devices(self.account.rows, uid):
                entry = entries.get(device.firmware_model)
                if not entry or not self.history.needs_update(project, uid, device, entry):
                    continue
                text = f"{MODEL_NAMES[device.firmware_model]} · {device.serial}: {entry['version']}"
                if entry.get('source') == 'bundled':
                    text += ' (incluso nel Manager)'
                lines.append(text)
                key = (project, uid, device.mac, entry['channel'], entry['sha256'])
                if key not in self.shown:
                    fresh.append(text)
                    self.shown.add(key)
        except ValueError as exc:
            self.banner.setText(str(exc))
            return
        message = ('Firmware disponibile:\n' + '\n'.join(lines) +
                   '\nApri Firmware USB per identificare il laptimer e verificare la versione installata.'
                   if lines else 'Nessun nuovo firmware nei cataloghi verificati per i tuoi laptimer.')
        if errors and not entries:
            message = 'Verifica firmware non completata. Nessun aggiornamento annunciato.'
        elif not owned_devices(self.account.rows, uid):
            message = 'Nessun laptimer associato e abilitato agli aggiornamenti.'
        if errors:
            message += '\nCatalogo non verificabile: ' + ', '.join(errors) + '. Riprova più tardi.'
        self.banner.setText(message)
        if fresh:
            self.dialog = QMessageBox(QMessageBox.Information, 'Firmware GOATS disponibile',
                '\n'.join(fresh) + '\n\nLa versione installata verrà verificata via USB prima di aggiornare.',
                QMessageBox.Ok, self.window)
            self.dialog.setEscapeButton(QMessageBox.Ok)
            self.dialog.setTextFormat(Qt.PlainText)
            open_page = self.dialog.addButton('Apri Firmware USB', QMessageBox.ActionRole)
            open_page.clicked.connect(lambda: self.window.show_page(9))
            self.dialog.setAttribute(Qt.WA_DeleteOnClose)
            # Keep a live wrapper only until closed (also handles account changes).
            self.dialog.finished.connect(lambda: setattr(self, 'dialog', None))
            self.dialog.open()

    def record(self, context, identity, version, digest, state):
        try:
            self.history.record(context['base'], context['session'][1], identity, version, digest, state)
            if self.valid() and self.account.session[1] == context['session'][1] and self.account.active_project[0] == context['base']:
                self.banner.setText(('Installazione verificata' if state == 'installed' else 'Download verificato')
                                    + f': {identity.serial} · {version}. Ricevuta salvata nello storico.')
        except ValueError as exc:
            self.banner.setText(str(exc))

    def show_history(self):
        if not self.valid():
            return
        try:
            rows = self.history.rows(self.account.active_project[0], self.account.session[1])
            lines = [f"{r.get('at', '')} · {r.get('serial', '')} · {r.get('version', '')} · " +
                     ('Installato e verificato' if r.get('state') == 'installed' else 'Scaricato') for r in reversed(rows)]
            text = '\n'.join(lines) or 'Nessun download o installazione registrato su questo PC.'
        except ValueError as exc:
            text = str(exc)
        box = QMessageBox(QMessageBox.Information, 'Storico firmware su questo PC',
                          'Download e installazioni del tuo account.', QMessageBox.Ok, self.window)
        box.setDetailedText(text)
        box.setTextFormat(Qt.PlainText)
        box.exec()
