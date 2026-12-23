import io
import json
import os
import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
from mhrs.parser import TZ
from mhrs.service import AppointmentService
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None

APP = str(Path(__file__).resolve().parents[1] / 'app.py')


@unittest.skipIf(AppTest is None, 'Streamlit kurulu değil')
class StreamlitTests(unittest.TestCase):
    def test_shared_workspace_requires_password_before_any_network(self):
        with patch.dict(os.environ, {'MHRS_SHARED_WORKSPACE': 'classroom-demo', 'MHRS_DEMO_PASSWORD': ''}):
            with patch('urllib.request.urlopen') as network:
                app = AppTest.from_file(APP).run()
                self.assertIn('parolası', app.error[0].value)
                self.assertEqual(len(app.chat_input), 0)
                network.assert_not_called()

    def test_login_wrong_password_and_logout_block_network(self):
        with patch.dict(os.environ, {'MHRS_SHARED_WORKSPACE': 'classroom-demo', 'MHRS_DEMO_PASSWORD': 'test-only-password'}):
            with patch('urllib.request.urlopen', side_effect=lambda *a, **k: io.BytesIO(b'{"appointments": []}')) as network:
                app = AppTest.from_file(APP).run()
                network.assert_not_called()
                app.text_input[0].set_value('wrong')
                app.button[0].click().run()
                self.assertIn('yanlış', app.error[0].value)
                network.assert_not_called()
                app.text_input[0].set_value('test-only-password')
                app.button[0].click().run()
                self.assertEqual(len(app.chat_input), 1)
                network.assert_called()
                network.reset_mock()
                app.sidebar.button[1].click().run()
                self.assertEqual(len(app.chat_input), 0)
                network.assert_not_called()

    def test_two_browsers_share_table_with_separate_conversations_and_private_token(self):
        calls = []
        def response(request, **kwargs):
            calls.append((request.full_url, json.loads(request.data), dict(request.header_items())))
            data = {'appointments': []} if request.full_url.endswith('/v1/commands') else {'output': 'Tamam.'}
            return io.BytesIO(json.dumps(data).encode())
        env = {'MHRS_SHARED_WORKSPACE': 'classroom-demo', 'MHRS_DEMO_PASSWORD': 'test-only-password', 'MHRS_N8N_WEBHOOK_TOKEN': 'test-only-token'}
        with patch.dict(os.environ, env), patch('urllib.request.urlopen', side_effect=response):
            browsers = []
            for _ in range(2):
                app = AppTest.from_file(APP).run()
                app.text_input[0].set_value('test-only-password')
                app.button[0].click().run()
                app.chat_input[0].set_value('Randevuları göster').run()
                self.assertEqual(len(app.exception), 0)
                browsers.append(app)
            self.assertNotEqual(browsers[0].session_state['conversation_id'], browsers[1].session_state['conversation_id'])
            self.assertTrue(all(payload['session_id'] == 'classroom-demo' for _, payload, _ in calls))
            for url, _, headers in calls:
                self.assertEqual(headers.get('X-mhrs-token'), None if url.endswith('/v1/commands') else 'test-only-token')

    def test_chat_table_and_new_conversation_preserves_records(self):
        row = {'id': 'MHRS-ABCDEF123456', 'department': 'Dahiliye', 'starts_at': '2099-12-10T14:00:00+03:00', 'status': 'scheduled'}
        def response(request, **kwargs):
            data = {'appointments': [row]} if request.full_url.endswith('/v1/commands') else {'output': 'Demo randevunuz oluşturuldu.'}
            return io.BytesIO(json.dumps(data).encode())
        with patch('urllib.request.urlopen', side_effect=response):
            app = AppTest.from_file(APP).run()
            session = app.session_state['session_id']
            conversation = app.session_state['conversation_id']
            app.chat_input[0].set_value('Yarın Dahiliye için 14:00 ayır').run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(app.chat_message), 2)
            self.assertEqual(len(app.dataframe), 1)
            self.assertIn('oluşturuldu', app.chat_message[1].markdown[0].value)
            app.sidebar.button[0].click().run()
            self.assertEqual(app.session_state['session_id'], session)
            self.assertNotEqual(app.session_state['conversation_id'], conversation)
            self.assertEqual(len(app.chat_message), 0)
            self.assertEqual(len(app.dataframe), 1)

    def test_table_reads_database_and_hides_cancelled_records(self):
        row = {'id': 'MHRS-ABCDEF123456', 'department': 'Dahiliye', 'starts_at': '2099-12-10T14:00:00+03:00', 'status': 'cancelled'}
        with patch('urllib.request.urlopen', side_effect=lambda *a, **k: io.BytesIO(json.dumps({'appointments': [row]}).encode())):
            app = AppTest.from_file(APP).run()
            self.assertEqual(len(app.dataframe), 0)
            app.checkbox[0].check().run()
            self.assertEqual(len(app.dataframe), 1)
            self.assertEqual(app.dataframe[0].value.iloc[0]['Durum'], 'İptal')

    def test_connection_failure_is_visible(self):
        with patch('urllib.request.urlopen', side_effect=TimeoutError):
            app = AppTest.from_file(APP).run()
            app.chat_input[0].set_value('merhaba').run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn('bağlantısı kurulamadı', app.chat_message[1].markdown[0].value)

    def test_example_fills_chat_without_submitting_appointment(self):
        calls = []

        def response(request, **kwargs):
            calls.append(request.full_url)
            return io.BytesIO(b'{"appointments": []}')

        with patch('urllib.request.urlopen', side_effect=response):
            app = AppTest.from_file(APP).run()
            example = next(b for b in app.button if b.label.startswith('Yarın Dahiliye'))
            example.click().run()
            self.assertEqual(len(app.exception), 0)
            self.assertEqual(len(app.chat_message), 0)
            self.assertTrue(all(url.endswith('/v1/commands') for url in calls))
            self.assertEqual(app.chat_input[0].proto.value, example.label)

    def test_reminder_buttons_persist_actual_appointment_status(self):
        now = datetime(2026, 12, 9, 15, 0, tzinfo=TZ)
        with tempfile.TemporaryDirectory() as directory:
            service = AppointmentService(Path(directory) / 'db.sqlite3')

            def response(request, **kwargs):
                return io.BytesIO(json.dumps(service.command(json.loads(request.data), now)).encode())

            with patch('urllib.request.urlopen', side_effect=response):
                app = AppTest.from_file(APP).run()
                session = app.session_state['session_id']
                for time in ('14:00', '15:00'):
                    service.command({'session_id': session, 'command': {'action': 'create', 'department': 'Dahiliye', 'date': '2026-12-10', 'time': time}}, now)
                app.run()
                self.assertEqual(len(app.exception), 0)
                yes = next(b for b in app.button if b.label == 'Evet, geleceğim')
                yes.click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertIn('Teyitli', app.dataframe[0].value['Durum'].tolist())
                no = next(b for b in app.button if b.label == 'Hayır, iptal et')
                no.click().run()
                self.assertEqual(len(app.exception), 0)
                self.assertEqual(len(app.dataframe[0].value), 1)
                app.checkbox[0].check().run()
                self.assertEqual(app.dataframe[0].value['Durum'].tolist(), ['Teyitli', 'İptal'])
