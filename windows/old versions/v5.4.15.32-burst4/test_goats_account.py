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

    @patch('goats_account.requests.post')
    @patch('goats_account.read_identity')
    def test_claim(self, read, post):
        from goats_account import claim
        identity = ('AABBCCDDEEFF', 'GOATS-R42-000001')
        session = ('token', UID, 'a@example.com')
        read.return_value = ('changed', identity[1])
        with self.assertRaises(RuntimeError):
            claim(BASE, 'example', session, 'COM1', identity, 'a'*32)
        post.assert_not_called()
        read.return_value = identity
        post.return_value = Mock(status_code=204)
        claim(BASE, 'example', session, 'COM1', identity, 'a'*32)
        self.assertEqual(post.call_args.kwargs['json']['p_mac'], identity[0])
        self.assertEqual(post.call_args.kwargs['json']['p_serial'], identity[1])

    @patch('goats_account.requests.post')
    def test_signup(self, post):
        from goats_account import signup
        post.return_value = Mock(status_code=200)
        signup(BASE, 'example', {})
        self.assertEqual(post.call_args.args[0], BASE + '/auth/v1/signup')

    def test_existing_settings(self):
        from goats_account import connection
        settings = Mock()
        settings.value.side_effect = [BASE, 'sb_publishable_example']
        with patch('goats_account.Path.exists', return_value=False):
            self.assertEqual(connection(settings), (BASE, 'sb_publishable_example'))

    def test_config(self):
        from goats_account import connection
        import json
        with patch('goats_account.Path.exists', return_value=True), patch('goats_account.Path.read_text') as read:
            read.return_value = json.dumps(dict(project=BASE, publishable='sb_publishable_example'))
            self.assertEqual(connection(None), (BASE, 'sb_publishable_example'))
            read.return_value = json.dumps(dict(project=BASE, publishable='sb_secret_example'))
            with self.assertRaises(ValueError):
                connection(None)

    @patch('serial.Serial')
    def test_write_only_blank_and_verify(self, factory):
        from goats_account import synchronize
        link = factory.return_value.__enter__.return_value
        empty = b'GID_DATA R42 AABBCCDDEEFF - -\n'
        full = b'GID_DATA R42 AABBCCDDEEFF GOATS-R42-000001 DEV\n'
        ack = b'GID_OK AABBCCDDEEFF GOATS-R42-000001 DEV\n'
        args = ('COM3', 'AABBCCDDEEFF', 'GOATS-R42-000001', 'DEV')
        link.readline.side_effect = [empty, ack, full]
        self.assertEqual(synchronize(*args), args[1:3])
        for answers in ([full], [empty.replace(b'AA', b'BB')], [empty, ack, empty],
                        [empty, b'GID_ERR MENU\n']):
            link.readline.side_effect = answers
            with self.assertRaises(RuntimeError):
                synchronize(*args)

    @patch('requests.post')
    @patch('goats_firmware_usb.read_touch_mac')
    def test_touch(self, read, post):
        from goats_account import claim_touch
        post.return_value = Mock(status_code=204)
        read.return_value='AABBCCDDEEFF'
        for model,prefix in [('GUITION_43','G43'),('OSPTEK_TOUCH_42','T42')]:
            number=f'GOATS-{prefix}-000001'
            claim_touch(BASE, 'example', ('token',UID,'user'), 'COM3',model,number,'a'*32)
            read.assert_called_with('COM3',model)
            self.assertEqual(post.call_args.kwargs['json']['p_serial'],number)

    @patch('requests.post')
    def test_permission(self,post):
        from goats_firmware_usb import require_firmware
        import json
        with patch('goats_firmware_usb.Path.read_text', return_value=json.dumps(dict(project=BASE,publishable='sb_publishable_example'))):
            post.return_value=response(True)
            require_firmware('AABBCCDDEEFF')
            for invalid in [response(False),response('true'),Mock(status_code=404)]:
                post.return_value=invalid
                with self.assertRaises(ValueError):
                    require_firmware('AABBCCDDEEFF')
