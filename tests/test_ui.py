import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None

APP = str(Path(__file__).resolve().parents[1] / 'app.py')


@unittest.skipIf(AppTest is None, 'Streamlit kurulu değil')
class StreamlitTests(unittest.TestCase):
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
