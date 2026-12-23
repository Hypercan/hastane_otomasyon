"""Gemini sohbeti ve gerçek SQLite kayıtlarını gösteren demo ekranı."""
import json
import hashlib
import hmac
import os
import re
import uuid
from datetime import datetime, timedelta
from urllib.error import URLError
from urllib.request import Request, urlopen
import streamlit as st
from mhrs.parser import DEPARTMENTS, TZ


def post_json(endpoint, payload, timeout=90, token=''):
    headers = {'Content-Type': 'application/json'}
    if token:
        headers['X-MHRS-Token'] = token
    request = Request(endpoint, data=json.dumps(payload).encode(), headers=headers, method='POST')
    with urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    if isinstance(data, list):
        data = data[0]
    if not isinstance(data, dict):
        raise ValueError('Geçersiz yanıt')
    return data


st.set_page_config(page_title='MHRS | Randevu Asistanı', page_icon='🏥', layout='centered')
shared_workspace = os.getenv('MHRS_SHARED_WORKSPACE', '')
demo_password = os.getenv('MHRS_DEMO_PASSWORD', '')
if shared_workspace and not demo_password:
    st.error('Ortak demo parolası sunucuda ayarlanmamış. Yöneticinin MHRS_DEMO_PASSWORD tanımlaması gerekiyor.')
    st.stop()
password_fingerprint = hashlib.sha256(demo_password.encode()).hexdigest()
if demo_password and st.session_state.get('demo_access') != password_fingerprint:
    st.title('Ekip demosuna giriş')
    with st.form('demo_login', clear_on_submit=True):
        entered_password = st.text_input('Ekip parolası', type='password')
        submitted = st.form_submit_button('Giriş yap')
    if submitted:
        if hmac.compare_digest(entered_password.encode(), demo_password.encode()):
            st.session_state['demo_access'] = password_fingerprint
            st.rerun()
        st.error('Parola yanlış. Tekrar deneyin.')
    st.stop()
saved = st.query_params.get('demo', '')
if not isinstance(saved, str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}', saved):
    saved = uuid.uuid4().hex
    st.query_params['demo'] = saved
st.session_state.setdefault('session_id', saved)
st.session_state.setdefault('conversation_id', uuid.uuid4().hex)
st.session_state.setdefault('messages', [])
st.session_state.setdefault('appointments', {})
record_owner = shared_workspace or st.session_state.session_id
st.title('Randevu asistanı')
st.caption('Modül 4 · Sentetik demo kayıtları')
st.info('Randevu oluşturabilir, listeleyebilir, güncelleyebilir, iptal edebilir veya tamamen silebilirsiniz.')
with st.sidebar:
    mode = st.selectbox('Sohbet modu', ['Gemini AI', 'Temel demo (anahtarsız)'])
    if shared_workspace:
        st.caption('Ortak ekip tablosu: herkes aynı randevuları görür ve değiştirebilir. Sohbet geçmişiniz size özeldir.')
    else:
        st.caption('Bu sayfanın adresini yer işareti olarak kaydederseniz aynı demo kayıtlarına dönebilirsiniz. Adresinizi paylaşmayın.')
    if st.button('Yeni sohbet başlat'):
        st.session_state.messages = []
        st.session_state.conversation_id = uuid.uuid4().hex
        st.rerun()
    st.caption('Yeni sohbet, randevuları silmez. Silmek için asistanla konuşun.')
    if demo_password and st.button('Çıkış yap'):
        st.session_state.clear()
        st.rerun()
    st.subheader('Desteklenen bölümler')
    st.write(', '.join(DEPARTMENTS))
    st.caption('Demo saatleri: 09:00–16:30, yarım saatlik aralıklar.')
    if mode != 'Gemini AI':
        st.warning('Anahtarsız mod önceki tek mesajlı alma/iptal kurallarını kullanır. AI CRUD için Gemini AI seçin.')
for item in st.session_state.messages:
    with st.chat_message(item['role']):
        st.markdown(item['content'])
