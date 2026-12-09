# Güncel Gemini CRUD doğrulaması

## Windows/macOS/Linux başlangıç kurulumu — 9 Aralık 2026

README üç işletim sistemi için ön koşullar, sıfırdan kurulum, Gemini credential, günlük aç/kapat ve ekip geliştirme adımlarıyla güncellendi. `compose.n8n.yaml`, yeni kurulumda n8n'i API ve ekranla aynı Docker ağına alır. n8n aracındaki `host.docker.internal:8000` bu ağda API takma adına çözülür; native Linux'taki host loopback portuna erişim gerektirmez. Mac başlat/kapat dosyaları önceki ayrı n8n kurulumunu da destekler.

Mevcut demodan ayrı `mhrs-readme-check` projesi, farklı portlar ve sentetik verilerle sıfırdan kuruldu. Üç servis sağlıklı başladı. n8n → API ve Streamlit → n8n bağlantıları gerçek konteynerlerden doğrulandı. İki volume ile STOP → START sonrası aynı sentetik randevu korundu. Streamlit AppTest, HTTP taklidi kullanmadan anahtarsız moddan gerçek API/tabloya kayıt oluşturdu. Test kayıtları temizlendi. Otomatik pakette Docker'da 29 test geçti; Git gerektiren bir test host'ta ayrıca doğrulandı. Compose yapılandırma doğrulamaları GitHub Actions'a eklendi.

Bu doğrulama macOS üzerindeki Docker Linux konteynerlerinde yapıldı; ayrı bir Windows masaüstü veya native Linux makinesinde manuel kurulum denendiği iddia edilmez. Yeni, temiz n8n'de Gemini anahtarı oluşturulmadı; gerçek Gemini testleri aşağıdaki önceki yerel akış doğrulamalarındadır.

## Ortak sunucu hazırlığı — 9 Aralık 2026

Bulut sunucusu henüz kurulmadı. Yeni parola girişi/yanlış parola/çıkış, parolasız ortak modun kapanması, iki tarayıcıda aynı tablo kimliği ve ayrı sohbet hafızası, gizli webhook başlığının yalnızca Gemini isteğine gönderilmesi ve korunmuş bulut akışı kontrolleri eklendi. Güncel paket 30 testtir: Docker'da 29 başarılı, Git gerektiren tarayıcı testi host'ta ayrıca başarılı. Railway altyapı tanımı resmi SDK ile TypeScript denetiminden geçti. Bunlar bulut üzerinde canlı test yapıldığı anlamına gelmez.

İki bağımsız Streamlit AppTest oturumu parola ile açıldı; HTTP taklidi kullanılmadan yerel n8n/Gemini/API zincirine bağlandı. A oturumunda AI ile oluşturulan satır B tablosunda göründü. B oturumunda AI ile güncellenen saat A tablosunda göründü. B oturumunda AI ile tamamen silinen satır A tablosundan da kayboldu. Gerçek SQLite yanıtları ayrıca kontrol edildi; sentetik test kayıtları temizlendi.

9 Aralık 2026 tarihinde Google Gemini credential kullanıcı tarafından n8n'e eklendi. Model: `models/gemini-3.5-flash-lite`. **Hastane ChatBot - Gemini CRUD** akışı MCP üzerinden oluşturuldu, doğrulandı ve yayımlandı. OpenAI kullanılmadı.

## Otomatik paket

26 test: 25 test Docker'da başarılı; Git gerektiren anahtar tarayıcı testi host'ta ayrıca başarılı. CRUD sözleşmesi, gerçek HTTP, oturum yalıtımı, geçersiz güncellemede önceki kaydın korunması, çakışma, Streamlit'in doğrudan veritabanından okuması ve iptal satırlarını gizlemesi kapsanır. GitHub CI sonucu son commit'in Actions ekranından görülebilir.

## Gerçek Gemini testi

`python3 scripts/ai_crud_check.py` ile modelin gerçek API çağrıları kullanıldı. Başarı sadece asistan metninden çıkarılmadı; her işlem ayrı HTTP sorgusuyla SQLite verisine karşı doğrulandı:

- AI CREATE: yeni Kardiyoloji satırı gerçekten oluştu.
- AI READ: asistanın listelediği numara gerçek satırın ID'siyle eşleşti.
- AI UPDATE: aynı ID korundu, saat 10:00'dan 11:00'e değişti.
- Varsayımsal iptal sorusu: kayıt aktif kaldı.
- AI CANCEL: durum `cancelled` oldu.
- İptal listesinden AI DELETE: satır gerçekten kaldırıldı.

## Farklı ifadeler ve birden fazla kayıt

Aynı bölümde iki kayıt oluşturularak Gemini'ye “Dahiliye randevumu iptal eder misin?” denildi. Asistan seçenekleri sordu; ikisi de aktif kaldı. “Saat 10:00 olanın saatini 15:00 yap” cevabıyla doğru ID güncellendi. “Saat 11:00 olanı tamamen sil” isteği yalnızca diğer satırı kaldırdı. Test kayıtları temizlendi.

## Başlat / kapat doğrulaması

Gerçek `Kapat.command` ve `Baslat.command` dosyaları sırasıyla çalıştırıldı (otomatik testte tarayıcı açma kapalıydı). n8n, API ve Streamlit yeniden açıldı. Önceden oluşturulan sentetik SQL kaydının aynı ID ile korunduğu doğrulandı; test kaydı sonra silindi. Son durumda servisler açık ve Gemini akışı yayımlanmış olarak bırakıldı.

## Gerçek ekran testi

Streamlit AppTest bu kez HTTP yanıtları taklit edilmeden, çalışan Streamlit → n8n → Gemini → API → SQLite yolunda kullanıldı. Oluşturma sonrası tablo satırı göründü, güncellemede aynı satırın saati değişti ve silmede tablo boşaldı. Testin kendi sentetik kayıtları temizlendi.

Gemini credential değeri çözülmedi veya yazdırılmadı; veritabanında şifreli saklandığı doğrulandı. Git dosyaları ve geçmişi OpenAI/Gemini anahtar desenleri için taranır. Gerçek hasta verisi kullanılmadı.

Aşağıdaki bölüm önceki kurallı çekirdek sürümün doğrulama geçmişidir.

---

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
