"""24 saatlik ekran içi bildirim ve randevu teyidi simülasyonu."""
import uuid
from datetime import datetime, timedelta


def is_due(row, now):
    return timedelta(0) < datetime.fromisoformat(row['starts_at']) - now <= timedelta(hours=24)


def pending_reminders(db, service, session, now):
    rows = db.execute("SELECT * FROM appointments WHERE session_id=? AND status='scheduled' ORDER BY starts_at", (session,)).fetchall()
    reminders = []
    for row in rows:
        if not is_due(row, now):
            continue
        db.execute('INSERT INTO reminders VALUES (?,?,?) ON CONFLICT(appointment_id) DO NOTHING',
                   (uuid.uuid4().hex, row['id'], now.isoformat()))
        reminder = db.execute('SELECT id,sent_at FROM reminders WHERE appointment_id=?', (row['id'],)).fetchone()
        reminders.append({**service.public(row), 'reminder_id': reminder['id'], 'sent_at': reminder['sent_at']})
    return reminders


def respond(db, session, command, now, reply):
    reminder_id = command.get('reminder_id')
    accepted = command.get('accepted')
    if not isinstance(reminder_id, str) or not isinstance(accepted, bool):
        raise ValueError('Hatırlatma kimliği ve Evet/Hayır yanıtı gerekli.')
    row = db.execute('''SELECT a.* FROM appointments a JOIN reminders r ON r.appointment_id=a.id
                        WHERE r.id=? AND a.session_id=?''', (reminder_id, session)).fetchone()
    if row is None or not is_due(row, now):
        return reply('reminder_unavailable', 'Bu teyit mesajı artık geçerli değil.')
    status = 'confirmed' if accepted else 'cancelled'
    output = 'Randevunuz teyit edildi.' if accepted else 'Randevunuz iptal edildi.'
    if row['status'] == status:
        return reply(status, output, row)
    if row['status'] != 'scheduled':
        return reply('reminder_unavailable', 'Bu teyit mesajı daha önce yanıtlandı.')
    db.execute('UPDATE appointments SET status=?,updated_at=? WHERE id=?', (status, now.isoformat(), row['id']))
    updated = db.execute('SELECT * FROM appointments WHERE id=?', (row['id'],)).fetchone()
    return reply(status, output, updated)
