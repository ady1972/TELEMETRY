import unittest
from unittest.mock import patch, Mock
from goats_account import fetch, project_url

UID = '00000000-0000-4000-8000-000000000001'
BASE = 'https://' + 'a'*20 + '.supabase.co'


def response(data):
    return Mock(status_code=200, json=Mock(return_value=data))


class AccountTests(unittest.TestCase):
    def test_url(self):
        self.assertEqual(project_url(BASE + '/'), BASE)
        with self.assertRaises(ValueError):
            project_url(BASE + '.invalid')

    @patch('goats_account.requests.request')
    def test_visibility(self, request):
        auth = dict(access_token='test', user=dict(id=UID, email='a@example.com'))
        rows = [dict(owner_id=UID), dict(owner_id=None), dict(owner_id='other')]
        for admin in (False, True):
            request.side_effect = [response(auth), response(admin), response(rows)]
            _, role, visible = fetch(BASE, 'example', credentials={})
            self.assertEqual(role, admin)
            self.assertEqual(visible, rows if admin else rows[:1])
            self.assertEqual('owner_id=eq.' in request.call_args.args[1], not admin)

    @patch('goats_account.requests.request')
    def test_invalid_login(self, request):
        request.return_value = Mock(status_code=401)
        with self.assertRaises(RuntimeError):
            fetch(BASE, 'example', credentials={})
