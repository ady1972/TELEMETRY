"""Firmware update page for the Windows Manager."""

from pathlib import Path
import sys
import json
from hashlib import sha256

from goats_firmware_notices import FirmwareNotices
from goats_firmware_releases_ui import ReleaseLoader
from goats_firmware_changelogs import notes_for

from PySide6.QtCore import QProcess, QStandardPaths, Qt
from PySide6.QtGui import QFontDatabase, QTextCursor
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QLabel, QLineEdit, QMessageBox, QPushButton, QTextEdit, QWidget, QHBoxLayout,
    QVBoxLayout, QGridLayout, QSplitter, QScrollArea,
)
from serial.tools.list_ports import comports

from goats_firmware_usb import load_firmware, supports_usb_reset
from goats_device_identity import Identity
from goats_firmware_catalog import channel_for_version
from goats_update_access import validate_owned_row


MODEL_NAMES = {"GUITION_43": "Guition 4.3", "RLCD_MONO_42": "RLCD 4.2 monocromatico",
               "OSPTEK_TOUCH_42": "Osptek RLCD 4.2 touch a colori"}


def populate_update_page(window, layout):
    notice_area = QWidget()
    notice_layout = QVBoxLayout(notice_area)
    notice_layout.setContentsMargins(0, 0, 0, 0)
    notices = FirmwareNotices(window, notice_layout)
    notice_actions = QHBoxLayout()
    for button in (notices.check_button, notices.history_button):
        notice_layout.removeWidget(button)
        notice_actions.addWidget(button)
    notice_layout.addLayout(notice_actions)
    layout.addWidget(notice_area)
    window.firmware_notices = notices
    port = QComboBox()
    port.setMinimumContentsLength(12)
    port.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    refresh = QPushButton("Aggiorna elenco porte")
    boot_detect = QPushButton("Leggi identità e verifica account")
    restart = QPushButton("Riavvia laptimer")
    model_label = QLabel()
    model_label.setWordWrap(True)
    version_row = QWidget()
    version_layout = QGridLayout(version_row)
    version_layout.setContentsMargins(0, 0, 0, 0)
    versions = QComboBox()
    versions.setAccessibleName('Versione firmware da installare')
    versions.addItem('Ultima versione dal catalogo', None)
    releases_refresh = QPushButton('Rileggi versioni')
    versions.setMinimumContentsLength(10)
    versions.setSizeAdjustPolicy(QComboBox.AdjustToMinimumContentsLengthWithIcon)
    version_layout.addWidget(QLabel('Versione da installare'), 0, 0, 1, 2)
    version_layout.addWidget(versions, 1, 0)
    version_layout.addWidget(releases_refresh, 1, 1)
    version_layout.setColumnStretch(0, 1)
    release_loader = ReleaseLoader(window)
    window.firmware_release_loader = release_loader
    release_request = 0
    releases_loading = False

    variant = QComboBox()
    variant.setAccessibleName("Variante firmware")
    variant.addItem("Firmware standard", "standard")
    variant.addItem("Firmware PitWall", "pitwall")
    variant.addItem("Nuovo cablaggio · PINOUT_V2", "pinout-v2")
    variant.addItem("Osptek N16R8 PitWall", "n16r8")
    package = QLineEdit()
    package.setReadOnly(True)
    package.setPlaceholderText("File firmware")
    package_version = QLabel()
    package_version.setWordWrap(True)
    changelog = QTextEdit()
    changelog.setObjectName('firmwareChangelog')
    changelog.setReadOnly(True)
    changelog.setAcceptRichText(False)
    changelog.setLineWrapMode(QTextEdit.WidgetWidth)
    changelog.setPlaceholderText('Seleziona una versione firmware per leggere le novità.')
    changelog.setMinimumHeight(8 * changelog.fontMetrics().lineSpacing() + 32)
    comparison = QLabel()
    comparison.setWordWrap(True)
    comparison.setTextFormat(Qt.PlainText)
    download = QPushButton("Scarica firmware da GitHub")
    local_pitwall = QPushButton("Catalogo locale · RC3.9.6-PitWall")
    browse = QPushButton("Apri file firmware locale")
    start = QPushButton("Aggiorna firmware via USB")
    log = QTextEdit()
    log.setObjectName('firmwareFlashLog')
    log.setReadOnly(True)
    log.setAcceptRichText(False)
    log.setFont(QFontDatabase.systemFont(QFontDatabase.FixedFont))
    log.setLineWrapMode(QTextEdit.NoWrap)
    log.setPlaceholderText('Qui compaiono le operazioni USB e l’avanzamento della scrittura.')
    log.setMinimumHeight(10 * log.fontMetrics().lineSpacing() + 48)
    for editor in (changelog, log):
        editor.setStyleSheet('QTextEdit { border: 1px solid #2b3744; border-radius: 6px; padding: 8px; }')
    process = QProcess(window)
    window.firmware_update_process = process
    process.setProcessChannelMode(QProcess.MergedChannels)
    script = Path(__file__).with_name("goats_firmware_usb.py")
    account = window.goats_account
    identity = None
    operation_epoch = None
    operation_context = None
    operation_receipt = None
    commit_sent = False
    pending_output = bytearray()
    detected_mac = ""
    detected_model = None
    installed_version = ""
    selected_version = None
    comparison_result = ''
    installed_matches = False
    running_action = None
    operation_output = bytearray()
    native_usb_ports = set()

    def update_controls():
        idle = process.state() == QProcess.NotRunning
        logged_in = account.is_logged_in() and account.registry_valid
        authorized = False
        if logged_in and identity is not None:
            try:
                candidates = [r for r in account.rows if r.get('mac') == identity.mac or r.get('serial') == identity.serial]
                validate_owned_row(candidates, account.session[1], identity)
                authorized = True
            except ValueError:
                pass
        port.setEnabled(idle and logged_in)
        refresh.setEnabled(idle and logged_in)
        boot_detect.setEnabled(idle and logged_in and bool(port.currentData()))
        restart.setEnabled(idle and logged_in and bool(port.currentData()))
        variant.setVisible(detected_model in ("RLCD_MONO_42", "OSPTEK_TOUCH_42"))
        variant.setEnabled(False)  # Only the identity-capable PitWall channel is approved for RLCD.
        versions.setEnabled(idle and authorized)
        releases_refresh.setEnabled(idle and authorized and not releases_loading)
        download.setEnabled(idle and authorized)
        download.setText('Prepara firmware selezionato' if versions.currentData() else 'Scarica firmware da GitHub')
        local_pitwall.setVisible(detected_model == "RLCD_MONO_42")
        local_pitwall.setText("Usa firmware incluso · RC3.9.6-PitWall")
        local_pitwall.setEnabled(idle and authorized)
        browse.setEnabled(idle and authorized)
        start.setEnabled(idle and authorized and bool(package.text()) and not installed_matches)
        label = MODEL_NAMES.get(detected_model, "Modello da rilevare")
        if identity:
            label += " · " + (identity.serial or identity.mac)
            if detected_model == "OSPTEK_TOUCH_42" and identity.serial:
                label += " · MAC " + identity.mac
            if installed_version:
                label += " · FW " + installed_version
        model_label.setText(label)

    def show_comparison(message, color=None):
        comparison.setStyleSheet(
            f"color: {color}; font-size: 12pt; font-weight: 700;" if color else ""
        )
        comparison.setText(message)

    def clear_device():
        nonlocal detected_model, detected_mac, installed_version, identity, selected_version, installed_matches, comparison_result, release_request, releases_loading
        release_request += 1
        releases_loading = False
        versions.blockSignals(True)
        versions.clear()
        versions.addItem('Ultima versione dal catalogo', None)
        versions.blockSignals(False)
        comparison_result = ''
        detected_model = None
        detected_mac = ''
        installed_version = ''
        identity = None
        selected_version = None
        installed_matches = False
        package_version.clear()
        changelog.clear()
        changelog.clear()
        show_comparison("")
        package.clear()
        update_controls()

    def refresh_ports():
        selected = port.currentData()
        port.clear()
        devices = sorted(comports())
        native_usb_ports.clear()
        native_usb_ports.update(device.device for device in devices if supports_usb_reset(device))
        for device in devices:
            port.addItem(f"{device.device} — {device.description}", device.device)
        port.setCurrentIndex(port.findData(selected) if selected else -1)
        if len(devices) == 1 and port.currentIndex() == -1:
            port.setCurrentIndex(0)
        clear_device()

    def launch(action, *args):
        nonlocal running_action, operation_epoch, operation_context, commit_sent, operation_receipt
        if process.state() != QProcess.NotRunning:
            return
        try:
            operation_context = account.firmware_context(identity).to_dict()
            if action in ('download', 'compare', 'update') and identity is None:
                raise ValueError('Ripeti la lettura del seriale USB prima di procedere.')
            if not all(isinstance(arg, str) and arg for arg in args):
                raise ValueError('Porta, modello o pacchetto non validi. Ripeti il rilevamento.')
        except ValueError as exc:
            log.append(str(exc))
            clear_device()
            return
        operation_receipt = None
        if action in ('compare', 'update'):
            try:
                version, image = load_firmware(detected_model, Path(args[1]))
                operation_receipt = (identity, version, sha256(image).hexdigest())
            except (OSError, ValueError, KeyError) as exc:
                log.append(str(exc))
                return
        elif action == 'download':
            operation_receipt = (identity, None, None)
        running_action = action
        operation_epoch = account.epoch
        commit_sent = False
        pending_output.clear()
        operation_output.clear()
        log.clear()
        process.start(sys.executable, ["-X", "utf8", "-u", str(script), action, *args])
        update_controls()

    def send_context():
        if running_action in ('identify', 'download', 'compare', 'update'):
            process.write((json.dumps(operation_context) + '\n').encode('utf-8'))

    def read_output():
        nonlocal commit_sent
        chunk = bytes(process.readAllStandardOutput())
        operation_output.extend(chunk)
        pending_output.extend(chunk)
        # Append independently of the selection; let the user read older lines.
        scroll = log.verticalScrollBar()
        position = scroll.value()
        follow_tail = position >= scroll.maximum() - 2
        cursor = QTextCursor(log.document())
        cursor.movePosition(QTextCursor.End)
        cursor.insertText(chunk.decode("utf-8", errors="replace"))
        scroll.setValue(scroll.maximum() if follow_tail else position)
        while b'\n' in pending_output:
            line, _, rest = pending_output.partition(b'\n')
            pending_output[:] = rest
            if line.startswith(b'GOATS_READY='):
                nonce = line.decode('ascii').strip().removeprefix('GOATS_READY=')
                try:
                    if (account.epoch != operation_epoch or identity is None
                            or identity.to_dict() != operation_context.get('identity')):
                        raise ValueError()
                    account.firmware_context(identity)
                    commit_sent = True  # Never kill an update after granting this permit.
                    process.write((json.dumps({'commit': nonce}) + '\n').encode('ascii'))
                except ValueError:
                    process.write(b'{"cancel":true}\n')

    def account_changed():
        clear_device()
        if process.state() != QProcess.NotRunning and not (running_action == 'update' and commit_sent):
            process.kill()

    def finished(code, status):
        nonlocal detected_model, detected_mac, installed_version, identity, installed_matches, comparison_result
        read_output()
        # A permitted flash may finish after logout. Credit the captured owner only,
        # and only after the backend has verified the image and reboot identity.
        lines = operation_output.decode("utf-8", errors="replace").splitlines()
        if code == 0 and status == QProcess.NormalExit and operation_receipt:
            receipt_identity, receipt_version, receipt_digest = operation_receipt
            same = 'GOATS_COMPARISON=same' in lines
            if (running_action in ('compare', 'update') and same) or (
                    running_action == 'update' and 'GOATS_UPDATED=verified' in lines):
                notices.record(operation_context, receipt_identity, receipt_version, receipt_digest, 'installed')
            elif running_action == 'download':
                downloaded = next((line.removeprefix('GOATS_PACKAGE=') for line in lines
                                   if line.startswith('GOATS_PACKAGE=')), '')
                if downloaded:
                    try:
                        version, image = load_firmware(receipt_identity.firmware_model, Path(downloaded))
                        notices.record(operation_context, receipt_identity, version, sha256(image).hexdigest(), 'downloaded')
                    except (OSError, ValueError, KeyError):
                        log.append('Download non registrato: pacchetto non verificabile.')
        if operation_epoch != account.epoch or not account.is_logged_in():
            clear_device()
            return
        if code or status != QProcess.NormalExit:
            log.append("Operazione interrotta. Controlla il log prima di riprovare.")
            if running_action == "identify":
                clear_device()
            if running_action == "compare":
                comparison_result = ''
                show_comparison("Verifica non riuscita. Il Manager riproverà prima di scrivere.")
        else:
            lines = operation_output.decode("utf-8", errors="replace").splitlines()
            result = next((line.removeprefix("GOATS_COMPARISON=") for line in lines
                           if line.startswith("GOATS_COMPARISON=")), "")
            if running_action == 'compare':
                comparison_result = result
            if running_action in ("compare", "update") and result == "same":
                installed_matches = True
                show_comparison(
                    f"AGGIORNAMENTO NON NECESSARIO\nFirmware {selected_version} già installato.",
                    "#ff7474",
                )
            elif running_action == "compare":
                if result == "newer":
                    show_comparison("NUOVA VERSIONE FIRMWARE DISPONIBILE", "#59de8b")
                elif result == "older":
                    show_comparison("DOWNGRADE DISPONIBILE\nIl pacchetto selezionato è di una versione precedente: richiede conferma.")
                elif result == "different":
                    show_comparison("Il firmware installato è diverso dal pacchetto selezionato.")
                else:
                    show_comparison("Verifica non riuscita. Il Manager riproverà prima di scrivere.")
            elif running_action == "identify":
                result = next((line.removeprefix("GOATS_MODEL=") for line in lines
                               if line.startswith("GOATS_MODEL=")), "")
                if result in MODEL_NAMES:
                    try:
                        raw = next(line.removeprefix('GOATS_IDENTITY=') for line in lines if line.startswith('GOATS_IDENTITY='))
                        identity = Identity(**json.loads(raw))
                        if identity.firmware_model != result:
                            raise ValueError()
                    except (StopIteration, TypeError, ValueError):
                        clear_device()
                        log.append('Identità non confermata: ripeti la lettura USB.')
                        return
                    detected_mac = identity.mac
                    detected_model = result
                    channel = next((line.removeprefix("GOATS_CHANNEL=") for line in lines
                                    if line.startswith("GOATS_CHANNEL=")), "standard")
                    installed_version = next((line.removeprefix("GOATS_INSTALLED=") for line in lines
                                              if line.startswith("GOATS_INSTALLED=")), "")
                    variant.setCurrentIndex(variant.findData(channel))
                    update_controls()
                    log.append(f"Rilevato: {MODEL_NAMES[result]}")
                    refresh_releases()
            elif running_action == "download":
                result = next((line.removeprefix("GOATS_PACKAGE=") for line in lines
                               if line.startswith("GOATS_PACKAGE=")), "")
                if result:
                    set_package(Path(result))
            elif running_action in ("update", "restart", "restart_connected"):
                clear_device()
        update_controls()

    def failed_to_start(error):
        if error == QProcess.FailedToStart:
            log.append(process.errorString())
            if running_action == "compare":
                show_comparison("Verifica non riuscita. Il Manager riproverà prima di scrivere.")
            update_controls()

    def enter_boot_and_detect():
        selected = port.currentData()
        epoch = account.epoch
        message = (f'Identificare il LapTimer sulla porta {selected}?\n\n'
                   'Il dispositivo deve essere acceso in modalità normale. Termina e salva la sessione. '
                   'Il Manager legge il seriale, verifica il tuo account e poi entra in BOOT.')
        if QMessageBox.question(window, 'Identificazione USB', message) != QMessageBox.Yes:
            return
        if epoch != account.epoch or not account.is_logged_in():
            return
        clear_device()
        launch('identify', selected)

    def restart_device():
        launch('restart_connected', port.currentData())

    def refresh_releases():
        nonlocal release_request, releases_loading
        if identity is None or not account.is_logged_in() or releases_loading:
            return
        release_request += 1
        releases_loading = True
        token = (release_request, account.epoch, identity.mac, detected_model, port.currentData())
        release_loader.start(token, detected_model, variant.currentData())
        update_controls()

    def received_releases(token, rows, warning):
        nonlocal releases_loading
        if (identity is None or token != (release_request, account.epoch, identity.mac, detected_model, port.currentData())
                or not account.is_logged_in()):
            return
        releases_loading = False
        versions.blockSignals(True)
        versions.clear()
        for row in rows:
            source = 'incluso' if row['source'] == 'bundled' else 'catalogo firmato'
            versions.addItem(row['version'] + ' · ' + source, row)
        if package.text() and selected_version:
            versions.addItem('Pacchetto selezionato · ' + selected_version,
                             dict(source='manual', manifest=package.text(), version=selected_version))
            versions.setCurrentIndex(versions.count()-1)
        elif not rows:
            versions.addItem('Ultima versione dal catalogo', None)
        versions.blockSignals(False)
        selected = versions.currentData()
        if selected and selected.get("version"):
            show_release_notes(selected["version"])
        if warning:
            log.append(warning)
        update_controls()

    def show_release_notes(version):
        notes = notes_for(detected_model, version)
        changelog.setPlainText(f"Changelog {version} · {MODEL_NAMES[detected_model]}\n"
                          + "\n".join(f"• {note}" for note in notes))
        changelog.show()

    def choose_release():
        nonlocal selected_version, installed_matches, comparison_result
        selected_version = None
        installed_matches = False
        comparison_result = ''
        package.clear()
        package_version.clear()
        changelog.clear()
        selected = versions.currentData()
        if selected and selected.get('version'):
            show_release_notes(selected['version'])
        show_comparison('')
        update_controls()

    def download_package():
        selected = versions.currentData()
        if selected and selected['source'] in ('bundled', 'manual'):
            set_package(Path(selected['manifest']))
            return
        cache = Path(QStandardPaths.writableLocation(QStandardPaths.CacheLocation)) / "firmware"
        args = (selected['version'],) if selected else ()
        launch("download", detected_model, str(cache), variant.currentData(), port.currentData(), *args)

    def set_package(manifest):
        nonlocal selected_version, installed_matches, comparison_result
        try:
            account.firmware_context(identity)
            if identity is None:
                raise ValueError('Rileggi il seriale del dispositivo prima di scegliere il firmware.')
            version, _ = load_firmware(detected_model, manifest)
            if detected_model == "OSPTEK_TOUCH_42" and channel_for_version(version, detected_model) != variant.currentData():
                raise ValueError("Il pacchetto firmato appartiene a un altro cablaggio Osptek.")
        except (OSError, ValueError, KeyError) as exc:
            QMessageBox.warning(window, "Firmware incompatibile", str(exc))
            return
        selected_version = version
        comparison_result = ''
        installed_matches = False
        show_release_notes(version)
        show_comparison("Verifica del firmware installato…")
        package_version.setText(f"Firmware selezionato: {version}")
        package.setText(str(manifest))
        versions.blockSignals(True)
        row = dict(source='manual', manifest=str(manifest), version=version)
        if not versions.currentData() or versions.currentData().get('version') != version:
            versions.addItem('Pacchetto selezionato · ' + version, row)
            versions.setCurrentIndex(versions.count()-1)
        versions.blockSignals(False)
        launch("compare", detected_model, str(manifest), port.currentData())

    def select_package():
        epoch = account.epoch
        path, _ = QFileDialog.getOpenFileName(
            window, "Firmware GOATS",
            str(Path(__file__).with_name("firmware")),
            "Firmware GOATS (*.bin *.json)")
        if path and epoch == account.epoch and account.is_logged_in():
            set_package(Path(path).with_suffix(".json"))

    def begin():
        if identity is None or detected_model is None or not account.is_logged_in():
            return
        epoch = account.epoch
        downgrade = comparison_result == 'older'
        message = (
            ("CONFERMA DOWNGRADE: stai installando una versione precedente.\n\n" if downgrade else "") +
            f"Installare {selected_version} su {MODEL_NAMES[detected_model]}, porta {port.currentData()}?\n\n"
            "Termina e salva eventuali sessioni. Il Manager può riavviare il laptimer "
            "in modalità BOOT sulla porta USB selezionata. Mantieni il cavo collegato."
        )
        if (QMessageBox.question(window, "Conferma aggiornamento", message) == QMessageBox.Yes
                and epoch == account.epoch and identity is not None and account.is_logged_in()):
            extra = ('--allow-downgrade',) if downgrade else ()
            launch("update", detected_model, package.text(), port.currentData(), *extra)

    controls = QWidget()
    controls.setMinimumWidth(320)
    control_layout = QVBoxLayout(controls)
    control_layout.setContentsMargins(0, 0, 8, 0)
    control_layout.setSpacing(6)
    control_layout.addWidget(QLabel('Porta USB'))
    control_layout.addWidget(port)
    connection_actions = QHBoxLayout()
    connection_actions.addWidget(refresh)
    connection_actions.addWidget(restart)
    control_layout.addLayout(connection_actions)
    for widget in (boot_detect, model_label, variant, version_row, package_version, package,
                   download, local_pitwall, browse, comparison, start):
        control_layout.addWidget(widget)
    control_layout.addStretch()
    controls_scroll = QScrollArea()
    controls_scroll.setObjectName('firmwareControlsScroll')
    controls_scroll.setWidgetResizable(True)
    controls_scroll.setFrameShape(QScrollArea.NoFrame)
    controls_scroll.setMinimumWidth(340)
    controls_scroll.setWidget(controls)

    def readout(title, editor):
        panel = QWidget()
        panel_layout = QVBoxLayout(panel)
        panel_layout.setContentsMargins(0, 0, 0, 0)
        label = QLabel(title)
        label.setStyleSheet('font-weight: 600;')
        panel_layout.addWidget(label)
        panel_layout.addWidget(editor, 1)
        return panel

    readouts = QSplitter(Qt.Vertical)
    readouts.setObjectName('firmwareReadoutSplitter')
    readouts.setChildrenCollapsible(False)
    readouts.setHandleWidth(8)
    readouts.addWidget(readout('Changelog del firmware selezionato', changelog))
    readouts.addWidget(readout('Avanzamento flash e messaggi USB', log))
    readouts.setSizes([250, 400])
    readouts.setStretchFactor(0, 2)
    readouts.setStretchFactor(1, 3)
    page_split = QSplitter(Qt.Horizontal)
    page_split.setObjectName('firmwarePageSplitter')
    page_split.setChildrenCollapsible(False)
    page_split.setHandleWidth(10)
    page_split.addWidget(controls_scroll)
    page_split.addWidget(readouts)
    page_split.setSizes([400, 800])
    page_split.setStretchFactor(0, 0)
    page_split.setStretchFactor(1, 1)
    layout.addWidget(page_split, 1)
    process.started.connect(send_context)
    process.readyReadStandardOutput.connect(read_output)
    account.changed.connect(account_changed)
    window.firmware_controls = dict(port=port, identify=boot_detect, download=download, browse=browse,
                                    start=start, package=package, log=log, restart=restart, versions=versions, release_refresh=releases_refresh,
                                    changelog=changelog, readouts=readouts, page_split=page_split, controls_scroll=controls_scroll)
    window.firmware_account_changed = account_changed
    process.finished.connect(finished)
    process.errorOccurred.connect(failed_to_start)
    port.currentIndexChanged.connect(clear_device)
    package.textChanged.connect(update_controls)
    def variant_changed():
        nonlocal selected_version, installed_matches
        selected_version = None
        installed_matches = False
        package_version.clear()
        changelog.clear()
        show_comparison("")
        package.clear()
        update_controls()

    versions.currentIndexChanged.connect(choose_release)
    release_loader.loaded.connect(received_releases)
    releases_refresh.clicked.connect(refresh_releases)
    variant.currentIndexChanged.connect(variant_changed)
    refresh.clicked.connect(refresh_ports)
    boot_detect.clicked.connect(enter_boot_and_detect)
    restart.clicked.connect(restart_device)
    download.clicked.connect(download_package)
    local_pitwall.clicked.connect(lambda: set_package(Path(__file__).with_name('firmware') /
        'GOATS-RLCD_MONO_42-RC3.9.6-PitWall.json'))
    browse.clicked.connect(select_package)
    start.clicked.connect(begin)
    refresh_ports()
