import json
import tempfile
import threading
import unittest
from pathlib import Path
from http.server import ThreadingHTTPServer
from urllib.error import HTTPError
from urllib.request import Request, urlopen
from mhrs.api import make_handler
from mhrs.service import AppointmentService


class HttpTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.server = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(AppointmentService(Path(self.temp.name) / 'db.sqlite3')))
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self.base = f'http://127.0.0.1:{self.server.server_port}'

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        self.temp.cleanup()

    def test_health_and_not_found(self):
        with urlopen(self.base + '/health') as response:
            self.assertEqual(json.load(response)['status'], 'ok')
        with self.assertRaises(HTTPError) as caught:
            urlopen(self.base + '/missing')
        self.assertEqual(caught.exception.code, 404)

    def test_http_command_crud_and_session_scoping(self):
        def command(action, session='http-crud-owner', **fields):
            body = json.dumps({'session_id': session, 'command': {'action': action, **fields}}).encode()
            with urlopen(Request(self.base + '/v1/commands', data=body, headers={'Content-Type': 'application/json'})) as r:
                return json.load(r)
        row = command('create', department='Dahiliye', date='2099-12-10', time='14:00')['appointment']
        key = row['id']
        self.assertEqual(command('list')['appointments'][0]['id'], key)
        self.assertEqual(command('list', session='other-http-owner')['appointments'], [])
        self.assertEqual(command('update', appointment_id=key, changes={'time': '15:00'})['code'], 'updated')
        self.assertEqual(command('cancel', appointment_id=key)['code'], 'cancelled')
        self.assertEqual(command('delete', appointment_id=key)['code'], 'deleted')
        self.assertEqual(command('list', include_cancelled=True)['appointments'], [])

    def test_http_book_cancel_and_bad_body(self):
        def post(payload):
            request = Request(self.base + '/v1/chat', data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'})
            with urlopen(request) as response:
                self.assertIn('application/json', response.headers['Content-Type'])
                return json.load(response)
        payload = {'message': 'Dahiliye 10.12.2099 14:00 randevu almak istiyorum', 'session_id': 'http-test-session'}
        booked = post(payload)
        self.assertEqual(booked['code'], 'booked')
        payload['message'] = booked['appointment']['id'] + ' iptal et'
        self.assertEqual(post(payload)['code'], 'cancelled')
        for body in [b'{', b'[]', b'{}']:
            with self.subTest(body=body):
                with self.assertRaises(HTTPError) as caught:
                    urlopen(Request(self.base + '/v1/chat', data=body))
                self.assertEqual(caught.exception.code, 400)
