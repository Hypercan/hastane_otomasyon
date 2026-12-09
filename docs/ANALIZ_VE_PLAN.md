# Modül 4: analiz ve uygulama planı

Kaynaklar: 07.12.2026 görev dağılım formu, sayfa 4; V2 açıklama kılavuzu, sayfa 2. Belgeler gereksinim kaynağı olarak değerlendirildi. Uygulama kapsamı kullanıcının üç çekirdek görevi tamamlayıp bonusları ekip arkadaşlarına bırakma isteğidir.

## Başlangıç durumu

9 Aralık 2026 tarihinde GitHub deposu boştu. Docker'da n8n 2.42.4 ve `Hastane ChatBot` adlı, MCP erişimine açık fakat yayımlanmamış bir akış vardı. Akış beş düğümden oluşuyordu: Chat Trigger, AI Agent, OpenAI modeli, Simple Memory ve hastane bilgileri aracı.

| Görev | Başlangıçtaki eksik | Teslim |
| --- | --- | --- |
| Çekirdek 1 — Fırat Can Karakoç | Streamlit ve `st.chat_input` yoktu | `app.py`: sohbet geçmişi, oturum, demo kayıt görünümü, n8n bağlantısı |
| Çekirdek 2 — Nevra Esen | Alma/iptal için çalışan işlem yolu yoktu; asistan talimatı kayıt oluşturulduğunu söylemeyi yasaklıyordu | `mhrs/parser.py`: Türkçe alma/iptal niyeti; olumsuz ve belirsiz istekleri reddetme |
| Çekirdek 3 — Mihriban Üçkuyulu | Tarih/saat ayrıştırma ve kalıcı kayıt yoktu | `mhrs/service.py`: bölüm, tarih, saat doğrulama; SQLite kayıt ve iptal |

Eski araç yalnızca `example.com/randevu` bağlantısını döndürüyordu. Şikâyet toplama ve branş yönlendirme davranışı ağırlıkla Modül 2 kapsamına yakındı. Kimliksiz sohbet hafızası bir randevu veritabanı değildi.

## Adım adım uygulama

1. Orijinal akışı çalışma alanında yedekle; kimlik bilgileri olmayan dışa aktarımı depoya ekle.
2. Türkçe ayrıştırıcı ve kalıcı demo randevu servisini geliştir. Tarihleri Europe/Istanbul ile değerlendir; aynı bölüm/saat için tek aktif kayıt tut.
3. Streamlit sohbetini hazırla; aynı oturum kimliğini bütün mesajlarda koru.
4. MCP üzerinden mevcut n8n akışını iki girişli hale getir: n8n Chat Trigger ve Streamlit webhook. İkisini aynı servise bağla.
5. Birim, eşzamanlı çakışma, oturum yalıtımı, HTTP ve Streamlit testlerini çalıştır. MCP ile gerçek akış üzerinde alma ve iptal test et.
6. Docker kurulumunu, aktarılabilir n8n JSON dosyasını, bonus görevlerini ve doğrulama raporunu GitHub'a kaydet.

## Tasarım sınırları

Bu teslim tek mesajda verilen destekli Türkçe komutları kurallarla ayrıştırır; bir LLM'nin her türlü doğal ifadeyi anlayacağını varsaymaz. Yeni çekirdek akış OpenAI anahtarı gerektirmez. Belirsiz, olumsuz veya eksik mesajda veritabanını değiştirmez. Eksik alanları birkaç turda toplama Bonus 3'e bırakılmıştır.

Takvim ve doktor verisi diğer ekiplerden henüz gelmediği için her bölüm için 09:00–16:30 arasında yarım saatlik demo kontenjan kullanılır. Hafta sonu/resmî tatil ve doktor takvimi entegrasyonu yoktur. Modül 1/3/5/6 entegrasyonu gelecek çalışmadır. Gerçek MHRS bağlantısı ve gerçek hasta verisi bulunmaz.

`session_id` demo kayıtlarının kapsamını belirler; gerçek hasta kimlik doğrulaması değildir. Oturum kimliği paylaşılmamalıdır. Yeni oturum eski kayıtların sahibi olamaz. Kalıcı veriler Docker volume içindedir ve Git'e eklenmez.
