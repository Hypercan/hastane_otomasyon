# Sunum günü: 3 dakikalık canlı demo

## Sunumdan önce — 2 dakika

1. Docker Desktop'ı açın. n8n'in `http://localhost:5678` adresinde çalıştığını kontrol edin.
2. Proje klasöründe `docker compose -p mhrs-modul4 up -d` çalıştırın.
3. `http://localhost:8501` ekranını açın. n8n `Hastane ChatBot` akışı yayımlanmış olmalı.
4. `python3 scripts/demo_check.py` çalıştırın. 9 kontrol başarılı olmalı; test kendi demo kaydını iptal eder. Saat doluysa `--time 16:00` gibi başka bir demo saat seçin.
5. Sohbette **Yeni sohbet başlat** düğmesine basın. Randevu kartları ve konuşmalar yalnızca demo verisi içermeli. API anahtarı veya n8n Credentials ekranını sunumda açmayın.

## 0:00–0:30 — Problemi ve kapsamı anlatın

> “Biz Modül 4, iletişim ve diyalog otomasyonu ekibiyiz. Üç çekirdek görevimiz sohbet ekranı, randevu alma/iptal niyetini anlama ve mesajdaki bölüm ile zamanı işleme. Veriler sentetiktir; burada gerçek MHRS randevusu oluşturmuyoruz.”

Ekranda Streamlit sohbetini gösterin.

## 0:30–1:10 — Randevu alın

Bu mesajı yapıştırın:

```text
Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.
```

Beklenen: bölüm, yarının tarihi, 14:00 ve `MHRS-…` kayıt numarası döner. “Bu sohbetteki demo randevular” bölümünü açın; `scheduled` kaydı görünür.

> “Mesajdan alma niyeti, Dahiliye bölümü ve tarih-saat çıkarıldı. Sunucu alanları doğruladı, SQLite'a kalıcı kayıt yazdı ve sonucu n8n üzerinden sohbete gönderdi.”

Saat doluysa başka bir yarım saatlik aralık kullanın. 09:00–16:30 demo saatleridir; aynı bölüm ve saatte tek aktif kayıt tutulur.

## 1:10–1:40 — Yanlış iptali önlediğini gösterin

Yanıtta oluşan **gerçek demo kayıt numarasını** kopyalayın; aşağıdaki yer tutucuyu onunla değiştirin:

```text
MHRS-KAYITNUMARASI randevumu iptal ettim mi?
```

Beklenen: soru iptal komutu sayılmaz, kayıt değiştirilmez. Ardından ilk randevu alma mesajını tekrar gönderin; “zaten kayıtlı” yanıtı döner ve yeni kayıt açılmaz.

> “Sadece ‘iptal’ kelimesinin geçmesi işlem başlatmaz. Tekrarlanan istek de çift randevu oluşturmaz.”

## 1:40–2:10 — İptal edin

Aynı kayıt numarasıyla:

```text
MHRS-KAYITNUMARASI numaralı randevumu iptal et.
```

Beklenen: iptal yanıtı ve tabloda `cancelled` durumu. Tekrar gönderirseniz “zaten iptal edilmiş” yanıtı gelir.

## 2:10–2:40 — Belirsiz mesajı gösterin

```text
Yarın 14:00 veya saat 15 için Dahiliye randevusu almak istiyorum.
```

Beklenen: tek saat seçilmediğinden kayıt oluşturulmaz.

> “Çekirdek sürüm eksik veya belirsiz mesajda veri değiştirmiyor. Bilgileri birkaç turda toplama diyalogları arkadaşlarımızın Bonus 3 çalışması olacak.”

## 2:40–3:00 — Mimariyi ve devri anlatın

> “Streamlit arayüzü n8n webhook'una bağlı. n8n mesajı Python servisine yönlendiriyor; randevular SQLite'ta saklanıyor. Üç bonus ayrı geliştirilecek: 24 saat önce hatırlatma, Evet/Hayır teyidi ve eksik bilgiyi diyalogla toplama. Çekirdek bu bonuslar olmadan çalışıyor.”

İsterseniz n8n'in yalnızca workflow tuvalini ve GitHub'daki `docs/BONUS_GOREVLER.md` dosyasını gösterin.

## Gelebilecek sorulara dürüst yanıtlar

| Soru | Kısa cevap |
| --- | --- |
| Yapay zekâ modeli kullanıyor mu? | Bu üç çekirdek görev test edilebilir Türkçe kurallarla çalışıyor. Aktif akış OpenAI çağrısı yapmıyor. Genel amaçlı LLM sohbeti veya klinik triyaj iddiasında bulunmuyoruz. |
| Gerçek hastaneye bağlı mı? | Hayır, sentetik demo kayıtları kullanıyoruz. Diğer modüllerin doktor takvimi ve veri servisleri entegrasyon aşamasında. |
| Veriler uygulama kapanınca siliniyor mu? | Randevular Docker volume'ünde kalıyor. Sohbet ekranının geçmişi ve demo oturumu tarayıcı oturumuna bağlı. |
| Kullanıcı kimliği nasıl doğrulanıyor? | Burada rastgele demo oturum kimliği var. Gerçek hasta kimlik doğrulaması henüz yok. |
| Arkadaşlarınız nasıl geliştirecek? | Kendi bilgisayarlarında depoyu klonlayıp ayrı dal açacaklar. Bonusları ayrı modüllerde yazıp test ve pull request ile birleştirecekler. |
| İnternet kesilirse? | Docker imajları önceden hazırlanmışsa yerel n8n ve çekirdek akış internet veya OpenAI anahtarı gerektirmez. |

## Sunumda n8n açılmazsa

Önceden hazırlanmış imajlarla şu komut, arayüzü aynı Python çekirdeğine doğrudan bağlar:

```bash
docker compose -p mhrs-modul4 -f compose.yaml -f compose.standalone.yaml up -d
```

Bu modda n8n kullanılmadığını açıkça belirtin. Normal n8n bağlantısına dönmek için `docker compose -p mhrs-modul4 up -d` çalıştırın.
