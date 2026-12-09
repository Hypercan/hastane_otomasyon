# Kalan işler ve tamamlanma ölçütü

## Üç çekirdek görevin durumu

| Gereksinim | Durum | Kanıt |
| --- | --- | --- |
| Streamlit sohbet ekranı ve temel akış | Uygulandı | `app.py`, Streamlit etkileşim testleri, canlı tarayıcı denemesi |
| Randevu alma/iptal niyeti | Uygulandı; tekrar kontrolde bulunan iptal sorusu hatası düzeltildi | Çekirdek regresyon testleri ve n8n kabul testi |
| Mesajdan bölüm ve zamanı ayıklayıp işleme alma | Uygulandı; karışık saat biçimlerinin atlanması düzeltildi | Ayrıştırıcı testleri, kalıcı kayıt ve çakışma testi |

İlk teslimdeki 16 test yalnızca tanımlı senaryoların geçtiğini gösteriyordu; bütün Türkçe ifadelerin doğru anlaşıldığının kanıtı değildi. Yeniden denetimde iki somut hata bulunup testle kapatıldı. Çekirdek teslim, belgelenen tek mesajlı demo komutları içindir.

## Arkadaşlara kalan üç bonus

1. Randevudan 24 saat önce teyit mesajı simülasyonu.
2. Bekleyen teyit bağlamında Evet/Hayır yanıtıyla durum güncelleme.
3. Eksik veya anlaşılmayan mesajlarda birkaç turda bilgi toplama.

Bu üç bonus henüz uygulanmadı ve çekirdek bunlara bağlı değil. Ayrıntılar [bonus görevlerinde](BONUS_GOREVLER.md).

## Diğer ekiplerle entegrasyonda kalanlar

Modül 1'den sentetik hasta/doktor/takvim verisi, Modül 2'den triyaj servisi, Modül 3'ten takvim/no-show çıktısı, Modül 5'ten iptal olayını tüketen yedek liste servisi ve Modül 6'nın ortak arayüzüne bağlanma. Diğer ekiplerin giriş/çıkış sözleşmeleri verilmediği için bunlar tamamlanmış sayılmaz. Şu anda her bölüm için basit demo kontenjanı kullanılıyor.

## Demo dışındaki işler

Gerçek hasta kimlik doğrulaması, tarayıcı yeniden açıldığında hesap üzerinden randevuya erişim, internet yayını, gerçek bildirim sağlayıcısı ve gerçek MHRS entegrasyonu bu sürümde yok. Bunlar dersin üç çekirdek görevinin tamamlanmasıyla aynı iddia değildir.

## Sunum için senden gereken

Şu an kod geliştirme veya anahtar paylaşımı gerekmiyor. Sunum öncesi [3 dakikalık demo rehberindeki](SUNUM_DEMOSU.md) ön kontrolü yapman ve arkadaşlarınla bonus sorumlularını belirlemen yeterli. Arkadaşların için [katkı rehberi](EKIP_KATKI_REHBERI.md) hazır.
