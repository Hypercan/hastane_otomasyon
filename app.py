"""Çekirdek 1: Streamlit sohbet ekranı ve n8n bağlantısı."""
import json
import os
import uuid
from urllib.error import URLError, HTTPError
from urllib.request import Request, urlopen
import streamlit as st

st.set_page_config(page_title="MHRS | Randevu Asistanı", page_icon="🏥", layout="centered")
st.title("Randevu asistanı")
st.caption("Modül 4 · Üniversite projesi · Yalnızca demo kayıtları")
st.info("Randevu almak veya iptal etmek için yazın. Örnek: Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.")
st.session_state.setdefault("session_id", uuid.uuid4().hex)
st.session_state.setdefault("messages", [])
st.session_state.setdefault("appointments", {})
with st.sidebar:
    st.subheader("Demo oturumunuz")
    st.caption("Kayıtlar bu sohbet oturumuna bağlıdır. Sayfa yeniden açıldığında yeni bir oturum başlayabilir.")
    if st.button("Yeni sohbet başlat"):
        st.session_state.clear()
        st.rerun()
    st.subheader("Desteklenen bölümler")
    from mhrs.parser import DEPARTMENTS
    st.write(", ".join(DEPARTMENTS))
    st.caption("Saatler: 09:00–16:30, yarım saatlik aralıklar. Tarih: bugün, yarın, GG.AA.YYYY veya YYYY-AA-GG.")
for item in st.session_state.messages:
    with st.chat_message(item["role"]):
        st.markdown(item["content"])
message = st.chat_input("Bölüm, tarih ve saati içeren mesajınızı yazın", max_chars=2000)
if message:
    st.session_state.messages.append({"role": "user", "content": message})
    with st.chat_message("user"):
        st.markdown(message)
    endpoint = os.getenv("MHRS_CHAT_URL", "http://localhost:5678/webhook/mhrs-modul4-chat")
    payload = {"message": message, "session_id": st.session_state.session_id}
    try:
        with st.spinner("İşleminiz kontrol ediliyor…"):
            request = Request(endpoint, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json"}, method="POST")
            with urlopen(request, timeout=20) as response:
                data = json.load(response)
            if isinstance(data, list):
                data = data[0]
            answer = data["output"]
            if data.get("appointment"):
                row = data["appointment"]
                st.session_state.appointments[row["id"]] = row
    except (URLError, HTTPError, TimeoutError, ValueError, KeyError, IndexError, TypeError):
        answer = "Randevu servisine ulaşılamadı. Bağlantı geri geldiğinde aynı isteği tekrar deneyebilirsiniz."
    st.session_state.messages.append({"role": "assistant", "content": answer})
    with st.chat_message("assistant"):
        st.markdown(answer)
if st.session_state.appointments:
    with st.expander("Bu sohbetteki demo randevular"):
        st.dataframe(list(st.session_state.appointments.values()), hide_index=True, width="stretch")
