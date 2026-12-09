import tempfile
import unittest
from datetime import datetime
from pathlib import Path
from mhrs.parser import TZ
from mhrs.service import AppointmentService

NOW = datetime(2026, 12, 9, 15, 0, tzinfo=TZ)


class CrudTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.service = AppointmentService(Path(self.temp.name) / 'db.sqlite3')

    def command(self, action, session='crud-demo-owner', **fields):
        return self.service.command({'session_id': session, 'command': {'action': action, **fields}}, NOW)

    def create(self, time='14:00', **fields):
        return self.command('create', department='Dahiliye', date='2026-12-10', time=time, **fields)

    def test_real_create_list_update_cancel_delete(self):
        first = self.create()
        self.assertEqual(first['code'], 'booked')
        key = first['appointment']['id']
        self.assertEqual(self.command('list')['appointments'][0]['id'], key)
        changed = self.command('update', appointment_id=key, changes={'time': '15:00'})
        self.assertEqual(changed['code'], 'updated')
        self.assertEqual(changed['appointment']['starts_at'], '2026-12-10T15:00:00+03:00')
        self.assertEqual(self.command('cancel', appointment_id=key)['code'], 'cancelled')
        self.assertEqual(self.command('list')['appointments'], [])
        self.assertEqual(len(self.command('list', include_cancelled=True)['appointments']), 1)
        self.assertEqual(self.command('delete', appointment_id=key)['code'], 'deleted')
        self.assertEqual(self.command('list', include_cancelled=True)['appointments'], [])

    def test_filters_ambiguity_and_cross_owner_mutations(self):
        first = self.create()['appointment']
        self.create(time='15:00')
        self.assertEqual(self.command('cancel', department='Dahiliye')['code'], 'ambiguous_target')
        self.assertEqual(len(self.command('list')['appointments']), 2)
        for action in ['cancel', 'update', 'delete']:
            result = self.command(action, session='another-demo-owner', appointment_id=first['id'], changes={'time': '16:00'})
            self.assertEqual(result['code'], 'not_found')
        self.assertEqual(self.command('cancel', department='Dahiliye', date='2026-12-10', time='14:00')['code'], 'cancelled')

    def test_invalid_changes_and_conflicts_leave_original_unchanged(self):
        key = self.create()['appointment']['id']
        self.create(time='15:00')
        for changes, code in [({'time': '15:00'}, 'slot_taken'), ({'time': '25:00'}, 'invalid_input'),
                              ({'date': '2026-12-08'}, 'past_datetime'), ({'time': '18:00'}, 'outside_hours'),
                              ({'department': 'Bilinmeyen'}, 'invalid_input')]:
            with self.subTest(changes=changes):
                self.assertEqual(self.command('update', appointment_id=key, changes=changes)['code'], code)
                rows = self.command('list', appointment_id=key)['appointments']
                self.assertEqual(rows[0]['starts_at'], '2026-12-10T14:00:00+03:00')

    def test_invalid_schema_and_unscoped_mutation_are_rejected(self):
        self.assertEqual(self.command('delete')['code'], 'missing_target')
        for command in [{'action': 'sql', 'query': 'DELETE FROM appointments'},
                        {'action': 'list', 'session_id': 'another-demo-owner'},
                        {'action': 'list', 'include_cancelled': 'false'}]:
            with self.subTest(command=command), self.assertRaises(ValueError):
                self.service.command({'session_id': 'crud-demo-owner', 'command': command}, NOW)
