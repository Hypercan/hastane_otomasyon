"""Gemini sohbeti ve gerçek SQLite kayıtlarını gösteren demo ekranı."""
import json
import os
import re
import uuid
from datetime import datetime
from urllib.error import URLError
from urllib.request import Request, urlopen
import streamlit as st
from mhrs.parser import DEPARTMENTS


def post_json(endpoint, payload, timeout=90):
    request = Request(endpoint, data=json.dumps(payload).encode(), headers={'Content-Type': 'application/json'}, method='POST')
    with urlopen(request, timeout=timeout) as response:
        data = json.load(response)
    if isinstance(data, list):
        data = data[0]
    if not isinstance(data, dict):
        raise ValueError('Geçersiz yanıt')
    return data


st.set_page_config(page_title='MHRS | Randevu Asistanı', page_icon='🏥', layout='centered')
saved = st.query_params.get('demo', '')
if not isinstance(saved, str) or not re.fullmatch(r'[A-Za-z0-9_-]{8,128}', saved):
    saved = uuid.uuid4().hex
    st.query_params['demo'] = saved
st.session_state.setdefault('session_id', saved)
st.session_state.setdefault('conversation_id', uuid.uuid4().hex)
st.session_state.setdefault('messages', [])
st.session_state.setdefault('appointments', {})
st.title('Randevu asistanı')
st.caption('Modül 4 · Sentetik demo kayıtları')
st.info('Randevu oluşturabilir, listeleyebilir, güncelleyebilir, iptal edebilir veya tamamen silebilirsiniz.')
with st.sidebar:
    mode = st.selectbox('Sohbet modu', ['Gemini AI', 'Temel demo (anahtarsız)'])
    st.caption('Bu sayfanın adresini yer işareti olarak kaydederseniz aynı demo kayıtlarına dönebilirsiniz. Adresinizi paylaşmayın.')
    if st.button('Yeni sohbet başlat'):
        st.session_state.messages = []
        st.session_state.conversation_id = uuid.uuid4().hex
        st.rerun()
    st.caption('Yeni sohbet, randevuları silmez. Silmek için asistanla konuşun.')
    st.subheader('Desteklenen bölümler')
    st.write(', '.join(DEPARTMENTS))
    st.caption('Demo saatleri: 09:00–16:30, yarım saatlik aralıklar.')
    if mode != 'Gemini AI':
        st.warning('Anahtarsız mod önceki tek mesajlı alma/iptal kurallarını kullanır. AI CRUD için Gemini AI seçin.')
for item in st.session_state.messages:
    with st.chat_message(item['role']):
        st.markdown(item['content'])
message = st.chat_input('Örneğin: Randevularımı göster veya yarın Dahiliye için 14:00 ayır', max_chars=2000)
if message:
    st.session_state.messages.append({'role': 'user', 'content': message})
    with st.chat_message('user'):
        st.markdown(message)
    endpoint = os.getenv('MHRS_AI_CHAT_URL', 'http://localhost:5678/webhook/mhrs-modul4-gemini') if mode == 'Gemini AI' else os.getenv('MHRS_CHAT_URL', 'http://localhost:5678/webhook/mhrs-modul4-chat')
    try:
        with st.spinner('Asistan işleminizi kontrol ediyor…'):
            data = post_json(endpoint, {'message': message, 'session_id': st.session_state.session_id, 'conversation_id': st.session_state.conversation_id})
            answer = data['output']
    except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError, OSError):
        answer = 'Sohbet bağlantısı kurulamadı. Gemini seçiliyse n8n Gemini credential ve akışın yayımlanma durumunu kontrol edin. Tablodaki kayıtlar korunur.'
    st.session_state.messages.append({'role': 'assistant', 'content': answer})
    with st.chat_message('assistant'):
        st.markdown(answer)

st.subheader('Randevu tablosu')
include_cancelled = st.checkbox('İptal edilen kayıtları da göster')
st.button('Tabloyu yenile')
try:
    query = post_json(os.getenv('MHRS_COMMAND_URL', 'http://localhost:8000/v1/commands'), {'session_id': st.session_state.session_id, 'command': {'action': 'list', 'include_cancelled': True}}, timeout=5)
    rows = query['appointments']
    if not isinstance(rows, list):
        raise ValueError('Tablo yanıtı geçersiz')
    st.session_state.appointments = {r['id']: r for r in rows}
    visible = [r for r in rows if include_cancelled or r['status'] != 'cancelled']
    if visible:
        labels = {'scheduled': 'Aktif', 'cancelled': 'İptal', 'confirmed': 'Teyitli'}
        table = [{'Kayıt No': r['id'], 'Bölüm': r['department'], 'Tarih / Saat': datetime.fromisoformat(r['starts_at']).strftime('%d.%m.%Y %H:%M'), 'Durum': labels.get(r['status'], r['status'])} for r in visible]
        st.dataframe(table, hide_index=True, width='stretch')
    else:
        st.info('Gösterilecek demo randevu yok.')
except (URLError, TimeoutError, ValueError, KeyError, IndexError, TypeError, OSError):
    st.warning('Tablo servisine ulaşılamadı. Son kayıtlar gösterilmiyor; bağlantı geri gelince Tabloyu yenile düğmesine basın.')
st.caption('Tablo doğrudan veritabanından okunur. İptal aktif listeden kaldırır; tamamen silme kaydı veritabanından siler.')
