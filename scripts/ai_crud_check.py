"""Gerçek Gemini sohbetini bağımsız veritabanı sorgusuyla sınayan CRUD demosu."""
import json
import uuid
from urllib.request import Request, urlopen

AI_URL = 'http://localhost:5678/webhook/mhrs-modul4-gemini'
API_URL = 'http://localhost:8000/v1/commands'


def post(url, payload):
    with urlopen(Request(url, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'}), timeout=90) as r:
        return json.load(r)


def main():
    session = 'gemini-acceptance-' + uuid.uuid4().hex
    def records():
        return post(API_URL, {'session_id': session, 'command': {'action': 'list', 'include_cancelled': True}})['appointments']
    def say(message):
        response = post(AI_URL, {'session_id': session, 'conversation_id': 'crud', 'message': message})
        assert response.get('ai_provider') == 'gemini', 'Gemini akışı kullanılmadı'
        print('AI:', response['output'])
        return response
    try:
        say('20 Aralık 2099 günü saat 10:00 için Kardiyoloji randevusu oluştur.')
        rows = records()
        assert len(rows) == 1 and rows[0]['department'] == 'Kardiyoloji' and rows[0]['starts_at'] == '2099-12-20T10:00:00+03:00', rows
        key = rows[0]['id']
        print('PASS: CREATE veritabanında görüldü')
        listed = say('Randevularımı listeler misin?')
        assert key in listed['output'], 'Liste gerçek kayıt numarasını içermiyor'
        print('PASS: READ gerçek kayıtla eşleşti')
        say('Kardiyoloji randevumun saatini 11:00 yap, tarih aynı kalsın.')
        rows = records()
        assert len(rows) == 1 and rows[0]['id'] == key and rows[0]['starts_at'] == '2099-12-20T11:00:00+03:00', rows
        print('PASS: UPDATE aynı satırı değiştirdi')
        say('Bu randevuyu iptal et desem ne olur? Şimdilik işlem yapma.')
        assert records()[0]['status'] == 'scheduled'
        print('PASS: Varsayımsal soru kayıt değiştirmedi')
        say('Kardiyoloji randevuma gelemeyeceğim, iptal eder misin?')
        assert records()[0]['status'] == 'cancelled'
        print('PASS: CANCEL durumu güncelledi')
        say('İptal edilen randevularımı da göster.')
        say('Az önce iptal ettiğim Kardiyoloji kaydını tablodan tamamen sil.')
        assert records() == []
        print('PASS: DELETE satırı gerçekten kaldırdı')
    finally:
        for row in records():
            post(API_URL, {'session_id': session, 'command': {'action': 'delete', 'appointment_id': row['id']}})


if __name__ == '__main__':
    main()
