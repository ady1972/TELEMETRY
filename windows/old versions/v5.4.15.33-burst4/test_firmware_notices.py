import base64
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from PySide6.QtCore import QSettings, QObject, Signal
from PySide6.QtWidgets import QApplication, QVBoxLayout, QWidget
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from goats_device_identity import Identity
from goats_firmware_history import History, owned_devices
import goats_firmware_notices as notices

D = Identity('R42', 'AABBCCDDEEFF', 'GOATS-R42-000001', 'DEV')
UID, BASE = '00000000-0000-4000-8000-000000000001', 'https://' + 'a'*20 + '.supabase.co'
ROW = dict(owner_id=UID, firmware_enabled=True, **D.to_dict())
E = dict(schema=1, model='RLCD_MONO_42', channel='pitwall', version='RC3.9.7-PitWall', size=1000, sha256='a'*64)

class HistoryTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.path = str(Path(self.temp.name) / 'history.ini')
        self.settings = QSettings(self.path, QSettings.IniFormat)
        self.h = History(self.settings)
    def tearDown(self): self.temp.cleanup()
    def record(self, state, version=E['version'], digest=E['sha256']):
        self.h.record(BASE, UID, D, version, digest, state)
    def test_persistence_download_is_not_install_and_scoping(self):
        self.record('downloaded')
        self.assertTrue(self.h.needs_update(BASE, UID, D, E))
        self.record('installed')
        h = History(QSettings(self.path, QSettings.IniFormat))
        self.assertFalse(h.needs_update(BASE, UID, D, E))
        self.assertTrue(h.needs_update(BASE, 'another-user', D, E))
        self.assertTrue(h.needs_update('another-project', UID, D, E))
        other = Identity('R42', 'BBCCDDEEFFAA', 'GOATS-R42-000002', 'DEV')
        self.assertTrue(h.needs_update(BASE, UID, other, E))
        self.assertEqual([r['state'] for r in h.rows(BASE, UID)], ['downloaded','installed'])
        self.assertNotIn('session', self.settings.value(h.key(BASE,UID)))
    def test_new_release_reappears_and_verified_downgrade(self):
        self.record('installed')
        self.assertTrue(self.h.needs_update(BASE,UID,D,dict(E,version='RC3.9.8-PitWall')))
        self.assertFalse(self.h.needs_update(BASE,UID,D,dict(E,version='RC3.9.6-PitWall')))
        self.assertTrue(self.h.needs_update(BASE,UID,D,dict(E,sha256='b'*64)))
        self.assertTrue(self.h.needs_update(BASE,UID,D,dict(E,channel='standard',version='RC3.9.7')))
        self.record('installed','RC3.9.6-PitWall')
        self.assertTrue(self.h.needs_update(BASE,UID,D,E))
    def test_corruption_preserved(self):
        key=self.h.key(BASE,UID); self.settings.setValue(key,'invalid')
        with self.assertRaises(ValueError):self.record('installed')
        self.assertEqual(self.settings.value(key),'invalid')
    def test_owned_authorized_unique_devices(self):
        self.assertEqual(owned_devices([ROW],UID),[D])
        for rows in ([dict(ROW,owner_id='other')],[dict(ROW,firmware_enabled=False)],[ROW,ROW],[dict(ROW,model='T42')]):
            self.assertEqual(owned_devices(rows,UID),[])
    def test_only_signed_compatible_catalogs(self):
        key=Ed25519PrivateKey.generate(); payload=json.dumps(E).encode()
        signed=json.dumps(dict(payload=base64.b64encode(payload).decode(),signature=base64.b64encode(key.sign(payload)).decode())).encode()
        with patch.object(notices.catalog,'PUBLIC_KEY',key.public_key().public_bytes_raw()),patch.object(notices,'fetch_package_file',return_value=signed):
            entries,errors=notices.check_catalogs([D]);self.assertEqual(entries[D.firmware_model],E);self.assertFalse(errors)
        with patch.object(notices,'fetch_package_file',return_value=signed),patch.object(notices,'load_firmware',side_effect=ValueError()):
            entries,errors=notices.check_catalogs([D]);self.assertFalse(entries);self.assertTrue(errors)

class FakeAccount(QObject):
    changed=Signal()
    epoch=5;registry_valid=True;active_project=(BASE,'public-example')
    session=('private-test-token',UID,'test@example.invalid');rows=[ROW]
    def is_logged_in(self):return self.session is not None

class QtTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.settings=QSettings(str(Path(self.temp.name)/'history.ini'),QSettings.IniFormat)
        self.window=QWidget();self.window.goats_account=FakeAccount();self.window.show_page=lambda i:None
        with patch.object(notices,'Thread'),patch.object(notices,'QSettings',return_value=self.settings):
            self.c=notices.FirmwareNotices(self.window,QVBoxLayout(self.window))
    def tearDown(self):
        if self.c.dialog:self.c.dialog.close()
        self.window.close();self.window.deleteLater();self.app.processEvents();self.temp.cleanup()
    def test_old_account_callbacks_ignored_popup_once(self):
        c=self.c;c.received(4,{D.firmware_model:E},[]);self.assertFalse(c.shown)
        c.received(5,{D.firmware_model:E},[])
        self.assertIn(D.serial,c.banner.text());self.assertIn(E['version'],c.banner.text());self.assertIsNotNone(c.dialog)
        c.dialog.close();c.received(5,{D.firmware_model:E},[]);self.assertIsNone(c.dialog)
        self.window.goats_account.session=None;c.changed();c.received(5,{D.firmware_model:E},[])
        self.assertFalse(c.shown);self.assertFalse(c.history_button.isEnabled())
    def test_verified_install_suppresses_popup(self):
        c=self.c;ctx=dict(base=BASE,session=['token',UID,'user'])
        c.record(ctx,D,E['version'],E['sha256'],'downloaded');self.assertTrue(c.history.needs_update(BASE,UID,D,E))
        c.record(ctx,D,E['version'],E['sha256'],'installed');c.received(5,{D.firmware_model:E},[])
        self.assertIsNone(c.dialog);self.assertIn('Nessun nuovo',c.banner.text())
    def test_backend_receipt_only_after_success(self):
        import goats_firmware_usb as usb
        from goats_update_access import Access
        access=Access(BASE,'sb_publishable_example',('token',UID,'user'),D)
        for result,marker in ((True,'GOATS_UPDATED=verified'),(False,'GOATS_COMPARISON=same')):
            with patch.object(usb,'read_access',return_value=access),patch.object(usb,'update_firmware',return_value=result),patch('sys.stdout',io.StringIO()) as output:
                self.assertEqual(usb.main(['update','RLCD_MONO_42','example.json','COM1']),0)
            self.assertIn(marker,output.getvalue())
        with patch.object(usb,'read_access',return_value=access),patch.object(usb,'update_firmware',side_effect=ValueError('verification failed')),patch('sys.stdout',io.StringIO()) as output,patch('sys.stderr',io.StringIO()):
            self.assertEqual(usb.main(['update','RLCD_MONO_42','example.json','COM1']),1)
            self.assertNotIn('GOATS_UPDATED',output.getvalue())


# Exercise the real panel callbacks with the existing simulated USB process.
from test_goats_update_policy import ProcessFlowTests, SESSION, R42, BASE as POLICY_BASE
from PySide6.QtCore import QProcess
from PySide6.QtWidgets import QMessageBox

class ReceiptFlowTests(ProcessFlowTests):
    def setup_panel(self):
        with patch.object(notices, 'Thread'):
            window = super().setup_panel()
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        window.firmware_notices.history = History(QSettings(str(Path(self.temp.name)/'receipts.ini'),QSettings.IniFormat))
        return window
    def test_completed_flash_saved_for_original_account_after_logout(self):
        window=self.setup_panel();self.identify_and_choose(window)
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.Yes):window.firmware_controls['start'].click()
        process=window.firmware_update_process;process.started.emit();process.feed('GOATS_READY=nonce\n')
        window.goats_account.logout();process.feed('GOATS_UPDATED=verified\n');process.finish()
        rows=window.firmware_notices.history.rows(POLICY_BASE,SESSION[1])
        self.assertEqual(len(rows),1);self.assertEqual(rows[0]['state'],'installed');self.assertEqual(rows[0]['mac'],R42.mac)
        window.deleteLater();window.goats_account.deleteLater()
    def test_unverified_exit_does_not_create_installation_receipt(self):
        window=self.setup_panel();self.identify_and_choose(window)
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.Yes):window.firmware_controls['start'].click()
        window.firmware_update_process.finish()
        self.assertFalse(window.firmware_notices.history.rows(POLICY_BASE,SESSION[1]))
        window.deleteLater();window.goats_account.deleteLater()
    def test_compare_same_records_existing_installation(self):
        window=self.setup_panel();self.identify_and_choose(window)
        path=window.firmware_controls['package'].text()
        with patch('goats_firmware_usb_ui.QFileDialog.getOpenFileName',return_value=(path,'')):window.firmware_controls['browse'].click()
        process=window.firmware_update_process;process.feed('GOATS_COMPARISON=same\n');process.finish()
        self.assertEqual(window.firmware_notices.history.rows(POLICY_BASE,SESSION[1])[0]['state'],'installed')
        self.assertFalse(window.firmware_controls['start'].isEnabled())
        window.deleteLater();window.goats_account.deleteLater()

if __name__ == '__main__': unittest.main()
