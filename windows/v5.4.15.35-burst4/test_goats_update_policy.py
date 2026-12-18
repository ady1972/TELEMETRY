"""Offline regression tests. No real USB, accounts, or Supabase calls."""
import io
import json
import os
from pathlib import Path
from time import monotonic
import unittest
from unittest.mock import Mock, patch

os.environ.setdefault('QT_QPA_PLATFORM', 'offscreen')
from PySide6.QtWidgets import QApplication, QMainWindow, QWidget, QMessageBox, QVBoxLayout
from PySide6.QtCore import QProcess, QTimer, QObject, Signal
from goats_device_identity import Identity, identify, synchronize_device
from goats_update_access import Access, validate_owned_row, require_owned_device
import goats_firmware_usb as fw
from goats_account import Account

UID = '00000000-0000-4000-8000-000000000001'
OTHER = '00000000-0000-4000-8000-000000000002'
BASE = 'https://' + 'a' * 20 + '.supabase.co'
KEY = 'sb_publishable_test'
SESSION = ('fake-token-never-send', UID, 'test@example.invalid')
R42 = Identity('R42', 'AABBCCDDEEFF', 'GOATS-R42-000001', 'DEV')
G43 = Identity('G43', '112233445566', 'GOATS-G43-000002', 'BETA')


def row(identity=R42, **changes):
    value = dict(owner_id=UID, serial=identity.serial, mac=identity.mac, model=identity.model,
                 category=identity.category, firmware_enabled=True, created_at='2026-12-15T00:00:00')
    value.update(changes)
    return value


def response(value, code=200):
    return Mock(status_code=code, json=Mock(return_value=value))


class IdentityTests(unittest.TestCase):
    def test_both_models_and_blank(self):
        for expected in (R42, G43):
            link = Mock()
            link.readline.return_value = f'GID_DATA {expected.model} {expected.mac} {expected.serial} {expected.category}\n'.encode()
            self.assertEqual(identify(link), expected)
            link.readline.return_value = f'GID_DATA {expected.model} {expected.mac} - -\n'.encode()
            self.assertIsNone(identify(link).serial)

    def test_malformed_identity_is_not_a_device(self):
        for frame in ('GID_DATA R42 AABBCCDDEEFF GOATS-G43-000001 DEV',
                      'GID_DATA G43 000000000000 GOATS-G43-000001 DEV',
                      'GID_DATA G43 112233445566 GOATS-G43-000000 DEV',
                      'GID_DATA G43 112233445566 - BETA', 'GGID_BEGIN', 'GID_ERR NVS_MAC'):
            with self.subTest(frame=frame), self.assertRaises(RuntimeError):
                identify(Mock(readline=Mock(return_value=(frame+'\n').encode())))

    @patch('serial.Serial')
    def test_guition_write_commit_ack_and_readback(self, serial):
        blank = Identity('G43', G43.mac, None, None)
        link = serial.return_value.__enter__.return_value
        link.readline.side_effect = [f'GID_DATA G43 {G43.mac} - -\n'.encode(),
            f'GID_OK {G43.mac} {G43.serial} {G43.category}\n'.encode(),
            f'GID_DATA G43 {G43.mac} {G43.serial} {G43.category}\n'.encode()]
        self.assertEqual(synchronize_device('COM1', blank, G43.serial, G43.category), G43)
        self.assertEqual(link.write.call_args_list[1].args[0], f'GID_SET {G43.mac} {G43.serial} BETA\n'.encode())
        link.reset_mock()
        link.readline.side_effect = [f'GID_DATA G43 {G43.mac} {G43.serial} BETA\n'.encode()]
        with self.assertRaises(RuntimeError):
            synchronize_device('COM1', blank, G43.serial, G43.category)
        self.assertEqual(link.write.call_count, 1)  # Only GID_GET, no write after changed identity.


