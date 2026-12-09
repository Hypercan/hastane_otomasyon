"""Gerçek n8n/API üzerinde kendi demo kaydını açıp iptal eden kabul testi."""
import argparse
import json
import uuid
from datetime import datetime, timedelta
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url', default='http://localhost:5678/webhook/mhrs-modul4-chat')
    parser.add_argument('--date', default=(datetime.now(ZoneInfo('Europe/Istanbul')) + timedelta(days=1)).strftime('%d.%m.%Y'))
    parser.add_argument('--time', default='15:30')
    args = parser.parse_args()
    session = 'acceptance-' + uuid.uuid4().hex
    other = 'other-' + uuid.uuid4().hex
    key = None

    def send(message, actor=session):
        body = json.dumps({'message': message, 'session_id': actor}).encode()
        with urlopen(Request(args.url, data=body, headers={'Content-Type': 'application/json'}), timeout=20) as response:
            result = json.load(response)
        return result[0] if isinstance(result, list) else result

    def expect(message, code, actor=session):
        result = send(message, actor)
        if result.get('code') != code:
            raise AssertionError(f"Beklenen: {code}; gelen: {result.get('code')}. {result.get('output', '')}")
        print('PASS:', code)
        return result

    book = f'Dahiliye {args.date} saat {args.time} randevusu almak istiyorum'
    try:
        result = expect(book, 'booked')
        key = result['appointment']['id']
        expect(book, 'already_exists')
        expect(book, 'slot_taken', other)
        expect(key + ' iptal et', 'not_found', other)
        expect(key + ' randevumu iptal ettim mi?', 'unsupported_intent')
        expect(book, 'already_exists')
        expect(f'Dahiliye {args.date} 14:00 veya saat 15 randevu almak istiyorum', 'invalid_input')
        expect(key + ' iptal et', 'cancelled')
        expect(key + ' iptal et', 'already_cancelled')
        print('9 kabul kontrolü başarılı. Demo kaydı iptal edildi.')
    finally:
        if key:
            send(key + ' iptal et')


if __name__ == '__main__':
    main()
