"""Gemini sohbeti ve gerçek SQLite kayıtlarını gösteren demo ekranı."""
import json
import hashlib
import hmac
import os
import re
import uuid
from datetime import datetime, timedelta
from pathlib import Path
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


st.set_page_config(page_title='MHRS | Randevu Asistanı', page_icon='🏥', layout='wide', initial_sidebar_state='expanded')
st.html(Path(__file__).parent / '.streamlit' / 'ui.css')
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
with st.sidebar:
    st.header('Hastane otomasyonu', anchor=False)
    st.caption('Modül 4 · Randevu yönetimi')
    st.divider()
    mode = st.selectbox('Sohbet modu', ['Gemini AI', 'Temel demo (anahtarsız)'])
    if st.button('Yeni sohbet başlat', icon=':material/add_comment:', width='stretch'):
        st.session_state.messages = []
        st.session_state.conversation_id = uuid.uuid4().hex
        st.rerun()
    st.caption('Yeni sohbet ile kayıtlarınız korunur.')
    if demo_password and st.button('Çıkış yap', width='stretch'):
        st.session_state.clear()
        st.rerun()
    st.divider()
    with st.expander('Desteklenen bölümler', icon=':material/medical_services:'):
        st.markdown('\n'.join(f'- {department}' for department in DEPARTMENTS))
    with st.expander('Randevu saatleri', icon=':material/schedule:'):
        st.write('09:00–16:30 · 30 dakikalık aralıklarla')
    with st.expander('Demo oturumu', icon=':material/info:'):
        if shared_workspace:
            st.caption('Ortak ekip tablosu. Sohbet geçmişiniz size özeldir.')
        else:
            st.caption('Aynı kayıtları görmek için sayfa adresinizi yer işareti olarak kaydedin. Adresinizi paylaşmayın.')
    if mode != 'Gemini AI':
        st.warning('Anahtarsız mod yalnızca tek mesajla randevu alma ve iptali destekler.')

with st.container(key='page_header'):
    title, context = st.columns([3, 1], vertical_alignment='center')
    with title:
        st.title('Randevu asistanı', anchor=False)
        st.caption('Randevularınızı sohbet üzerinden yönetin ve yaklaşan randevuları teyit edin.')
    with context:
        with st.container(horizontal=True, horizontal_alignment='right'):
            st.badge('Gemini AI' if mode == 'Gemini AI' else 'Temel demo', icon=':material/smart_toy:', color='green')
            st.badge('Sentetik veriler', color='gray')


def fill_chat_input(prompt):
    st.session_state['chat_prompt'] = prompt


def conversation_panel():
    with st.container(border=True, key='conversation_card'):
        st.subheader('Sohbet', anchor=False)
        st.caption('Doğal dilde randevu oluşturun, güncelleyin veya iptal edin.')
        history = st.container(height=410, border=False, key='chat_history', autoscroll=True)
        message = st.chat_input('Randevu isteğinizi yazın…', key='chat_prompt', max_chars=2000)
        with history:
            if not st.session_state.messages and not message:
                with st.container(key='welcome'):
                    st.markdown('### Merhaba! Size nasıl yardımcı olabilirim?')
                    st.caption('Bir örneği seçin, gerekirse düzenleyin ve gönderin.')
                    prompt = 'Yarın Dahiliye için saat 14:00 randevu oluştur.'
                    st.button(prompt, icon=':material/calendar_add_on:', on_click=fill_chat_input, args=(prompt,), width='stretch')
                    if mode == 'Gemini AI':
                        prompt = 'Randevularımı listele.'
                        st.button(prompt, icon=':material/list_alt:', on_click=fill_chat_input, args=(prompt,), width='stretch')
                        prompt = 'Dahiliye randevumun saatini 15:00 yap.'
                        st.button(prompt, icon=':material/edit_calendar:', on_click=fill_chat_input, args=(prompt,), width='stretch')
            for item in st.session_state.messages:
                avatar = ':material/smart_toy:' if item['role'] == 'assistant' else ':material/person:'
                with st.chat_message(item['role'], avatar=avatar):
                    st.markdown(item['content'])
            if message:
                st.session_state.messages.append({'role': 'user', 'content': message})
                with st.chat_message('user', avatar=':material/person:'):
                    st.markdown(message)
                endpoint = os.getenv('MHRS_AI_CHAT_URL', 'http://localhost:5678/webhook/mhrs-modul4-gemini') if mode == 'Gemini AI' else os.getenv('MHRS_CHAT_URL', 'http://localhost:5678/webhook/mhrs-modul4-chat')
                try:
                    with st.spinner('Asistan işleminizi kontrol ediyor…'):
                        token = os.getenv('MHRS_N8N_WEBHOOK_TOKEN', '') if mode == 'Gemini AI' else ''
                        data = post_json(endpoint, {'message': message, 'session_id': record_owner, 'conversation_id': st.session_state.conversation_id}, token=token)
                        answer = data['output']
                except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError, OSError):
                    answer = 'Sohbet bağlantısı kurulamadı. Biraz sonra tekrar deneyin veya n8n bağlantısını kontrol edin.'
                st.session_state.messages.append({'role': 'assistant', 'content': answer})
                with st.chat_message('assistant', avatar=':material/smart_toy:'):
                    st.markdown(answer)


