"""Optional account and registration; firmware access also uses the client policy."""
import re
import sys
from goats_credentials import vault
import json
from pathlib import Path
from threading import Thread
from uuid import UUID
from time import monotonic

import requests
from PySide6.QtCore import QSettings, Signal, Qt, QTimer
from PySide6.QtWidgets import (QInputDialog, QMessageBox, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QCheckBox, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)
from goats_device_identity import Identity, read_device_identity, synchronize_device
from goats_update_access import Access


def project_url(value):
    match = re.fullmatch(r'(?:https://)?([a-z0-9]{20})(?:\.supabase\.co/?)?', value.strip().lower())
    if not match:
        match = re.fullmatch(r'https://supabase.com/dashboard/project/([a-z0-9]{20})(?:/.*)?', value.strip())
    if not match:
        raise ValueError('Controlla il Project URL Supabase.')
    return 'https://' + match[1] + '.supabase.co'


def connection(settings):
    config = Path(__file__).with_name('goats_project.json')
    if config.exists():
        data = json.loads(config.read_text(encoding='utf-8-sig'))
        base, key = data['project'], data['publishable']
    else:
        base, key = settings.value('project', ''), settings.value('publishable', '')
    if not isinstance(base, str) or not isinstance(key, str) or not re.fullmatch(
            r'sb_publishable_[a-zA-Z0-9_-]+', key):
        raise ValueError('Configurazione GOATS assente o non valida.')
    return project_url(base), key


def fetch(base, key, session=None, credentials=None):
    def call(path, body=None):
        headers = {'apikey': key}
        if session:
            headers['Authorization'] = 'Bearer ' + session[0]
        r = requests.request('POST' if body is not None else 'GET', base + path,
                             headers=headers, json=body, timeout=(6, 18), allow_redirects=False)
        if r.status_code != 200:
            raise RuntimeError('Accesso non riuscito. Verifica progetto, chiave e credenziali.'
                               if path.startswith('/auth') else
                               'Sessione scaduta o registro non disponibile. Accedi di nuovo.')
        return r.json()

    if session is None:
        auth = call('/auth/v1/token?grant_type=password', credentials)
        session = (auth['access_token'], str(UUID(auth['user']['id'])), auth['user']['email'])
    admin = call('/rest/v1/rpc/goats_admin', {}) is True
    rows = []
    while True:
        path = '/rest/v1/goats_rlcd?select=*&order=serial&limit=100'
        if not admin:
            path += '&owner_id=eq.' + session[1]
        batch = call(path + '&offset=' + str(len(rows)))
        if not isinstance(batch, list):
            raise ValueError()
        rows.extend(item for item in batch if admin or item['owner_id'] == session[1])
        if len(batch) < 100:
            break
        if not admin and len(rows) % 100:
            raise ValueError()
    return session, admin, rows


def signup(base, key, credentials):
    r = requests.post(base + '/auth/v1/signup', headers={'apikey': key}, json=credentials,
                      allow_redirects=False, timeout=(6, 18))
    if r.status_code not in (200, 201):
        raise RuntimeError('Iscrizione non riuscita. Controlla email, password e abilitazione iscrizioni in Supabase.')
    return 'Richiesta inviata. Se richiesto, conferma l’email prima di accedere.'


def exchange(link, command):
    link.write((command + '\n').encode('ascii'))
    line = link.readline(128).decode('ascii', errors='replace').strip()
    if line == 'GID_ERR MENU':
        raise RuntimeError('Apri MENU → INFO DISPOSITIVO sul LapTimer e lascia la pagina aperta durante la registrazione.')
    if line.startswith('GID_ERR'):
        raise RuntimeError('Errore RLCD ' + line + '. Controlla la memoria e il seriale. Nessuna associazione effettuata.')
    return line


def identify(link):
    line = exchange(link, 'GID_GET')
    match = re.fullmatch(r'GID_DATA R42 ([0-9A-F]{12}) (?:(GOATS-R42-[0-9]{6}) (DEV|BETA|PRODUCTION)|- -)', line)
    if not match:
        raise RuntimeError('Risposta USB non valida. Chiudi il pannello web, verifica la COM e usa RC3.9.6-PitWall in modalità normale.')
    return match.groups()


def read_identity(port):
    import serial
    with serial.Serial(port, 115200, timeout=3, write_timeout=2) as link:
        link.reset_input_buffer()
        return identify(link)[:2]