message = st.chat_input('Örneğin: Yarın Dahiliye için saat 14:00 randevu oluştur', max_chars=2000)
if message:
    st.session_state.messages.append({'role': 'user', 'content': message})
    with st.chat_message('user'):
        st.markdown(message)
    endpoint = os.getenv('MHRS_AI_CHAT_URL', 'http://localhost:5678/webhook/mhrs-modul4-gemini') if mode == 'Gemini AI' else os.getenv('MHRS_CHAT_URL', 'http://localhost:5678/webhook/mhrs-modul4-chat')
    try:
        with st.spinner('Asistan işleminizi kontrol ediyor…'):
            token = os.getenv('MHRS_N8N_WEBHOOK_TOKEN', '') if mode == 'Gemini AI' else ''
            data = post_json(endpoint, {'message': message, 'session_id': record_owner, 'conversation_id': st.session_state.conversation_id}, token=token)
            answer = data['output']
    except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError, OSError):
        answer = 'Sohbet bağlantısı kurulamadı. Gemini seçiliyse n8n Gemini credential ve akışın yayımlanma durumunu kontrol edin. Tablodaki kayıtlar korunur.'
    st.session_state.messages.append({'role': 'assistant', 'content': answer})
    with st.chat_message('assistant'):
        st.markdown(answer)

@st.fragment(run_every='30s')
def appointment_panel():
    endpoint = os.getenv('MHRS_COMMAND_URL', 'http://localhost:8000/v1/commands')
    st.subheader('🔔 Randevu teyit mesajları')
    st.caption('24 saat kala ekran içi bildirim simülasyonu · Türkiye saati · 30 saniyede bir kontrol')
    feedback = st.session_state.pop('reminder_feedback', None)
    if feedback:
        show_feedback = st.success if feedback['code'] in ('confirmed', 'cancelled') else st.warning
        show_feedback(feedback['output'])
    try:
        query = post_json(endpoint, {'session_id': record_owner, 'command': {
            'action': 'list', 'include_cancelled': True, 'include_reminders': True}}, timeout=5)
        rows = query['appointments']
        if not isinstance(rows, list):
            raise ValueError('Tablo yanıtı geçersiz')
        st.session_state.appointments = {r['id']: r for r in rows}
        reminders = query.get('reminders', [])
        if not reminders:
            st.info('Önümüzdeki 24 saat için bekleyen teyit mesajınız yok.')
        seen = st.session_state.setdefault('seen_reminders', set())
        today = datetime.now(TZ).date()
        for reminder in reminders:
            start = datetime.fromisoformat(reminder['starts_at']).astimezone(TZ)
            day = 'Yarın' if start.date() == today + timedelta(days=1) else 'Bugün' if start.date() == today else start.strftime('%d.%m.%Y')
            notice = f"{day} saat {start:%H:%M} için {reminder['department']} randevunuz var. Randevunuza gelecek misiniz?"
            key = reminder['reminder_id']
            if key not in seen:
                st.toast(notice, icon='🔔')
                seen.add(key)
            with st.container(border=True):
                st.warning(notice)
                sent = datetime.fromisoformat(reminder['sent_at']).astimezone(TZ)
                st.caption(f"{start:%d.%m.%Y %H:%M} · {reminder['id']} · Bildirim: {sent:%d.%m.%Y %H:%M}")
                yes, no = st.columns(2)
                accepted = yes.button('Evet, geleceğim', key=f'yes_{key}', type='primary', width='stretch')
                declined = no.button('Hayır, iptal et', key=f'no_{key}', width='stretch')
                if accepted or declined:
                    result = post_json(endpoint, {'session_id': record_owner, 'command': {
                        'action': 'respond_reminder', 'reminder_id': key, 'accepted': accepted}}, timeout=5)
                    st.session_state['reminder_feedback'] = result
                    st.rerun()

        st.subheader('Randevu tablosu')
        include_cancelled = st.checkbox('İptal edilen kayıtları da göster')
        st.button('Tabloyu yenile')
        visible = [r for r in rows if include_cancelled or r['status'] != 'cancelled']
        if visible:
            labels = {'scheduled': 'Aktif', 'cancelled': 'İptal', 'confirmed': 'Teyitli'}
            table = [{'Kayıt No': r['id'], 'Bölüm': r['department'], 'Tarih / Saat': datetime.fromisoformat(r['starts_at']).astimezone(TZ).strftime('%d.%m.%Y %H:%M'), 'Durum': labels.get(r['status'], r['status'])} for r in visible]
            st.dataframe(table, hide_index=True, width='stretch')
        else:
            st.info('Gösterilecek demo randevu yok.')
    except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError, OSError):
        st.warning('Randevu servisine ulaşılamadı. Bir sonraki kontrolde tekrar denenecek.')
    st.caption('Tablo doğrudan veritabanından okunur. İptal aktif listeden kaldırır; tamamen silme kaydı veritabanından siler.')


appointment_panel()
