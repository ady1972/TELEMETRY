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