def synchronize(port, mac, number, category):
    import serial
    if not re.fullmatch('GOATS-R42-[0-9]{6}', number) or category not in ('DEV', 'BETA', 'PRODUCTION'):
        raise RuntimeError('Controlla seriale e categoria nel registro.')
    with serial.Serial(port, 115200, timeout=3, write_timeout=2) as link:
        link.reset_input_buffer()
        if identify(link) != (mac, None, None):
            raise RuntimeError('Identità cambiata. Ripeti la lettura USB.')
        data = f'{mac} {number} {category}'
        if exchange(link, 'GID_SET ' + data) != 'GID_OK ' + data or identify(link) != (mac, number, category):
            raise RuntimeError('Scrittura non confermata. Ripeti la lettura prima di registrare.')
    return mac, number


def claim(base, key, session, port, identity, code):
    if read_identity(port) != identity:
        raise RuntimeError('Il dispositivo è cambiato. Ripeti la lettura.')
    return submit_claim(base, key, session, identity, code)


def submit_claim(base, key, session, identity, code):
    mac, serial = identity
    r = requests.post(base + '/rest/v1/rpc/goats_claim', headers={
        'apikey': key, 'Authorization': 'Bearer ' + session[0]},
        json={'p_serial': serial, 'p_mac': mac, 'p_code': code},
        timeout=(6, 18), allow_redirects=False)
    if r.status_code not in (200, 204):
        raise RuntimeError('Attivazione non riuscita. Controlla il codice, la sessione e lo stato del dispositivo.')
    return 'Associazione completata.'


def claim_touch(base, key, session, port, model, number, code):
    from goats_firmware_usb import read_touch_mac
    mac = read_touch_mac(port, model)
    return submit_claim(base, key, session, (mac, number), code)


