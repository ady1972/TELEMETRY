import base64
from hashlib import sha256
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import Mock, patch

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from PySide6.QtCore import QCoreApplication, QEvent
from PySide6.QtWidgets import QApplication, QMessageBox
import goats_firmware_usb as fw
from goats_update_access import Access
from test_goats_update_policy import ProcessFlowTests, R42, BASE, KEY, SESSION

MODEL='RLCD_MONO_42'
OLD='RC3.9.6-PitWall'
NEW='RC3.9.7-PitWall'
IMAGE=b'a'*256

def envelope(key,version,model=MODEL):
    entry=dict(schema=1,model=model,channel='pitwall',version=version,size=len(IMAGE),sha256=sha256(IMAGE).hexdigest())
    payload=json.dumps(entry).encode()
    return json.dumps(dict(payload=base64.b64encode(payload).decode(),signature=base64.b64encode(key.sign(payload)).decode())).encode(),entry

class ArchiveTests(unittest.TestCase):
    def test_requested_older_version_downloads_its_signed_sidecar_not_latest(self):
        key=Ed25519PrivateKey.generate();signed,entry=envelope(key,OLD)
        seen=[]
        def fetch(url,limit):
            seen.append(url)
            if url.endswith('.catalog.json'):return signed
            if url.endswith('.json'):return json.dumps({k:entry[k] for k in ('model','version','size','sha256')}).encode()
            return IMAGE
        with tempfile.TemporaryDirectory() as tmp,patch.object(fw.catalog,'PUBLIC_KEY',key.public_key().public_bytes_raw()),patch.object(fw,'fetch_package_file',side_effect=fetch),patch.object(fw,'load_firmware',return_value=(OLD,IMAGE)),patch.dict(fw.DOWNLOAD_VERSIONS,{MODEL:'RC3.9.9'}):
            path=fw.download_package(MODEL,Path(tmp),'pitwall',OLD)
            self.assertEqual(path.with_suffix('.bin').read_bytes(),IMAGE)
            self.assertEqual(json.loads(path.read_text())['version'],OLD)
            self.assertTrue(path.with_suffix('.catalog.json').exists())
        self.assertTrue(seen[0].endswith('GOATS-'+MODEL+'-'+OLD+'.catalog.json'))
        self.assertFalse(any(url.endswith('/catalog.json') for url in seen))
    def test_wrong_version_wrong_model_and_invalid_signature_are_rejected(self):
        key=Ed25519PrivateKey.generate()
        for signed in (envelope(key,NEW)[0],envelope(key,OLD,'GUITION_43')[0],b'{}'):
            with tempfile.TemporaryDirectory() as tmp,patch.object(fw.catalog,'PUBLIC_KEY',key.public_key().public_bytes_raw()),patch.object(fw,'fetch_package_file',return_value=signed):
                with self.assertRaises(ValueError):fw.download_package(MODEL,Path(tmp),'pitwall',OLD)
    def test_identity_incompatible_versions_and_variant_rejected_before_fetch(self):
        with patch.object(fw,'fetch_package_file') as fetch:
            for version,channel in [('RC3.8-PitWall','pitwall'),(OLD,'standard'),('RC3.9.6-../../PitWall','pitwall')]:
                with self.assertRaises(ValueError):fw.download_package(MODEL,Path('unused'),channel,version)
            fetch.assert_not_called()
    def test_list_only_verified_versions_for_detected_model_and_channel(self):
        key=Ed25519PrivateKey.generate();version='RC3.9.8-PitWall';signed,_=envelope(key,version)
        tree=json.dumps(dict(tree=[dict(type='blob',path='signed-v4/'+MODEL+'/pitwall/GOATS-'+MODEL+'-'+version+'.catalog.json'),dict(type='blob',path='signed-v4/'+MODEL+'/pitwall/GOATS-'+MODEL+'-RC3.8-PitWall.catalog.json')])).encode()
        def fetch(url,limit):return tree if '/git/trees/' in url else signed
        with patch.object(fw.catalog,'PUBLIC_KEY',key.public_key().public_bytes_raw()),patch.object(fw,'fetch_package_file',side_effect=fetch),patch.object(fw.Path,'glob',return_value=[]):
            rows,warning=fw.available_releases(MODEL,'pitwall')
            self.assertEqual([r['version'] for r in rows],[version]);self.assertFalse(warning)
        with patch.object(fw,'fetch_package_file') as fetch:
            with self.assertRaises(ValueError):fw.available_releases('GUITION_43','pitwall')
            fetch.assert_not_called()

