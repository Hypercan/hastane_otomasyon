import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime
from pathlib import Path
from mhrs.parser import TZ, parse
from mhrs.service import AppointmentService

NOW = datetime(2026, 12, 9, 15, 0, tzinfo=TZ)
BOOK = "Yarın saat 14:00 için Dahiliye randevusu almak istiyorum."


class ParserTests(unittest.TestCase):
    def test_turkish_booking(self):
        result = parse(BOOK, NOW)
        self.assertEqual((result['intent'], result['department'], result['date'], result['time']),
                         ('book', 'Dahiliye', '2026-12-10', '14:00'))
        polite = parse('Ne olur ' + BOOK, NOW)
        self.assertEqual((polite['intent'], polite['errors']), ('book', []))
        polite = parse('Ne olur MHRS-ABCDEF123456 randevumu iptal et', NOW)
        self.assertEqual((polite['intent'], polite['errors']), ('cancel', []))

    def test_aliases_and_suffixes(self):
        for text, name in [("İÇ HASTALIKLARI", "Dahiliye"), ("Kardiyolojiden", "Kardiyoloji"),
                           ("cildiye", "Dermatoloji"), ("KBB", "Kulak Burun Boğaz"),
                           ("gözden", "Göz Hastalıkları")]:
            with self.subTest(text=text):
                self.assertEqual(parse(text + " yarın 14:30 randevu almak istiyorum", NOW)['department'], name)

    def test_date_and_time_formats(self):
        for text in ["10.12.2026 14:00", "10/12/2026 14.00", "2026-12-10 saat 14", "10 Aralık 2026 14'te", "yarın öğleden sonra 2"]:
            with self.subTest(text=text):
                result = parse("Dahiliye randevu almak istiyorum " + text, NOW)
                self.assertEqual((result['date'], result['time'], result['errors']), ('2026-12-10', '14:00', []))

    def test_mixed_time_formats_do_not_silently_pick_a_slot(self):
        for text in ['yarın 14:00 veya saat 15', "yarın 14:00 veya 15'te", 'yarın 14:00 veya öğleden sonra 3']:
            with self.subTest(text=text):
                result = parse('Dahiliye randevu almak istiyorum ' + text, NOW)
                self.assertIn('ambiguous_time', result['errors'])

    def test_time_periods_are_attached_to_each_time(self):
        result = parse('Yarın sabah saat 2 veya öğleden sonra 2 için Dahiliye randevu almak istiyorum', NOW)
        self.assertIn('ambiguous_time', result['errors'])
        result = parse('Yarın öğleden sonra 2:30 için Dahiliye randevu almak istiyorum', NOW)
        self.assertEqual(result['time'], '14:30')

    def test_negation_does_not_write(self):
        for text in ["randevumu iptal etme", "randevu almak istemiyorum", "randevu alma"]:
            self.assertEqual(parse(text, NOW)['intent'], 'unknown')

    def test_ambiguities_and_invalid_values(self):
        for text, error in [("yarın Dahiliye ve Kardiyoloji 14:00", 'ambiguous_department'),
                            ("yarın 14:00 veya 15:00", 'ambiguous_time'),
                            ("yarın 11.12.2026 14:00", 'ambiguous_date'),
                            ("31.02.2027 14:00", 'invalid_date'), ("yarın 25:00", 'invalid_time'),
                            ("randevu almak ve iptal etmek istiyorum", 'ambiguous_intent'),
                            ("MHRS-AAAAAAAAAAAA ve MHRS-BBBBBBBBBBBB iptal et", 'ambiguous_appointment')]:
            with self.subTest(text=text):
                self.assertIn(error, parse(text, NOW)['errors'])


class ServiceTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.service = AppointmentService(Path(self.temp.name) / 'test.sqlite3')

    def send(self, message=BOOK, session='test-session-001'):
        return self.service.handle({'message': message, 'session_id': session}, NOW)

    def test_book_persist_cancel_and_repeat_cancel(self):
        booked = self.send()
        self.assertEqual(booked['code'], 'booked')
        self.assertEqual(AppointmentService(self.service.db_path).appointments('test-session-001')[0]['id'], booked['appointment']['id'])
        cmd = booked['appointment']['id'] + ' randevumu iptal et'
        self.assertEqual(self.send(cmd)['code'], 'cancelled')
        self.assertEqual(self.send(cmd)['code'], 'already_cancelled')
        self.assertEqual(self.send()['code'], 'booked')

    def test_cancel_by_department_and_datetime(self):
        self.send()
        self.assertEqual(self.send('Yarın 14:00 Dahiliye randevumu iptal et')['code'], 'cancelled')

    def test_cancellation_questions_and_negations_never_cancel(self):
        booked = self.send()
        key = booked['appointment']['id']
        for phrase in ['randevumu iptal ettim mi?', 'iptal edersem ne olur?',
                       'randevumu iptal etmedim', 'iptal hakkında bilgi verir misin?',
                       'iptal et demedim', 'iptal edilmesin', 'iptal etmeden önce bilgi istiyorum',
                       'iptal et desem ne olur?', 'iptal et dersem ne olur?', 'iptal et demiyorum']:
            with self.subTest(phrase=phrase):
                result = self.send(key + ' ' + phrase)
                self.assertNotEqual(result['code'], 'cancelled')
                self.assertEqual(self.service.appointments('test-session-001')[0]['status'], 'scheduled')

    def test_session_isolation_and_unknown_id(self):
        booked = self.send()
        self.assertEqual(self.send(booked['appointment']['id'] + ' iptal et', 'other-session-002')['code'], 'not_found')
        self.assertEqual(self.send('MHRS-000000000000 iptal et')['code'], 'not_found')
        self.assertEqual(self.send(session='other-session-002')['code'], 'slot_taken')

    def test_duplicate_and_conflicting_description(self):
        booked = self.send()
        self.assertEqual(self.send()['code'], 'already_exists')
        self.assertEqual(len(self.service.appointments('test-session-001')), 1)
        self.assertEqual(self.send(booked['appointment']['id'] + ' Kardiyoloji iptal et')['code'], 'conflicting_fields')

    def test_concurrent_bookings_have_one_winner(self):
        with ThreadPoolExecutor(max_workers=6) as pool:
            results = list(pool.map(lambda i: self.send(session=f'parallel-session-{i}'), range(6)))
        self.assertEqual(sum(x['code'] == 'booked' for x in results), 1)
        self.assertEqual(sum(x['code'] == 'slot_taken' for x in results), 5)

    def test_invalid_and_missing_requests_do_not_write(self):
        for text, code in [("Dahiliye randevu almak istiyorum", 'missing_fields'),
                           ("Dahiliye 08.12.2026 14:00 randevu almak istiyorum", 'past_datetime'),
                           ("Dahiliye yarın 18:00 randevu almak istiyorum", 'outside_hours'),
                           ("Dahiliye yarın 14:15 randevu almak istiyorum", 'outside_hours'),
                           ("evet", 'unsupported_intent'), ("hayır", 'unsupported_intent'),
                           ("yarın 25:00 Dahiliye randevu almak istiyorum", 'invalid_input')]:
            with self.subTest(text=text):
                self.assertEqual(self.send(text)['code'], code)
        self.assertEqual(self.service.appointments('test-session-001'), [])

    def test_payload_validation(self):
        for payload in [[], {}, {'message': 'x', 'session_id': ''}, {'message': ['x'], 'session_id': 'valid-session'},
                        {'message': 'x' * 2001, 'session_id': 'valid-session'}]:
            with self.assertRaises(ValueError):
                self.service.handle(payload, NOW)


if __name__ == '__main__':
    unittest.main()