class AccessTests(unittest.TestCase):
    def test_own_serial_mac_model_and_strict_flag(self):
        for identity in (R42, G43):
            self.assertEqual(validate_owned_row([row(identity)], UID, identity)['serial'], identity.serial)
        for change in (dict(owner_id=OTHER), dict(owner_id=None), dict(serial=G43.serial),
                       dict(mac=G43.mac), dict(model='G43'), dict(model=None),
                       *[dict(firmware_enabled=x) for x in (False, None, 'true', 1)]):
            with self.subTest(change=change), self.assertRaises(ValueError):
                validate_owned_row([row(**change)], UID, R42)
        for rows in ([], [row(), row()], None, {}):
            with self.assertRaises(ValueError):
                validate_owned_row(rows, UID, R42)
        with self.assertRaises(ValueError):
            validate_owned_row([row()], UID, Identity('R42', R42.mac, None, None))

    @patch('goats_update_access.requests.get')
    def test_authenticated_live_read_filters_and_no_writes(self, get):
        access = Access(BASE, KEY, SESSION, R42)
        get.side_effect = [response({'id': UID}), response([row()])]
        require_owned_device(access)
        self.assertEqual(get.call_count, 2)
        for call in get.call_args_list:
            self.assertEqual(call.kwargs['headers']['Authorization'], 'Bearer ' + SESSION[0])
            self.assertFalse(call.kwargs['allow_redirects'])
        self.assertEqual(get.call_args.kwargs['params']['owner_id'], 'eq.' + UID)
        self.assertEqual(get.call_args.kwargs['params']['serial'], 'eq.' + R42.serial)

    @patch('goats_update_access.requests.get')
    def test_bad_auth_and_offline_cannot_reuse_permission(self, get):
        import requests
        for invalid in (response({'id': OTHER}), response({}, 401), response({}, 500)):
            get.reset_mock(); get.side_effect = None; get.return_value = invalid
            with self.assertRaises(ValueError):
                require_owned_device(Access(BASE, KEY, SESSION, R42))
            self.assertEqual(get.call_count, 1)
        get.side_effect = requests.Timeout()
        with self.assertRaises(ValueError):
            require_owned_device(Access(BASE, KEY, SESSION, R42))

    def test_context_does_not_expose_token_in_repr(self):
        access = Access(BASE, KEY, SESSION, R42)
        self.assertNotIn(SESSION[0], repr(access))
        self.assertEqual(Access.from_dict(access.to_dict()), access)
        for context in ({}, dict(access.to_dict(), session=['token', 'invalid', 'email']),
                        dict(access.to_dict(), base=BASE + '.evil')):
            with self.assertRaises(ValueError):
                Access.from_dict(context)


