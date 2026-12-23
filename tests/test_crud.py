import tempfile
import unittest
from datetime import datetime, timedelta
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

    def test_reminder_window_is_inclusive_and_persists_without_duplicates(self):
        earlier = self.create('14:00')['appointment']
        exact = self.create('15:00')['appointment']
        later = self.create('15:30')['appointment']
        cancelled = self.create('13:30')['appointment']
        self.command('cancel', appointment_id=cancelled['id'])
        first = self.command('list', include_reminders=True)['reminders']
        self.assertEqual([r['id'] for r in first], [earlier['id'], exact['id']])
        self.service = AppointmentService(self.service.db_path)
        self.assertEqual(self.command('list', include_reminders=True)['reminders'], first)
        self.assertEqual(self.command('list', session='different-owner', include_reminders=True)['reminders'], [])
        payload = {'session_id': 'crud-demo-owner', 'command': {'action': 'list', 'include_reminders': True}}
        at_half_hour = self.service.command(payload, NOW + timedelta(minutes=30))['reminders']
        self.assertEqual(at_half_hour[:2], first)
        self.assertEqual(at_half_hour[2]['id'], later['id'])
        expired = self.service.command(payload, NOW + timedelta(hours=24))['reminders']
        self.assertEqual([r['id'] for r in expired], [later['id']])

    def test_reminder_confirmation_is_scoped_and_repeated_response_is_safe(self):
        appointment = self.create()['appointment']
        key = self.command('list', include_reminders=True)['reminders'][0]['reminder_id']
        self.assertEqual(self.command('respond_reminder', session='different-owner', reminder_id=key, accepted=True)['code'], 'reminder_unavailable')
        for _ in range(2):
            self.assertEqual(self.command('respond_reminder', reminder_id=key, accepted=True)['code'], 'confirmed')
        self.assertEqual(self.command('respond_reminder', reminder_id=key, accepted=False)['code'], 'reminder_unavailable')
        self.assertEqual(self.command('list', include_reminders=True)['reminders'], [])
        self.assertEqual(self.command('list')['appointments'][0]['status'], 'confirmed')
        self.command('update', appointment_id=appointment['id'], changes={'time': '13:00'})
        new = self.command('list', include_reminders=True)['reminders'][0]
        self.assertNotEqual(new['reminder_id'], key)
        self.assertEqual(self.command('respond_reminder', reminder_id=key, accepted=False)['code'], 'reminder_unavailable')
        self.assertEqual(self.command('respond_reminder', reminder_id=new['reminder_id'], accepted=False)['code'], 'cancelled')
        self.assertEqual(self.command('list', include_reminders=True)['reminders'], [])
        self.command('delete', appointment_id=appointment['id'])
        with self.service.connect() as db:
            self.assertEqual(db.execute('SELECT count(*) FROM reminders').fetchone()[0], 0)
