import base64
import json
import unittest
from unittest.mock import patch, Mock
from PySide6.QtWidgets import QApplication
import goats_account as account
from goats_visibility import filter_rows
from goats_firmware_inventory import VERSION, MODELS

class Changes(unittest.TestCase):
    def test_remember_restore_forget(self):
        app = QApplication.instance() or QApplication([])
        project = 'https://example.supabase.co'
        credentials = dict(email='user@example.org', password='example')
        with patch.object(account, 'vault', return_value=credentials) as vault, \
             patch.object(account, 'connection', return_value=(project, 'key')), \
             patch.object(account, 'Thread'), \
             patch('goats_firmware_inventory_ui.Thread'):
            panel = account.Account()
            panel.restore_login()
            vault.assert_called_once_with(project, 'read')
            self.assertFalse(panel.password.text())
            panel.received(panel.epoch, (('session','uid',credentials['email']),False,[]), '')
            vault.assert_called_with(project, 'save', credentials)
            panel.logout()
            vault.assert_called_with(project, 'delete')
            self.assertFalse(panel.is_logged_in())
            panel.deleteLater()

    def test_automatic_and_manual(self):
        model, v = 'GUITION_43','1.0.25'
        key = model,v,'standard'
        rows = {key: {}}
        stem = f'signed-v4/{model}/standard/GOATS-{model}-{v}'
        packs = dict(sha='a'*40, tree=[dict(type='blob',path=stem+ext) for ext in ('.bin','.catalog.json')])
        config = {m:[] for m in MODELS}
        def fetch(*args):
            return dict(content=base64.b64encode(json.dumps(config).encode()))
        def run():
            return filter_rows(rows,packs,fetch,MODELS,VERSION)
        with patch('goats_visibility.requests.get',return_value=Mock(status_code=200,content=b'{}')):
            with self.assertRaises(ValueError):
                run()
            with patch('goats_visibility.verify_catalog',return_value=dict(version=v)):
                self.assertEqual(run(),rows)
            config['_hiddenSigned'] = [model+'/'+v]
            self.assertEqual(run(),{})
            config[model].append(v)
            self.assertEqual(run(),rows)
            del config[model]
            with self.assertRaises(ValueError):
                run()

class WindowsCredentials(unittest.TestCase):
    def test_windows_unicode_round_trip(self):
        import goats_credentials as module
        from types import SimpleNamespace
        store = {}
        def write(entry, flags):
            value = entry['CredentialBlob']
            if not isinstance(value, str):
                raise TypeError('Expected Unicode')
            store[entry['TargetName']] = value.encode('utf-16-le')
        def read(target, kind, flags):
            if target not in store:
                exc = OSError()
                exc.winerror = 1168
                raise exc
            return {'CredentialBlob':store[target]}
        api = SimpleNamespace(CRED_TYPE_GENERIC=1, CRED_PERSIST_LOCAL_MACHINE=2,
                              CredWrite=write, CredRead=read,
                              CredDelete=lambda target,*args:store.pop(target))
        with patch.object(module, 'sys', SimpleNamespace(platform='win32')), \
             patch.dict('sys.modules',win32cred=api):
            creds = dict(email='user@example.org',password='àè🔒')
            module.vault('project', 'save', creds)
            self.assertEqual(module.vault('project', 'read'),creds)
            self.assertIsNone(module.vault('other', 'read'))
            module.vault('project', 'delete')
            self.assertIsNone(module.vault('project', 'read'))