class FirmwareTests(unittest.TestCase):
    def test_local_rlcd_integrity_and_old_releases_blocked(self):
        manifest = Path(__file__).parent/'firmware/GOATS-RLCD_MONO_42-RC3.9.6-PitWall.json'
        version, image = fw.load_firmware('RLCD_MONO_42', manifest)
        self.assertEqual(version, 'RC3.9.6-PitWall')
        self.assertEqual(len(image), 948512)
        for model, version in (('GUITION_43','RC3.2'), ('GUITION_43','1.0.22'),
                               ('RLCD_MONO_42','RC3.3'), ('RLCD_MONO_42','RC3.8-PitWall')):
            with self.assertRaises(ValueError):
                fw.require_identity_release(model, version)
        fw.require_identity_release('GUITION_43', '1.0.23')

    def test_compiled_guition_manifest_and_identity(self):
        manifest=Path(__file__).parent/'firmware/GOATS-GUITION_43-1.0.23.json'
        version,image=fw.load_firmware('GUITION_43',manifest)
        self.assertEqual(version,'1.0.23')
        self.assertEqual(image[48:80].split(b'\0')[0],b'1.0.23')
        self.assertIn(b'GID_DATA G43 ',image)

    def test_no_cli_login_no_download_or_flash(self):
        for action in ('download', 'update'):
            with patch.object(fw, 'connect_bootloader') as connect, patch.object(fw, 'fetch_package_file') as fetch:
                self.assertEqual(fw.main([action, 'RLCD_MONO_42', 'unused', 'COM1'], io.StringIO('')), 1)
                connect.assert_not_called(); fetch.assert_not_called()
        with patch.object(fw, 'load_firmware') as load, self.assertRaises(ValueError):
            fw.update_firmware('RLCD_MONO_42', Path('unused'), 'COM1')
        load.assert_not_called()

    @patch.object(fw, 'verify_target', return_value=(0, 0x10000))
    def test_same_model_different_device_rejected(self, target):
        loader = Mock()
        loader.read_mac.return_value = bytes.fromhex(G43.mac)
        with self.assertRaises(ValueError):
            fw.verify_boot_identity(loader, R42, 'RLCD_MONO_42')

    def test_recognized_partition_table_does_not_accept_corrupt_app(self):
        factory = Path(__file__).parents[2]/'source-review/rlcd/GOATS-R42-ID1.factory.bin'
        if not factory.exists():
            self.skipTest('Original factory fixture is outside the distribution.')
        image=factory.read_bytes()
        for header in (b'\xff'*112, b'\x00'*112):
            loader=Mock()
            loader.read_flash.side_effect=[image[0x8000:0x8c00], b'\xff'*0x2000, header]
            with self.assertRaises(ValueError):fw.firmware_target(loader)

    def run_update(self, *, ownership_error=False, flag_error=False, changed=False, canceled=False):
        loader = Mock(); device = Mock(); device.run_stub.return_value = loader
        cm = Mock(); cm.__enter__ = Mock(return_value=device); cm.__exit__ = Mock(return_value=False)
        commit = Mock(side_effect=ValueError('session changed') if canceled else None)
        with patch.object(fw,'load_firmware',return_value=('RC3.9.6-PitWall',b'approved-image')), \
             patch.object(fw,'connect_bootloader',return_value=cm), patch.object(fw,'check_device'), \
             patch.object(fw,'verify_boot_identity',side_effect=ValueError('changed') if changed else None,return_value=(0,0x10000)), \
             patch.object(fw,'matches_installed_image',return_value=False), \
             patch.object(fw,'installed_release',return_value='RC3.9.6-PitWall'), \
             patch.object(fw,'require_owned_device',side_effect=ValueError('not owner') if ownership_error else None), \
             patch.object(fw,'require_firmware',side_effect=ValueError('disabled') if flag_error else None), \
             patch.object(fw,'factory_mac',return_value=R42.mac), \
             patch.object(fw,'esptool_main') as write, patch.object(fw,'restart_application') as restart, \
             patch.object(fw,'verify_after_restart') as post:
            if any((ownership_error, flag_error, changed, canceled)):
                with self.assertRaises(ValueError):
                    fw.update_firmware('RLCD_MONO_42',Path('unused'),'COM1',access=Access(BASE,KEY,SESSION,R42),commit=commit)
                write.assert_not_called(); restart.assert_not_called(); post.assert_not_called()
            else:
                fw.update_firmware('RLCD_MONO_42',Path('unused'),'COM1',access=Access(BASE,KEY,SESSION,R42),commit=commit)
                args = write.call_args.args[0]
                self.assertEqual(args[-2], '0x10000')
                self.assertNotIn('--erase-all', args)
                self.assertNotIn('erase_flash', args)
                commit.assert_called_once(); restart.assert_called_once(); post.assert_called_once_with('COM1', R42)

    def test_every_denial_prevents_any_flash(self):
        for reason in ('ownership_error','flag_error','changed','canceled'):
            with self.subTest(reason=reason):
                self.run_update(**{reason:True})

    def test_approved_update_only_writes_application(self):
        self.run_update()

    def test_commit_handshake_cannot_use_old_nonce(self):
        with patch.object(fw.secrets,'token_hex',return_value='new-nonce'):
            for value in ('', '{"commit":"old-nonce"}\n', '{"cancel":true}\n'):
                with self.assertRaises(ValueError):
                    fw.await_commit(io.StringIO(value), timeout=0.1)
            fw.await_commit(io.StringIO('{"commit":"new-nonce"}\n'), timeout=0.1)


class GuiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_account_deadline_does_not_extend_on_refresh(self):
        account = Account(); account.active_project=(BASE,KEY)
        with patch.object(QTimer,'singleShot'):
            account.received(account.epoch,(SESSION,False,[row()]),'')
            deadline=account.session_deadline
            account.received(account.epoch,(SESSION,False,[row()]),'')
        self.assertEqual(account.session_deadline,deadline)
        account.session_deadline=monotonic()-1
        with self.assertRaises(ValueError): account.firmware_context(R42)
        account.logout(); self.assertFalse(account.is_logged_in()); account.deleteLater()

    def test_wizard_only_on_login_and_not_for_existing_devices(self):
        account=Account(); account.active_project=(BASE,KEY)
        with patch.object(QTimer,'singleShot') as schedule:
            account.received(account.epoch,(SESSION,False,[row()]),'')
            schedule.assert_called_once()  # Callback rechecks own-device count.
        with patch.object(QMessageBox,'exec') as dialog:
            account.offer_registration(); dialog.assert_not_called()
        account.rows=[]
        with patch.object(QMessageBox,'exec'), patch.object(QMessageBox,'clickedButton',return_value=None), patch.object(account,'activate') as activate:
            account.offer_registration(); activate.assert_not_called()  # Defer/close.
        account.logout(); account.deleteLater()

    def test_blank_identity_with_incomplete_registry_never_writes(self):
        account=Account();account.session=SESSION;account.rows=[row(category=None)]
        with patch.object(account,'start') as start,patch.object(QMessageBox,'question') as question:
            account.confirm_device('COM1',Identity('R42',R42.mac,None,None))
            start.assert_not_called();question.assert_not_called()
        self.assertIn('Nessuna scrittura',account.status.text())
        account.logout();account.deleteLater()

    def test_sidebar_logout_and_direct_navigation(self):
        import goats_rt_manager_v5_4_15_35 as main
        methods=('dashboard','sessions_page','analysis_page','import_page','tracks_page',
                 'assistnow_page','gnss_page','info_page','settings_page','compare_sessions_page')
        patches=[patch.object(main.Main, name, lambda self: QWidget()) for name in methods]
        for p in patches:p.start()
        try:
            window=main.Main.__new__(main.Main); QMainWindow.__init__(window)
            with patch('goats_firmware_usb_ui.comports',return_value=[]):window._ui()
            self.assertTrue(window.nav[9].isHidden())
            window.show_page(9);self.assertEqual(window.stack.currentIndex(),0)
            account=window.goats_account;account.active_project=(BASE,KEY)
            with patch.object(QTimer,'singleShot'):
                account.received(account.epoch,(SESSION,False,[row()]),'')
            self.assertFalse(window.nav[9].isHidden())
            self.assertFalse(window.firmware_controls['download'].isEnabled())
            window.show_page(9);self.assertEqual(window.stack.currentIndex(),9)
            account.logout()
            self.assertTrue(window.nav[9].isHidden());self.assertEqual(window.stack.currentIndex(),0)
            self.assertFalse(window.firmware_controls['start'].isEnabled())
            window.close();window.deleteLater()
        finally:
            for p in reversed(patches):p.stop()


class FakeProcess(QObject):
    started=Signal()
    readyReadStandardOutput=Signal()
    finished=Signal(int,object)
    errorOccurred=Signal(object)
    NotRunning=QProcess.NotRunning
    Running=QProcess.Running
    MergedChannels=QProcess.MergedChannels
    NormalExit=QProcess.NormalExit
    FailedToStart=QProcess.FailedToStart

    def __init__(self,parent=None):
        super().__init__(parent);self.status=self.NotRunning;self.output=bytearray();self.writes=[];self.killed=0
    def state(self):return self.status
    def setProcessChannelMode(self,mode):pass
    def start(self,exe,args):self.arguments=args;self.status=self.Running
    def write(self,data):self.writes.append(bytes(data));return len(data)
    def readAllStandardOutput(self):
        result=bytes(self.output);self.output.clear();return result
    def feed(self,text):self.output.extend(text.encode());self.readyReadStandardOutput.emit()
    def finish(self):self.status=self.NotRunning;self.finished.emit(0,self.NormalExit)
    def kill(self):self.killed+=1;self.status=self.NotRunning


class ProcessFlowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])

    def setUp(self):
        # Fake USB tests must not start real catalog HTTP workers.
        lookup = patch('goats_firmware_usb_ui.ReleaseLoader.start')
        lookup.start()
        self.addCleanup(lookup.stop)

    def setup_panel(self):
        from goats_firmware_usb_ui import populate_update_page
        window=QWidget();window.goats_account=Account();account=window.goats_account
        account.active_project=(BASE,KEY)
        with patch.object(QTimer,'singleShot'):
            account.received(account.epoch,(SESSION,False,[row()]),'')
        port=Mock(device='COM1',description='Test USB',vid=0x303a,pid=0x1001)
        with patch('goats_firmware_usb_ui.QProcess',FakeProcess),patch('goats_firmware_usb_ui.comports',return_value=[port]):
            populate_update_page(window,QVBoxLayout(window))
        return window

    def identify_and_choose(self,window):
        process=window.firmware_update_process;controls=window.firmware_controls
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.Yes):controls['identify'].click()
        process.started.emit()
        self.assertNotIn(SESSION[0],repr(process.arguments))
        self.assertEqual(json.loads(process.writes[-1])['session'][0],SESSION[0])
        process.feed('GOATS_IDENTITY='+json.dumps(R42.to_dict())+'\nGOATS_MODEL=RLCD_MONO_42\nGOATS_CHANNEL=pitwall\n')
        process.finish()
        self.assertTrue(controls['download'].isEnabled())
        manifest=str(Path(__file__).parent/'firmware/GOATS-RLCD_MONO_42-RC3.9.6-PitWall.json')
        with patch('goats_firmware_usb_ui.QFileDialog.getOpenFileName',return_value=(manifest,'')):controls['browse'].click()
        process.started.emit();process.feed('GOATS_COMPARISON=different\n');process.finish()
        self.assertTrue(controls['start'].isEnabled())

    def test_logout_before_commit_kills_worker_and_clears_package(self):
        window=self.setup_panel();self.identify_and_choose(window)
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.Yes):window.firmware_controls['start'].click()
        process=window.firmware_update_process;process.started.emit()
        window.goats_account.logout()
        self.assertEqual(process.killed,1)
        self.assertEqual(window.firmware_controls['package'].text(),'')
        process.feed('GOATS_READY=stale-nonce\n')
        self.assertNotIn(b'{"commit": "stale-nonce"}\n',process.writes)
        window.deleteLater();window.goats_account.deleteLater()

    def test_logout_after_commit_does_not_interrupt_flash(self):
        window=self.setup_panel();self.identify_and_choose(window)
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.Yes):window.firmware_controls['start'].click()
        process=window.firmware_update_process;process.started.emit()
        # Also exercises a protocol line split across stdout chunks.
        process.feed('GOATS_RE');process.feed('ADY=current-nonce\n')
        self.assertEqual(json.loads(process.writes[-1]),{'commit':'current-nonce'})
        window.goats_account.logout()
        self.assertEqual(process.killed,0)
        process.finish()
        self.assertFalse(window.firmware_controls['start'].isEnabled())
        window.deleteLater();window.goats_account.deleteLater()

    def test_port_change_before_commit_cannot_authorize_old_identity(self):
        window=self.setup_panel();self.identify_and_choose(window)
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.Yes):window.firmware_controls['start'].click()
        process=window.firmware_update_process;process.started.emit()
        window.firmware_controls['port'].setCurrentIndex(-1)
        process.feed('GOATS_READY=old-port-nonce\n')
        self.assertEqual(json.loads(process.writes[-1]),{'cancel':True})
        process.finish();window.deleteLater();window.goats_account.deleteLater()


if __name__ == '__main__':
    unittest.main()
