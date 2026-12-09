# Doğrulama raporu

Tarih: 9 Aralık 2026. Ortam: Docker Desktop, Python 3.12, Streamlit 1.68.0, n8n 2.42.4. Saat dilimi: Europe/Istanbul.

## Otomatik testler

`python -m unittest discover -s tests -v`: **16 test başarılı**. Streamlit testleri Docker içinde kurulu gerçek Streamlit paketiyle çalıştırıldı.

- Türkçe karakterler, bölüm takma adları ve bölüm adı ekleri.
- Göreli tarih, GG.AA.YYYY, GG/AA/YYYY, ISO tarih ve Türkçe ay adı.
- Olumsuz niyet, birden fazla bölüm/saat/tarih/numara ve geçersiz tarih/saat.
- Oluşturma, kalıcılık, numara veya bölüm/tarih/saat ile iptal ve tekrar iptal.
- Aynı isteğin tekrarında çift kayıt oluşmaması.
- Farklı oturumdan kayıt iptal edilememesi.
- Aynı saate altı eşzamanlı istekte bir başarılı kayıt, beş çakışma yanıtı.
- Geçmiş tarih, çalışma saati dışı, yarım saat kuralı, eksik alanlar ve geçersiz HTTP gövdesi.
- Gerçek HTTP sunucusuyla sağlık kontrolü, kayıt, iptal, 400 ve 404 yanıtları.
- Streamlit sohbet alanı, mesaj gönderme, yanıt ve kayıt tablosu, yeni sohbet ve bağlantı hatası.

Çekirdek testler geçici ve izole SQLite dosyaları kullanır. Otomatik Streamlit testleri servis yanıtını taklit eder; gerçek uçtan uca bağlantı aşağıdaki canlı testte ayrıca doğrulandı.

## MCP ve canlı n8n doğrulaması

- Her düğümün yapılandırması ve tam akış SDK üzerinden doğrulandı.
- Mevcut akış MCP `update_workflow` ile güncellendi. Kayıt sonucunda doğrulama uyarısı yoktu.
- MCP yürütme 85: Streamlit webhook girişi üzerinden demo randevu oluşturuldu; `booked`.
- MCP yürütme 86: aynı oturum ve kayıt numarasıyla iptal edildi; `cancelled`.
- MCP yürütme 87: n8n yerleşik sohbet girişinde karşılama mesajı işlendi; işlem yapmadan desteklenen komutlar açıklandı.
- Akışın yayımlanmış sürümü etkin olarak okundu.

## Tarayıcıdan uçtan uca doğrulama

`http://localhost:8501` ekranında gerçek sohbet alanından ‘Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.’ gönderildi. Streamlit → n8n üretim webhook'u → Python API → SQLite → sohbet yanıtı yolu başarılı oldu. Aynı sohbetten dönen kayıt numarasıyla iptal isteği gönderildi ve iptal yanıtı görüldü. Görsel yerleşim masaüstü tarayıcıda kontrol edildi.

Testte açılan demo randevular iptal edildi; aktif demo kontenjan bırakılmadı. Randevu verileri depoya eklenmedi.

## Çalışan servisler

| Servis | Adres | Durum |
| --- | --- | --- |
| Streamlit | http://localhost:8501 | Çalışıyor |
| n8n | http://localhost:5678/workflow/nAge80ugfxxTGFJD | Akış etkin |
| Demo API | http://localhost:8000/health | Sağlıklı |

## Bilinen sınırlar

Tek mesajlı destekli Türkçe komutlar hedeflenmiştir; serbest metnin her biçimi için doğruluk iddiası yoktur. Çok turlu eksik alan toplama, 24 saat teyidi ve Evet/Hayır bonusları uygulanmamıştır. Gerçek MHRS, klinik triyaj, gerçek hasta doğrulaması ve diğer ekiplerin doktor takvimi/no-show/yedek liste servisleri bağlı değildir. Mobil ekran ayrıca test edilmedi. SQLite verileri yerel Docker volume'ünde saklanır.

## Yeniden denetim ve sunum hazırlığı

İlk 16 test bütün Türkçe ifadeler için garanti değildi. Yeniden denetimde iki hata yeniden üretildi:

1. `iptal ettim mi?`, `iptal edersem ne olur?` gibi ifadeler iptal işlemi yapabiliyordu. Açık iptal isteği ile soru/olumsuz ifade ayrıldı; kayıt durumunun değişmediğini doğrulayan regresyon eklendi.
2. `14:00 veya saat 15` gibi karışık biçimlerde ikinci saat atlanabiliyordu. Desteklenen bütün saat biçimleri birlikte taranıyor; belirsizlikte işlem yapılmıyor.

Her iki test önce başarısız oldu, düzeltme sonrası geçti. Sonuç: Docker'da **19 test başarılı**, yalnızca Git gerektiren 1 test imajda Git olmadığı için atlandı. Bu test host üzerinde ayrıca çalıştırıldı ve başarılı oldu. Böylece 20 testin tamamı uygun ortamlarında doğrulandı.

Ek canlı kontroller:

- `python3 scripts/demo_check.py`: gerçek n8n webhook'u üzerinde 9 kabul kontrolü başarılı. Oluşturma, tekrar istek, kontenjan çakışması, başka oturumun iptal girişimi, iptal sorusu, karışık saat ve iptal tekrarını kapsar.
- API konteyneri yeniden başlatıldı; önceki demo kayıt aynı oturumdan `already_exists` olarak okundu ve sonrasında n8n üzerinden iptal edildi.
- `compose.standalone.yaml` ile gerçek Streamlit → API yolu, OpenAI veya n8n kullanmadan alma/iptal için doğrulandı. Sonrasında normal n8n modu geri yüklendi.
- OpenAI anahtar deseni denetimi geçmiş dahil temiz; kapsam ve sınırlar [güvenlik raporunda](ANAHTAR_GUVENLIGI.md).

Sunumda tekrar çalıştırılabilen tek komut `python3 scripts/demo_check.py`; bir hata oluşursa test açık hata koduyla durur ve kendi oluşturduğu kaydı iptal etmeyi dener.

Bağımsız kod ve gereksinim incelemesi, aynı hata ailelerinde varsayımsal iptal (`iptal et desem/dersem`) ve sabah/öğleden sonra bağlamının her saate ayrı uygulanması örneklerini de yakaladı. Bu örnekler önce başarısız olan regresyonlarla kapatıldı. `öğleden sonra 2:30` → `14:30` dönüşümü de doğrulandı.