@st.fragment(run_every='30s')
def appointment_panel():
    endpoint = os.getenv('MHRS_COMMAND_URL', 'http://localhost:8000/v1/commands')
    try:
        query = post_json(endpoint, {'session_id': record_owner, 'command': {
            'action': 'list', 'include_cancelled': True, 'include_reminders': True}}, timeout=5)
        rows = query['appointments']
        if not isinstance(rows, list):
            raise ValueError('Tablo yanıtı geçersiz')
        st.session_state.appointments = {r['id']: r for r in rows}
        reminders = query.get('reminders', [])
        now = datetime.now(TZ)
        upcoming = [r for r in rows if r['status'] != 'cancelled' and datetime.fromisoformat(r['starts_at']) > now]
        with st.container(key='summary'):
            first, second, third = st.columns(3)
            first.metric('Yaklaşan', len(upcoming), icon=':material/calendar_month:', border=True)
            second.metric('Teyitli', sum(r['status'] == 'confirmed' for r in upcoming), icon=':material/check_circle:', border=True)
            third.metric('Teyit bekliyor', len(reminders), icon=':material/notifications:', border=True)

        with st.container(border=True, key='reminders_card'):
            st.subheader('Teyit mesajları', anchor=False)
            st.caption('Randevuya 24 saat kala bildirim · 30 saniyede bir kontrol')
            feedback = st.session_state.pop('reminder_feedback', None)
            if feedback:
                show_feedback = st.success if feedback['code'] in ('confirmed', 'cancelled') else st.warning
                show_feedback(feedback['output'])
            if not reminders:
                st.caption(':material/check_circle: Bekleyen teyit mesajınız yok.')
            seen = st.session_state.setdefault('seen_reminders', set())
            today = now.date()
            for reminder in reminders:
                start = datetime.fromisoformat(reminder['starts_at']).astimezone(TZ)
                day = {today: 'Bugün', today + timedelta(days=1): 'Yarın'}.get(start.date(), start.strftime('%d.%m.%Y'))
                notice = f"{day} saat {start:%H:%M} için {reminder['department']} randevunuz var. Randevunuza gelecek misiniz?"
                key = reminder['reminder_id']
                if key not in seen:
                    st.toast(notice, icon='🔔')
                    seen.add(key)
                with st.container(border=True):
                    st.warning(notice, icon=':material/notifications_active:')
                    sent = datetime.fromisoformat(reminder['sent_at']).astimezone(TZ)
                    st.caption(f"{start:%d.%m.%Y %H:%M} · {reminder['id']} · Bildirim: {sent:%d.%m.%Y %H:%M}")
                    yes, no = st.columns(2)
                    accepted = yes.button('Evet, geleceğim', key=f'yes_{key}', type='primary', icon=':material/check:', width='stretch')
                    declined = no.button('Hayır, iptal et', key=f'no_{key}', icon=':material/close:', width='stretch')
                    if accepted or declined:
                        result = post_json(endpoint, {'session_id': record_owner, 'command': {
                            'action': 'respond_reminder', 'reminder_id': key, 'accepted': accepted}}, timeout=5)
                        st.session_state['reminder_feedback'] = result
                        st.rerun()

        with st.container(border=True, key='appointments_card'):
            title, refresh = st.columns([3, 1], vertical_alignment='center')
            title.subheader('Randevu tablosu', anchor=False)
            refresh.button('Yenile', icon=':material/refresh:', key='refresh_table', width='stretch', help='Tabloyu yenile')
            include_cancelled = st.checkbox('İptal edilen kayıtları da göster')
            visible = [r for r in rows if include_cancelled or r['status'] != 'cancelled']
            if visible:
                labels = {'scheduled': 'Aktif', 'cancelled': 'İptal', 'confirmed': 'Teyitli'}
                table = [{'Bölüm': r['department'], 'Tarih / Saat': datetime.fromisoformat(r['starts_at']).astimezone(TZ).strftime('%d.%m.%Y %H:%M'), 'Durum': labels.get(r['status'], r['status']), 'Kayıt No': r['id']} for r in visible]
                st.dataframe(table, hide_index=True, width='stretch', row_height=40)
            else:
                st.markdown('**Henüz gösterilecek randevu yok.**')
                st.caption('Sohbetten oluşturduğunuz randevular burada görünecek.')
            st.caption(':material/database: SQLite kayıtları · Türkiye saati')
    except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError, OSError):
        st.warning('Randevu servisine ulaşılamadı. Bir sonraki kontrolde tekrar denenecek.')
        st.button('Tekrar dene', icon=':material/refresh:', key='retry_table')


chat_column, dashboard_column = st.columns([1, 1.2], gap='medium')
with chat_column:
    conversation_panel()
with dashboard_column:
    appointment_panel()
