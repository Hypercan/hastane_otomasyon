# Derste Gemini CRUD ve 24 saat teyit demosu — 4 dakika

1. **Baslat.command** dosyasına çift tıkla. Tarayıcıda http://localhost:8501 açılır. Mod **Gemini AI** olmalı.
2. “Yarın Dahiliye için saat 14:00'e randevu oluştur.” yaz. Tabloda yeni satırı göster.
3. Randevuya 24 saat veya daha az kaldıysa açılır bildirim ve **Randevu teyit mesajları** kartı görünür. **Evet, geleceğim** düğmesine bas. Tabloda durum **Teyitli** olur.
4. “Randevularımı göster.” yaz. AI'ın aynı kaydı okuduğunu göster.
5. “Dahiliye randevumun saatini 13:30 yap.” yaz. Satırın saati değişir, numarası aynı kalır. Yeni saat için tekrar teyit beklenir.
6. Yeni teyit kartında **Hayır, iptal et** düğmesine bas. Aktif tablo boşalır. **İptal edilen kayıtları da göster** seçersen iptal satırı görünür.
7. “Az önce iptal ettiğim Dahiliye kaydını tablodan tamamen sil.” yaz. Satır gerçekten silinir.
8. İşin bitince **Kapat.command** dosyasına çift tıkla.

Bu örneği Türkiye saatiyle 14:00 sonrasında gösterirsen yarın 14:00 randevusu 24 saatlik aralıkta olur. Başka bir saatte, önümüzdeki 24 saat içinde kalan boş bir demo saatini seç. Ekran açıkken 30 saniyede bir veya sohbet/tablo yenilendiğinde otomatik kontrol yapılır.

Söyleyeceğin giriş:

> “Bu Modül 4 randevu asistanı. Gemini kullanıcının doğal dilini anlıyor ve n8n aracılığıyla doğrulanmış CRUD servisini çağırıyor. Buradaki tablo doğrudan SQLite'tan okunuyor; AI'ın oluşturduğu bir tablo değil.”

Kapanış:

> “Veriler sentetik. Randevuya 24 saat kala sistem ekran içi bildirim oluşturuyor. Kullanıcı Evet derse SQLite kaydı teyit ediliyor, Hayır derse iptal ediliyor. Bildirim simülasyonunu Streamlit üzerinde gösteriyoruz.”

Saat doluysa başta başka bir yarım saat seç. Birden fazla Dahiliye kaydı varsa asistanın sorusuna kayıt numarası veya tarih/saatle cevap ver. İnternet ve Gemini API kotası gerekli. Anahtar veya n8n Credentials ekranını sunumda açma.

Başlangıç ve kapanışın ayrıntıları: [rehber](BASLAT_KAPAT.md).
