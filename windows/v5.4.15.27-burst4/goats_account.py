"""Optional Supabase account. All authorizations are enforced by RLS and RPC."""
import re
from threading import Thread
from uuid import UUID

import requests
from PySide6.QtCore import QSettings, Signal, Qt, QTimer
from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QCheckBox, QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView)


def project_url(value):
    match = re.fullmatch(r'(?:https://)?([a-z0-9]{20})(?:\.supabase\.co/?)?', value.strip().lower())
    if not match:
        match = re.fullmatch(r'https://supabase.com/dashboard/project/([a-z0-9]{20})(?:/.*)?', value.strip())
    if not match:
        raise ValueError('Controlla il Project URL Supabase.')
    return 'https://' + match[1] + '.supabase.co'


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
        path = '/rest/v1/goats_rlcd?select=serial,mac,category,owner_id,created_at&order=serial&limit=100'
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


class Account(QWidget):
    finished = Signal(int, object, str)

    def __init__(self):
        super().__init__()
        self.settings = QSettings('GOATS', 'RLCD')
        self.epoch = 0
        self.finished.connect(self.received)
        layout = QVBoxLayout(self)
        self.login = QWidget()
        form = QVBoxLayout(self.login)
        form.addWidget(QLabel('Usa il progetto GOATS Racing e il tuo utente Supabase Authentication.'))
        self.url = QLineEdit(self.settings.value('project', ''))
        self.key = QLineEdit(self.settings.value('publishable', ''))
        self.email = QLineEdit()
        self.password = QLineEdit()
        self.password.setEchoMode(QLineEdit.Password)
        for field, name in zip((self.url, self.key, self.email, self.password),
                               ('Project URL o riferimento', 'Publishable key', 'Email', 'Password')):
            field.setPlaceholderText(name)
            form.addWidget(field)
        self.remember = QCheckBox('Ricorda solo URL e chiave pubblica su questo PC')
        self.remember.setChecked(bool(self.url.text()))
        self.remember.toggled.connect(self.remember_changed)
        form.addWidget(self.remember)
        button = QPushButton('Accedi')
        button.clicked.connect(self.start)
        self.password.returnPressed.connect(self.start)
        form.addWidget(button)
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
        self.exit = QPushButton('Esci')
        self.exit.clicked.connect(self.logout)
        for widget in (self.scope, self.refresh, self.exit):
            bar.addWidget(widget)
        layout.addLayout(bar)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(['Seriale', 'MAC', 'Categoria', 'Associazione', 'Emissione'])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        layout.addWidget(self.table)
        self.timer = QTimer(self)
        self.timer.setSingleShot(True)
        self.timer.timeout.connect(self.logout)
        self.logout()

    def remember_changed(self, enabled):
        if not enabled:
            for field in ('project', 'publishable'):
                self.settings.remove(field)

    def logout(self):
        self.epoch += 1
        self.timer.stop()
        self.session, self.rows = None, []
        self.table.setRowCount(0)
        self.scope.setChecked(False)
        for widget in (self.table, self.scope, self.refresh, self.exit):
            widget.hide()
        self.password.clear()
        self.login.setEnabled(True)
        self.login.show()
        self.status.setText('Il Manager resta utilizzabile senza accesso.')

    def start(self):
        try:
            base = project_url(self.url.text())
        except ValueError as exc:
            self.status.setText(str(exc))
            return
        key = self.key.text().strip()
        if not re.fullmatch(r'sb_publishable_[a-zA-Z0-9_-]+', key):
            self.status.setText('Usa la chiave pubblica sb_publishable_ del progetto.')
            return
        credentials = {'email': self.email.text().strip(), 'password': self.password.text()}
        self.password.clear()
        session, epoch = self.session, self.epoch
        self.login.setEnabled(False)
        self.refresh.setEnabled(False)
        self.status.setText('Lettura del registro…')

        def worker():
            try:
                result, error = fetch(base, key, session, credentials), ''
            except RuntimeError as exc:
                result, error = None, str(exc)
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
        if error:
            self.logout()
            self.status.setText(error)
            return
        first = self.session is None
        self.session, admin, self.rows = result
        if self.remember.isChecked():
            self.settings.setValue('project', project_url(self.url.text()))
            self.settings.setValue('publishable', self.key.text().strip())
        self.login.hide()
        self.scope.setVisible(admin)
        if first or not admin:
            self.scope.setChecked(admin)
        self.refresh.setEnabled(True)
        for widget in (self.refresh, self.exit, self.table):
            widget.show()
        self.timer.start(55 * 60 * 1000)
        self.render()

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
            values = (row['serial'], row['mac'], row['category'] or '—', state, row['created_at'][:10])
            for j, value in enumerate(values):
                self.table.setItem(i, j, QTableWidgetItem(value))
