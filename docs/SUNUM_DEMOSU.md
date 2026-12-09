# Derste en basit canlı demo — 2 dakika

## Dersten önce

Docker Desktop'ta `n8n` ve `mhrs-modul4` altındaki API/Streamlit konteynerlerini başlatın. Tarayıcıda **http://localhost:8501** adresini açın. Başka kurulum veya OpenAI anahtarı gerekmiyor; n8n akışı yerel bilgisayarda hazırdır.

## Sınıfta söyleyeceğiniz giriş — 15 saniye

> “Biz Modül 4 ekibiyiz. Sohbet üzerinden randevu alma ve iptal işlemlerini yapıyoruz. Sistem mesajdaki niyeti, bölümü ve zamanı ayıklayıp demo veritabanına kaydediyor.”

## 1. Randevu alın

Şunu aynen yazın:

```text
Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.
```

Beklenen: “Demo randevunuz oluşturuldu” yanıtı. “Bu sohbetteki demo randevular” bölümünü açıp kaydı gösterin.

> “Bölüm ve saat mesajdan çıkarıldı; kayıt oluşturuldu.”

## 2. Aynı mesajı tekrar gönderin

```text
Yarın saat 14:00 için Dahiliye randevusu almak istiyorum.
```

Beklenen: “Bu demo randevunuz zaten kayıtlı.”

> “Aynı istek ikinci bir randevu oluşturmuyor.”

## 3. İptal edin

Aynı sohbet içinde şu mesajı yazın; kayıt numarası kopyalamaya gerek yok:

```text
Yarın 14:00 Dahiliye randevumu iptal et.
```

Beklenen: “Demo randevunuz iptal edildi.” Tabloda `cancelled` durumunu gösterin.

> “İptal niyeti anlaşıldı ve doğru demo kayıt güncellendi.”

## Kapanış — 15 saniye

> “Üç çekirdek görev çalışıyor. 24 saat önce hatırlatma, Evet/Hayır teyidi ve eksik bilgiyle çok turlu konuşma arkadaşlarımızın geliştireceği üç bonus. Bu proje gerçek MHRS'ye bağlı değil; sentetik demo verileri kullanıyor.”

## Sorulursa

- **AI kullanıyor mu?** Bu çekirdek sürüm desteklenen Türkçe komutları kurallarla ayrıştırır. Aktif akış OpenAI çağrısı yapmıyor.
- **Arkadaşlar nasıl ekleme yapacak?** GitHub'dan projeyi alıp kendi dallarında bonuslarını geliştirip pull request açacaklar; senin API anahtarına ihtiyaçları yok.
- **Veri kalıcı mı?** Demo randevular Docker volume'ünde kalır. Sohbet geçmişi tarayıcı oturumuna bağlıdır.
- **14:00 doluysa?** Üç mesajın hepsinde 14:00 yerine aynı başka yarım saati, örneğin 14:30 kullanın.

Sunumda n8n Credentials ekranını veya kişisel hesaplarını açmayın. Normal gösterim için yalnızca sohbet sayfası yeterli.

## Yalnızca bağlantı sorunu olursa

Docker'da konteynerlerin çalıştığını ve n8n akışının yayımlanmış olduğunu kontrol edin. Geliştirme ve alternatif anahtarsız çalışma adımları [ekip rehberinde](EKIP_KATKI_REHBERI.md); normal sunumda bunları çalıştırmanız gerekmez.