class DowngradeTests(unittest.TestCase):
    def update(self,permit, *,owned=True,current=NEW):
        header=bytearray(112);header[48:48+len(current)]=current.encode()
        loader=Mock();loader.read_flash.return_value=bytes(header)
        device=Mock();device.run_stub.return_value=loader
        cm=Mock();cm.__enter__=Mock(return_value=device);cm.__exit__=Mock(return_value=False)
        commit=Mock()
        with patch.object(fw,'load_firmware',return_value=(OLD,IMAGE)),patch.object(fw,'connect_bootloader',return_value=cm),patch.object(fw,'check_device'),patch.object(fw,'verify_boot_identity',return_value=(0,0x10000)),patch.object(fw,'matches_installed_image',return_value=False),patch.object(fw,'require_owned_device',side_effect=None if owned else ValueError('not owner')),patch.object(fw,'require_firmware'),patch.object(fw,'factory_mac',return_value=R42.mac),patch.object(fw,'esptool_main') as write,patch.object(fw,'restart_application') as restart,patch.object(fw,'verify_after_restart') as verify:
            if not permit or not owned:
                with self.assertRaises(ValueError):fw.update_firmware(MODEL,Path('unused'),'COM1',access=Access(BASE,KEY,SESSION,R42),commit=commit,allow_downgrade=permit)
                write.assert_not_called();commit.assert_not_called();verify.assert_not_called()
            else:
                self.assertTrue(fw.update_firmware(MODEL,Path('unused'),'COM1',access=Access(BASE,KEY,SESSION,R42),commit=commit,allow_downgrade=True))
                self.assertEqual(write.call_args.args[0][-2],'0x10000')
                self.assertNotIn('erase_flash',write.call_args.args[0]);self.assertNotIn('--erase-all',write.call_args.args[0])
                commit.assert_called_once();restart.assert_called_once();verify.assert_called_once_with('COM1',R42)
    def test_no_downgrade_write_without_explicit_permission(self):self.update(False)
    def test_confirmed_downgrade_only_writes_verified_application_slot(self):self.update(True)
    def test_downgrade_permission_does_not_bypass_ownership(self):self.update(True,owned=False)

class SelectorTests(unittest.TestCase):
    setup_panel=ProcessFlowTests.setup_panel
    identify_and_choose=ProcessFlowTests.identify_and_choose
    @classmethod
    def setUpClass(cls):cls.app=QApplication.instance() or QApplication([])
    def setUp(self):
        self.loader=patch('goats_firmware_usb_ui.ReleaseLoader.start');self.start=self.loader.start();self.addCleanup(self.loader.stop)
        self.window=self.setup_panel();self.identify_and_choose(self.window)
    def tearDown(self):
        self.window.goats_account.deleteLater();self.window.deleteLater();QCoreApplication.sendPostedEvents(None,QEvent.DeferredDelete)
    def releases(self):
        manifest=str(Path(__file__).parent/'firmware'/('GOATS-'+MODEL+'-'+OLD+'.json'))
        rows=[dict(version=NEW,source='online'),dict(version=OLD,source='bundled',manifest=manifest)]
        token=self.start.call_args.args[0]
        self.window.firmware_release_loader.loaded.emit(token,rows,'')
    def test_selector_older_firmware_confirms_downgrade_and_passes_permission(self):
        self.releases();c=self.window.firmware_controls;p=self.window.firmware_update_process
        c['versions'].setCurrentIndex(1)
        self.assertFalse(c['start'].isEnabled());self.assertEqual(c['package'].text(),'')
        c['download'].click();p.feed('GOATS_COMPARISON=older\n');p.finish()
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.Yes) as confirm:c['start'].click()
        self.assertIn('CONFERMA DOWNGRADE',confirm.call_args.args[2]);self.assertEqual(p.arguments[-1],'--allow-downgrade')
    def test_cancel_downgrade_and_select_new_online_version(self):
        self.releases();c=self.window.firmware_controls;p=self.window.firmware_update_process
        c['versions'].setCurrentIndex(1);c['download'].click();p.feed('GOATS_COMPARISON=older\n');p.finish()
        with patch('goats_firmware_usb_ui.QMessageBox.question',return_value=QMessageBox.No):c['start'].click()
        self.assertEqual(p.state(),p.NotRunning)
        c['versions'].setCurrentIndex(0);c['download'].click()
        self.assertEqual(p.arguments[-1],NEW);self.assertEqual(p.arguments[-6],'download')
    def test_stale_list_after_port_change_is_ignored(self):
        token=self.start.call_args.args[0];c=self.window.firmware_controls
        c['port'].setCurrentIndex(-1)
        self.window.firmware_release_loader.loaded.emit(token,[dict(version=NEW,source='online')],'')
        self.assertEqual(c['versions'].count(),1);self.assertIsNone(c['versions'].currentData())
        self.assertFalse(c['download'].isEnabled())

if __name__=='__main__':unittest.main()
