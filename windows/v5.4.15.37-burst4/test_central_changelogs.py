import json
import unittest
from unittest.mock import Mock, patch

import requests

import goats_firmware_changelogs as changelogs
from goats_firmware_inventory_ui import changelog


class CentralChangelogTests(unittest.TestCase):
    def setUp(self):
        state = patch.object(changelogs, "_online", {})
        state.start()
        self.addCleanup(state.stop)

    def serve(self, body):
        response = Mock(status_code=200)
        response.iter_content.return_value = [body]
        with patch.object(changelogs.requests, "get") as get:
            get.return_value.__enter__.return_value = response
            changelogs.refresh_notes()
            get.assert_called_once_with(changelogs.URL, stream=True, timeout=(3, 5), allow_redirects=False)

    def test_remote_notes_override_bundled_and_follow_model_and_version(self):
        self.serve(json.dumps({"OSPTEK_TOUCH_42": {"1.0.0": {"notes": ["Nota aggiornata"]}}}).encode())
        self.assertEqual(changelog({"model": "OSPTEK_TOUCH_42", "version": "1.0.0"}), "Nota aggiornata")
        self.assertIn("Identità commerciale", changelog({"model": "GUITION_43", "version": "1.0.23"}))
        self.serve(json.dumps({"OSPTEK_TOUCH_42": {"1.0.0": {"notes": ["Nota successiva"]}}}).encode())
        self.assertEqual(changelogs.notes_for("OSPTEK_TOUCH_42", "1.0.0"), ("Nota successiva",))

    def test_offline_keeps_bundled_or_last_valid_catalog(self):
        with patch.object(changelogs.requests, "get", side_effect=requests.Timeout):
            changelogs.refresh_notes()
        self.assertIn("PINOUT_V2", changelogs.notes_for("OSPTEK_TOUCH_42", "1.0.0")[0])
        self.serve(b'{"OSPTEK_TOUCH_42":{"1.0.0":{"notes":["Valida"]}}}')
        self.serve(b'{"OSPTEK_TOUCH_42":{"1.0.0":{"notes":[42]}}}')
        self.serve(b'x' * (changelogs.MAX_BYTES + 1))
        self.assertEqual(changelogs.notes_for("OSPTEK_TOUCH_42", "1.0.0"), ("Valida",))
