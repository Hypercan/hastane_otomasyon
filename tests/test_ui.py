import io
import json
import unittest
from pathlib import Path
from unittest.mock import patch
try:
    from streamlit.testing.v1 import AppTest
except ImportError:
    AppTest = None


@unittest.skipIf(AppTest is None, 'Streamlit kurulu değil')
class StreamlitTests(unittest.TestCase):
    def test_chat_render_response_and_reset(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run()
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.chat_input), 1)
        session = app.session_state['session_id']
        data = {'output': 'Demo randevunuz oluşturuldu.', 'appointment': {
            'id': 'MHRS-ABCDEF123456', 'department': 'Dahiliye',
            'starts_at': '2099-12-10T14:00:00+03:00', 'status': 'scheduled'}}
        with patch('urllib.request.urlopen', return_value=io.BytesIO(json.dumps(data).encode())) as call:
            app.chat_input[0].set_value('Dahiliye yarın 14:00 randevu almak istiyorum').run()
            payload = json.loads(call.call_args.args[0].data)
            self.assertEqual(payload['session_id'], session)
        self.assertEqual(len(app.exception), 0)
        self.assertEqual(len(app.chat_message), 2)
        self.assertEqual(len(app.dataframe), 1)
        self.assertIn('Demo randevunuz', app.chat_message[1].markdown[0].value)
        app.sidebar.button[0].click().run()
        self.assertNotEqual(app.session_state['session_id'], session)
        self.assertEqual(len(app.chat_message), 0)

    def test_connection_failure_is_visible(self):
        app = AppTest.from_file(str(Path(__file__).resolve().parents[1] / 'app.py')).run()
        with patch('urllib.request.urlopen', side_effect=TimeoutError):
            app.chat_input[0].set_value('merhaba').run()
        self.assertEqual(len(app.exception), 0)
        self.assertIn('ulaşılamadı', app.chat_message[1].markdown[0].value)