class Account(QWidget):
    finished = Signal(int, object, str)
    changed = Signal()

    def __init__(self):
        super().__init__()
        self.settings = QSettings('GOATS', 'RLCD')
        self.epoch = 0
        self.finished.connect(self.received)
        layout = QVBoxLayout(self)
        self.login = QWidget()
        form = QVBoxLayout(self.login)
        form.addWidget(QLabel('Accedi a GOATS Racing con la tua email e password.'))
        self.email = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        for field, name in ((self.email, 'Nome utente (email)'), (self.password, 'Password')):
            field.setPlaceholderText(name)
            field.setAccessibleName(name)
            form.addWidget(field)
        self.remember = QCheckBox("Ricorda accesso su questo PC Windows")
        self.remember.setVisible(sys.platform == "win32")
        form.addWidget(self.remember)
        button = QPushButton('Accedi')
        button.clicked.connect(self.start)
        self.password.returnPressed.connect(self.start)
        form.addWidget(button)
        create = QPushButton("Crea account")
        create.clicked.connect(self.register)
        form.addWidget(create)
        layout.addWidget(self.login)
        self.status = QLabel()
        self.status.setTextFormat(Qt.PlainText)
        self.status.setWordWrap(True)
        layout.addWidget(self.status)
        bar = QHBoxLayout()
        self.scope = QCheckBox('Registro amministratore · includi tutti')
        self.scope.toggled.connect(self.render)
        self.refresh = QPushButton('Aggiorna elenco')
        self.refresh.clicked.connect(self.start)
        self.associate = QPushButton("Registra LapTimer via USB")
        self.associate.clicked.connect(self.activate)
        self.exit = QPushButton('Esci')
        self.exit.clicked.connect(lambda: self.logout())
        for widget in (self.scope, self.refresh, self.associate, self.exit):
            bar.addWidget(widget)
        layout.addLayout(bar)
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(['Seriale', 'MAC', 'Categoria', 'Associazione', 'Emissione', 'Modello', 'Firmware'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table, 1)
        from goats_firmware_inventory_ui import FirmwareInventoryPanel
        self.firmware_inventory = FirmwareInventoryPanel(self)
        layout.addWidget(self.firmware_inventory, 2)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(lambda: self.logout(False))
        self.logout(False)
        self.firmware_inventory.refresh()
        if sys.platform == 'win32':
            QTimer.singleShot(0, self.restore_login)

    def restore_login(self):
        if self.epoch != 1 or self.email.text() or self.password.text():
            return
        try:
            base, _ = connection(self.settings)
            saved = vault(base, 'read')
        except Exception:
            return
        if saved:
            self.remember.setChecked(True)
            self.email.setText(saved['email'])
            self.password.setText(saved['password'])
            self.start()

    def logout(self, forget=True):
        self.pending_save = None
        self.remember.setChecked(False)
        failed = False
        if forget and getattr(self, 'active_project', None):
            try:
                vault(self.active_project[0], 'delete')
            except Exception:
                failed = True
        self.completed = False
        self.epoch += 1
        self.timer.stop()
        self.session, self.rows = None, []
        self.registry_valid = False
        self.session_deadline = 0
        self.table.setRowCount(0)
        self.scope.setChecked(False)
        for widget in (self.table, self.scope, self.refresh, self.associate, self.exit):
            widget.hide()
        self.password.clear()
        self.login.setEnabled(True)
        self.login.show()
        self.status.setText('Il Manager resta utilizzabile senza accesso.')
        if failed:
            self.status.setText('Rimuovi la voce GOATS-RT-Manager in Gestione credenziali Windows.')
        self.changed.emit()

    def is_logged_in(self):
        return bool(self.session and monotonic() < self.session_deadline)

    def firmware_context(self, identity=None):
        if not self.is_logged_in() or not self.registry_valid:
            raise ValueError('Accedi e aggiorna il registro prima di identificare il LapTimer.')
        return Access(*self.active_project, tuple(self.session), identity)

    def offer_registration(self):
        if not self.is_logged_in() or any(r.get('owner_id') == self.session[1] for r in self.rows):
            return
        epoch = self.epoch
        dialog = QMessageBox(self)
        dialog.setWindowTitle('Registra il tuo LapTimer')
        dialog.setText('Non hai dispositivi associati. Puoi registrare ora un RLCD mono o Guition, oppure continuare e tornare qui più tardi.')
        now = dialog.addButton('Registra ora', QMessageBox.AcceptRole)
        dialog.addButton('Più tardi', QMessageBox.RejectRole)
        dialog.exec()
        if dialog.clickedButton() == now and self.epoch == epoch and self.is_logged_in():
            self.activate()

    def register(self):
        if not self.email.text().strip() or not self.password.text():
            self.status.setText('Inserisci email e password per creare un account.')
            return
        if QMessageBox.question(self, 'Crea account', 'Richiedere un account per ' +
                                self.email.text().strip() + '?') == QMessageBox.Yes:
            self.start(registering=True)

    def activate(self):
        from serial.tools.list_ports import comports
        ports = [p.device for p in comports()]
        if not ports:
            self.status.setText('Nessuna porta disponibile. Collega il LapTimer.')
            return
        port, ok = QInputDialog.getItem(self, 'LapTimer · Sessione ferma', 'Porta USB del LapTimer', ports, 0, False)
        if not ok or not self.is_logged_in():
            return
        self.start(usb=(port,))

    def confirm_device(self, port, identity):
        session = self.session
        mac, number = identity.mac, identity.serial
        row = next((r for r in self.rows if r['mac'] == mac), None)
        if row and row.get('model') != identity.model:
            self.status.setText('Modello USB diverso dal registro. Operazione interrotta.')
            return
        if not number:
            if not row:
                self.status.setText('Seriale assente. Chiedi all’amministratore di sincronizzare il MAC ' + mac + '.')
                return
            try:
                Identity(identity.model, mac, row.get('serial'), row.get('category'))
                if not row.get('serial'):
                    raise ValueError()
            except ValueError:
                self.status.setText('Seriale o categoria mancanti/non validi nel registro. Nessuna scrittura eseguita.')
                return
            prompt = (f"Apri Info dispositivo (Guition: IMPOSTAZIONI → INFO, Osptek: MENU → INFO GPS), a sessione ferma.\n"
                      f"Scrivere {row['serial']} ({row['category']}) sul dispositivo {mac}?\n"
                      "Il codice di attivazione verrà richiesto separatamente.")
            if QMessageBox.question(self, 'Sincronizza seriale', prompt) == QMessageBox.Yes and self.session == session:
                self.start(usb=(port, identity, row['serial'], row['category']))
            else:
                self.status.setText('Sincronizzazione annullata.')
            return
        if row and row['serial'] != number:
            self.status.setText('Il seriale non corrisponde al registro. Scrittura e associazione interrotte.')
            return
        if row and row['owner_id']:
            self.status.setText(number + (' già associato al tuo account.' if row['owner_id'] == session[1]
                                          else ' già associato a un altro account.'))
            return
        code, ok = QInputDialog.getText(self, 'Associa dispositivo',
            f'Conferma {number} per {session[2]} inserendo il codice monouso',
            QLineEdit.Password)
        if not ok:
            self.status.setText(f'{number} presente sul dispositivo. Associazione annullata, codice non utilizzato.')
            return
        if self.session == session:
            if not re.fullmatch('[a-fA-F0-9]{32}', code.strip()):
                self.status.setText('Inserisci il codice completo di 32 caratteri.')
                return
            self.start(usb=(port, identity, code.strip()))

    def start(self, checked=False, *, registering=False, usb=None):
        try:
            if self.session:
                base, key = self.active_project
            else:
                base, key = connection(self.settings)
                self.active_project = base, key
        except (ValueError, KeyError, TypeError, OSError):
            self.status.setText('Progetto GOATS non configurato. Usa il pacchetto preparato dall’amministratore.')
            return
        if not self.session and (not self.email.text().strip() or not self.password.text()):
            self.status.setText('Inserisci email e password.')
            return
        credentials = {'email': self.email.text().strip(), 'password': self.password.text()}
        self.password.clear()
        self.epoch += 1
        session, epoch = self.session, self.epoch
        self.pending_save = None
        if session is None and not registering and usb is None:
            self.pending_save = (base, credentials if self.remember.isChecked() else None)
        if usb is None:
            self.registry_valid = False
        self.changed.emit()
        self.login.setEnabled(False)
        self.refresh.setEnabled(False)
        self.associate.setEnabled(False)
        self.status.setText('Operazione in corso…')

        def worker():
            def ensure_current():
                if self.epoch != epoch or self.session != session:
                    raise RuntimeError('Sessione cambiata: operazione annullata.')
            try:
                error = ''
                if registering:
                    result = signup(base, key, credentials)
                elif usb and len(usb) == 1:
                    result = (usb[0], read_device_identity(usb[0]))
                elif usb and len(usb) == 5:
                    result = claim_touch(base, key, session, *usb[:4])
                elif usb and len(usb) == 4:
                    ensure_current()
                    result = (usb[0], synchronize_device(*usb, ensure_current=ensure_current))
                elif usb:
                    port, identity, code = usb
                    if read_device_identity(port) != identity:
                        raise RuntimeError('Dispositivo cambiato. Ripeti la lettura USB.')
                    ensure_current()
                    result = submit_claim(base, key, session, (identity.mac, identity.serial), code)
                else:
                    result = fetch(base, key, session, credentials)
            except RuntimeError as exc:
                result, error = None, str(exc)
            except requests.RequestException:
                result, error = None, 'Errore di rete. Aggiorna il registro prima di riprovare.'
            except OSError:
                result, error = None, 'Porta USB non disponibile. Chiudi il pannello web e le altre applicazioni collegate alla COM.'
            except Exception:
                result, error = None, 'Connessione non riuscita. Controlla rete e configurazione Supabase.'
            try:
                self.finished.emit(epoch, result, error)
            except RuntimeError:
                pass  # Window closed while the request was in flight.
        Thread(target=worker, daemon=True).start()

    def received(self, epoch, result, error):
        if epoch != self.epoch:
            return
        pending, self.pending_save = self.pending_save, None
        self.associate.setEnabled(True)
        self.refresh.setEnabled(True)
        self.login.setEnabled(True)
        if isinstance(result, str):
            self.status.setText(result)
            if self.session:
                self.completed = True
                self.start()
            return
        if isinstance(result, tuple) and len(result) == 2:
            self.status.setText("Verifica il seriale prima di confermare.")
            self.confirm_device(*result)
            return
        if error:
            self.changed.emit()
            self.status.setText(error)
            return
        first = self.session is None
        self.session, admin, self.rows = result
        if first and pending:
            base, creds = pending
            try:
                vault(base, 'save' if creds else 'delete', creds)
            except Exception:
                QMessageBox.warning(self, 'Account', 'Impossibile aggiornare Gestione credenziali Windows.')
        self.login.hide()
        self.scope.setVisible(admin)
        if first or not admin:
            self.scope.setChecked(admin)
        self.refresh.setEnabled(True)
        for widget in (self.refresh, self.associate, self.exit, self.table):
            widget.show()
        self.registry_valid = True
        if first:
            self.session_deadline = monotonic() + 55 * 60
            self.timer.start(55 * 60 * 1000)
        self.changed.emit()
        self.render()
        if first:
            QTimer.singleShot(0, self.offer_registration)
        if self.completed:
            self.completed = False
            self.status.setText('Associazione completata · ' + self.status.text())

    def render(self):
        if not self.session:
            return
        _, uid, email = self.session
        all_devices = self.scope.isChecked()
        rows = [r for r in self.rows if all_devices or r['owner_id'] == uid]
        title = 'Registro amministratore' if all_devices else 'I miei dispositivi'
        self.status.setText(f'{email} · {title} ({len(rows)})' + ('' if rows else ' · Nessun dispositivo'))
        self.table.setRowCount(len(rows))
        for i, row in enumerate(rows):
            owner = row['owner_id']
            state = 'Mio' if owner == uid else ('Altro utente' if owner else 'Da registrare')
            name = {'R42':'RLCD mono', 'G43':'Guition 4.3', 'T42':'Osptek touch'}.get(row.get('model','R42'), '—')
            permission = {True:'Abilitato', False:'Disabilitato'}.get(row.get('firmware_enabled'), '—')
            values = (row['serial'], row['mac'], row['category'] or '—', state, row['created_at'][:10], name, permission)
            for j, value in enumerate(values):
                self.table.setItem(i, j, QTableWidgetItem(value))
