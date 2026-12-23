"""Kalıcı demo kayıtları ve oturuma bağlı oluşturma/iptal işlemleri."""
import os
import re
import sqlite3
import uuid
from contextlib import contextmanager
from datetime import datetime
from pathlib import Path
from .parser import DEPARTMENTS, TZ, parse

HELP = ("Örnek: ‘Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.’ "
        "İptal için: ‘MHRS-… numaralı randevumu iptal et.’")


class AppointmentService:
    def __init__(self, db_path=None):
        self.db_path = str(db_path or os.getenv("MHRS_DB_PATH", "data/appointments.sqlite3"))
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript("""
                CREATE TABLE IF NOT EXISTS appointments (
                    id TEXT PRIMARY KEY, session_id TEXT NOT NULL,
                    department TEXT NOT NULL, starts_at TEXT NOT NULL,
                    status TEXT NOT NULL CHECK(status IN ('scheduled','cancelled','confirmed')),
                    created_at TEXT NOT NULL, updated_at TEXT NOT NULL
                );
                CREATE UNIQUE INDEX IF NOT EXISTS one_active_slot
                ON appointments(department, starts_at) WHERE status != 'cancelled';
                CREATE INDEX IF NOT EXISTS session_lookup ON appointments(session_id);
                CREATE TABLE IF NOT EXISTS reminders (
                    id TEXT PRIMARY KEY,
                    appointment_id TEXT NOT NULL UNIQUE REFERENCES appointments(id) ON DELETE CASCADE,
                    sent_at TEXT NOT NULL
                );
            """)

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.db_path, timeout=10)
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys=ON")
        try:
            with db:
                yield db
        finally:
            db.close()

    def handle(self, payload, now=None):
        now = (now or datetime.now(TZ)).astimezone(TZ)
        if not isinstance(payload, dict):
            raise ValueError("JSON nesnesi bekleniyor.")
        message, session = payload.get("message"), payload.get("session_id")
        if not isinstance(message, str) or not 1 <= len(message.strip()) <= 2000:
            raise ValueError("Mesaj 1–2000 karakter olmalı.")
        if not isinstance(session, str) or not re.fullmatch(r"[A-Za-z0-9_-]{8,128}", session):
            raise ValueError("Geçerli bir demo oturum kimliği gerekli.")
        slots = parse(message, now)

        def reply(code, text, appointment=None):
            return {"code": code, "output": text, "demo": True,
                    "slots": slots, "appointment": appointment}

        if slots["errors"]:
            return reply("invalid_input", "Belirsiz veya geçersiz istek; kayıt değiştirilmedi. " + HELP)
        if slots["intent"] == "unknown":
            return reply("unsupported_intent", "Randevu alma ve iptal işlemlerine yardımcı olabilirim. " + HELP)
        cancel_by_id = slots["intent"] == "cancel" and slots["appointment_id"]
        if not cancel_by_id and any(not slots[key] for key in ("department", "date", "time")):
            return reply("missing_fields", "İşlem için bölüm, tarih ve saat aynı mesajda bulunmalı. " + HELP)
        if not cancel_by_id:
            starts_at = datetime.fromisoformat(slots["date"] + "T" + slots["time"]).replace(tzinfo=TZ)
            if starts_at <= now:
                return reply("past_datetime", "Geçmiş tarih veya saatte işlem yapılamaz; kayıt değiştirilmedi.")
            if slots["intent"] == "book" and not (9 <= starts_at.hour < 17 and starts_at.minute in (0, 30)):
                return reply("outside_hours", "Demo randevuları 09:00–16:30 arasında, 30 dakikalık aralıklarla alınabilir.")
        with self.connect() as db:
            db.execute("BEGIN IMMEDIATE")
            if slots["intent"] == "book":
                existing = db.execute("SELECT * FROM appointments WHERE department=? AND starts_at=? AND status!='cancelled'",
                                      (slots["department"], starts_at.isoformat())).fetchone()
                if existing:
                    if existing["session_id"] == session:
                        return reply("already_exists", "Bu demo randevunuz zaten kayıtlı: " + existing["id"], self.public(existing))
                    return reply("slot_taken", "Bu demo saat dolu. Başka bir saat seçebilirsiniz.")
                key = "MHRS-" + uuid.uuid4().hex[:12].upper()
                stamp = now.isoformat()
                db.execute("INSERT INTO appointments VALUES (?,?,?,?,?,?,?)",
                           (key, session, slots["department"], starts_at.isoformat(), "scheduled", stamp, stamp))
                row = db.execute("SELECT * FROM appointments WHERE id=?", (key,)).fetchone()
                return reply("booked", f"Demo randevunuz oluşturuldu: {row['department']}, {starts_at:%d.%m.%Y %H:%M}. Kayıt no: {key}. Bu kayıt gerçek MHRS randevusu değildir.", self.public(row))
            if cancel_by_id:
                row = db.execute("SELECT * FROM appointments WHERE id=? AND session_id=?",
                                 (slots["appointment_id"], session)).fetchone()
            else:
                row = db.execute("SELECT * FROM appointments WHERE department=? AND starts_at=? AND session_id=? AND status!='cancelled'",
                                 (slots["department"], starts_at.isoformat(), session)).fetchone()
            if not row:
                return reply("not_found", "Bu oturuma ait eşleşen demo randevu bulunamadı; kayıt değiştirilmedi.")
            if row["status"] == "cancelled":
                return reply("already_cancelled", "Bu demo randevu zaten iptal edilmiş.", self.public(row))
            if datetime.fromisoformat(row["starts_at"]) <= now:
                return reply("past_datetime", "Geçmiş demo randevu iptal edilemez; kayıt değiştirilmedi.")
            # If both ID and descriptive fields were supplied, require them to agree.
            for field, value in [("department", row["department"]), ("date", row["starts_at"][:10]), ("time", row["starts_at"][11:16])]:
                if slots[field] and slots[field] != value:
                    return reply("conflicting_fields", "Kayıt numarası ile bölüm/tarih/saat uyuşmuyor; kayıt değiştirilmedi.")
            db.execute("UPDATE appointments SET status='cancelled', updated_at=? WHERE id=?", (now.isoformat(), row["id"]))
            updated = db.execute("SELECT * FROM appointments WHERE id=?", (row["id"],)).fetchone()
            return reply("cancelled", "Demo randevunuz iptal edildi: " + row["id"], self.public(updated))

    @staticmethod
    def public(row):
        return {key: row[key] for key in ("id", "department", "starts_at", "status")}

    def appointments(self, session):
        with self.connect() as db:
            return [self.public(row) for row in db.execute("SELECT * FROM appointments WHERE session_id=? ORDER BY starts_at", (session,))]

    def command(self, payload, now=None):
        from .commands import execute
        return execute(self, payload, now)
