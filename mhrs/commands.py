"""AI aracının sınırlı CRUD sözleşmesi; SQL ve oturum sahibi modelden alınmaz."""
import re
import sqlite3
import uuid
from datetime import datetime
from .parser import DEPARTMENTS, TZ, normalize
from .reminders import pending_reminders, respond

FIELDS = {'action', 'appointment_id', 'department', 'date', 'time', 'changes', 'include_cancelled',
          'include_reminders', 'reminder_id', 'accepted'}


def canonical_department(value):
    if not isinstance(value, str):
        raise ValueError('Bölüm metin olmalı.')
    for name, aliases in DEPARTMENTS.items():
        if normalize(value) in [normalize(name), *aliases]:
            return name
    raise ValueError('Desteklenmeyen bölüm.')


def execute(service, payload, now=None):
    now = (now or datetime.now(TZ)).astimezone(TZ)
    if not isinstance(payload, dict):
        raise ValueError('JSON nesnesi bekleniyor.')
    session = payload.get('session_id')
    if not isinstance(session, str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}', session):
        raise ValueError('Geçerli demo oturum kimliği gerekli.')
    command = payload.get('command')
    if not isinstance(command, dict) or set(command) - FIELDS:
        raise ValueError('Geçersiz işlem alanları.')
    action = command.get('action')
    if action not in ('create', 'list', 'update', 'cancel', 'delete', 'respond_reminder'):
        raise ValueError('Desteklenmeyen işlem.')
    if 'include_cancelled' in command and not isinstance(command['include_cancelled'], bool):
        raise ValueError('include_cancelled doğru/yanlış olmalı.')
    if 'include_reminders' in command and not isinstance(command['include_reminders'], bool):
        raise ValueError('include_reminders doğru/yanlış olmalı.')
    changes = command.get('changes') or {}
    if not isinstance(changes, dict) or set(changes) - {'department', 'date', 'time'}:
        raise ValueError('Yalnızca bölüm, tarih ve saat değiştirilebilir.')

    with service.connect() as db:
        db.execute('BEGIN IMMEDIATE')

        def reply(code, output, row=None, rows=None):
            return {'code': code, 'output': output, 'demo': True,
                    'appointment': service.public(row) if row is not None else None,
                    'appointments': [service.public(r) for r in rows] if rows is not None else None}

        if action == 'respond_reminder':
            return respond(db, session, command, now, reply)

        def valid_values(values):
            department = canonical_department(values.get('department'))
            date, time = values.get('date'), values.get('time')
            if not isinstance(date, str) or not re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
                raise ValueError('Tarih YYYY-AA-GG biçiminde olmalı.')
            if not isinstance(time, str) or not re.fullmatch(r'\d{2}:\d{2}', time):
                raise ValueError('Saat SS:DD biçiminde olmalı.')
            start = datetime.fromisoformat(date + 'T' + time).replace(tzinfo=TZ)
            if start <= now:
                return None, reply('past_datetime', 'Geçmiş tarih/saat kullanılamaz; kayıt değiştirilmedi.')
            if not (9 <= start.hour < 17 and start.minute in (0, 30)):
                return None, reply('outside_hours', 'Demo saatleri 09:00–16:30 arasında ve yarım saat aralıklıdır.')
            return (department, start.isoformat()), None

        if action == 'create':
            if any(not command.get(k) for k in ('department', 'date', 'time')):
                return reply('missing_fields', 'Randevu oluşturmak için bölüm, tarih ve saat gerekli.')
            try:
                values, error = valid_values(command)
            except ValueError as exc:
                return reply('invalid_input', str(exc))
            if error:
                return error
            department, start = values
            existing = db.execute("SELECT * FROM appointments WHERE department=? AND starts_at=? AND status!='cancelled'", values).fetchone()
            if existing:
                if existing['session_id'] == session:
                    return reply('already_exists', 'Bu demo randevunuz zaten kayıtlı.', existing)
                return reply('slot_taken', 'Bu bölüm/saat dolu. Başka saat seçin.')
            key, stamp = 'MHRS-' + uuid.uuid4().hex[:12].upper(), now.isoformat()
            db.execute('INSERT INTO appointments VALUES (?,?,?,?,?,?,?)', (key, session, department, start, 'scheduled', stamp, stamp))
            row = db.execute('SELECT * FROM appointments WHERE id=?', (key,)).fetchone()
            return reply('booked', 'Demo randevunuz oluşturuldu. Gerçek MHRS randevusu değildir.', row)

        conditions, params = ['session_id=?'], [session]
        for field in ('appointment_id', 'department', 'date', 'time'):
            value = command.get(field)
            if value is None or value == '':
                continue
            if not isinstance(value, str):
                raise ValueError('Seçim alanları metin olmalı.')
            if field == 'appointment_id':
                if not re.fullmatch(r'MHRS-[A-Fa-f0-9]{12}', value):
                    raise ValueError('Geçersiz kayıt numarası.')
                conditions.append('id=?')
                params.append(value.upper())
            elif field == 'department':
                conditions.append('department=?')
                params.append(canonical_department(value))
            else:
                pattern = r'\d{4}-\d{2}-\d{2}' if field == 'date' else r'\d{2}:\d{2}'
                if not re.fullmatch(pattern, value):
                    raise ValueError('Tarih/saat seçim biçimi geçersiz.')
                conditions.append('substr(starts_at,1,10)=?' if field == 'date' else 'substr(starts_at,12,5)=?')
                params.append(value)
        if action != 'list' and len(conditions) == 1:
            return reply('missing_target', 'İşlem yapılacak randevuyu numara veya bölüm/tarih/saat ile seçin.')
        if action in ('list', 'update') and not command.get('include_cancelled', False):
            conditions.append("status!='cancelled'")
        rows = db.execute('SELECT * FROM appointments WHERE ' + ' AND '.join(conditions) + ' ORDER BY starts_at,id', params).fetchall()
        if action == 'list':
            result = reply('listed', f'{len(rows)} demo randevu bulundu.', rows=rows)
            if command.get('include_reminders'):
                result['reminders'] = pending_reminders(db, service, session, now)
            return result
        if not rows:
            return reply('not_found', 'Bu demo oturumuna ait eşleşen randevu bulunamadı.')
        if len(rows) > 1:
            return reply('ambiguous_target', 'Birden fazla randevu eşleşiyor. Bir kayıt numarası seçin; işlem yapılmadı.', rows=rows)
        row = rows[0]
        key = row['id']
        if action == 'delete':
            db.execute('DELETE FROM appointments WHERE id=? AND session_id=?', (key, session))
            return reply('deleted', 'Demo kayıt tablodan tamamen silindi.', row)
        if row['status'] == 'cancelled':
            return reply('already_cancelled', 'Bu demo randevu zaten iptal edilmiş.', row)
        if datetime.fromisoformat(row['starts_at']) <= now:
            return reply('past_datetime', 'Geçmiş randevu değiştirilemez.')
        if action == 'cancel':
            db.execute("UPDATE appointments SET status='cancelled',updated_at=? WHERE id=?", (now.isoformat(), key))
            updated = db.execute('SELECT * FROM appointments WHERE id=?', (key,)).fetchone()
            return reply('cancelled', 'Demo randevunuz iptal edildi.', updated)
        if not changes or all(v is None or v == '' for v in changes.values()):
            return reply('missing_fields', 'Yeni bölüm, tarih veya saat belirtin; işlem yapılmadı.')
        values = {'department': row['department'], 'date': row['starts_at'][:10], 'time': row['starts_at'][11:16]}
        values.update({k: v for k, v in changes.items() if v is not None and v != ''})
        try:
            validated, error = valid_values(values)
        except ValueError as exc:
            return reply('invalid_input', str(exc))
        if error:
            return error
        try:
            changed = validated != (row['department'], row['starts_at'])
            status = 'scheduled' if changed else row['status']
            db.execute('UPDATE appointments SET department=?,starts_at=?,status=?,updated_at=? WHERE id=? AND session_id=?',
                       (*validated, status, now.isoformat(), key, session))
            if changed:
                db.execute('DELETE FROM reminders WHERE appointment_id=?', (key,))
        except sqlite3.IntegrityError:
            return reply('slot_taken', 'Yeni bölüm/saat dolu; önceki randevunuz korundu.')
        updated = db.execute('SELECT * FROM appointments WHERE id=?', (key,)).fetchone()
        return reply('updated', 'Demo randevunuz güncellendi.', updated)
