# Derste en basit Gemini CRUD demosu — 3 dakika

1. **Baslat.command** dosyasına çift tıkla. Tarayıcıda http://localhost:8501 açılır. Mod **Gemini AI** olmalı.
2. “Yarın Dahiliye için saat 14:00'e randevu oluştur.” yaz. Tabloda yeni satırı göster.
3. “Randevularımı göster.” yaz. AI'ın aynı kaydı okuduğunu göster.
4. “Dahiliye randevumun saatini 15:00 yap.” yaz. Satırın saati değişir, numarası aynı kalır.
5. “Dahiliye randevuma gelemeyeceğim, iptal et.” yaz. Aktif tablo boşalır. **İptal edilen kayıtları da göster** seçersen iptal satırı görünür.
6. “Az önce iptal ettiğim Dahiliye kaydını tablodan tamamen sil.” yaz. Satır gerçekten silinir.
7. İşin bitince **Kapat.command** dosyasına çift tıkla.

Söyleyeceğin giriş:

> “Bu Modül 4 randevu asistanı. Gemini kullanıcının doğal dilini anlıyor ve n8n aracılığıyla doğrulanmış CRUD servisini çağırıyor. Buradaki tablo doğrudan SQLite'tan okunuyor; AI'ın oluşturduğu bir tablo değil.”

Kapanış:

> “Veriler sentetik. İptal ile silmeyi ayırıyoruz; birden fazla randevu eşleşirse kullanıcıdan seçim alıyoruz. Diğer ekiplerin modülleriyle entegrasyon, 24 saat hatırlatma ve teyit bonusları ayrı işler.”

Saat doluysa başta başka bir yarım saat seç. Birden fazla Dahiliye kaydı varsa asistanın sorusuna kayıt numarası veya tarih/saatle cevap ver. İnternet ve Gemini API kotası gerekli. Anahtar veya n8n Credentials ekranını sunumda açma.

Başlangıç ve kapanışın ayrıntıları: [rehber](BASLAT_KAPAT.md).
